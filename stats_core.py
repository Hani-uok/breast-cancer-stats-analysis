from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "dataset" / "wdbc.csv"
COLORS = {"Benign":"#008D86","Malignant":"#CE5472"}
def load_data():
    return pd.read_csv(DATA)
def features(df):
    return df.select_dtypes(include="number").columns.tolist()
def outliers(s):
    q1,q3=s.quantile([.25,.75]); iqr=q3-q1
    return (s < q1-1.5*iqr) | (s > q3+1.5*iqr)
def describe(df):
    data={}
    for f in features(df):
        s=df[f]; modes=s.mode(); frequency=s.value_counts().max()
        data[f]={"mean":s.mean(),"median":s.median(),"mode":modes.iloc[0] if frequency>1 else np.nan,
                 "mode count":len(modes) if frequency>1 else 0,"mode frequency":frequency,
                 "range":s.max()-s.min(),"variance":s.var(ddof=1),"std":s.std(ddof=1),
                 "skewness": s.skew(),
"coefficient of variation (%)": (
    s.std(ddof=1) / s.mean() * 100
    if s.mean() != 0 else np.nan
),
                 "min":s.min(),"Q1":s.quantile(.25),"Q2":s.quantile(.5),"Q3":s.quantile(.75),
                 "P10":s.quantile(.1),"P90":s.quantile(.9),"max":s.max(),"IQR outliers":outliers(s).sum()}
    return pd.DataFrame(data).T
def group_stats(df, feature):
    return df.groupby("diagnosis")[feature].agg(["count","mean","median","std","min","max"])
def empirical(df, diagnosis, feature, threshold):
    a=df.diagnosis.eq(diagnosis); b=df[feature].gt(threshold)
    return {"P(A)":a.mean(),"P(A complement)":1-a.mean(),"P(B)":b.mean(),
            "P(A and B)":(a&b).mean(),"P(A given B)":(a&b).sum()/b.sum() if b.sum() else np.nan,
            "P(B given A)":(a&b).sum()/a.sum() if a.sum() else np.nan,
            "A count":int(a.sum()),"B count":int(b.sum()),"joint count":int((a&b).sum())}
def binomial(n,k,p):
    return {"P(X = k)":stats.binom.pmf(k,n,p),"P(X <= k)":stats.binom.cdf(k,n,p),
            "P(X >= k)":stats.binom.sf(k-1,n,p),"E(X)":n*p,"Var(X)":n*p*(1-p)}
def normal(df,feature,group,lower,upper):
    s=df[feature] if group=="All" else df.loc[df.diagnosis.eq(group),feature]
    mu=s.mean(); sd=s.std(ddof=1)
    return {"mean":mu,"standard deviation":sd,"P(lower <= X <= upper), fitted":stats.norm.cdf(upper,mu,sd)-stats.norm.cdf(lower,mu,sd),
            "observed interval fraction":s.between(lower,upper).mean(),"Shapiro p":stats.shapiro(s).pvalue}
def sample_ci(df,feature,n=50,seed=42):
    s=df.sample(n=n,random_state=seed)[feature]
    mean=s.mean(); se=stats.sem(s); lo,hi=stats.t.interval(.95,n-1,loc=mean,scale=se)
    return {"n":n,"mean":mean,"sample sd":s.std(ddof=1),"SE":se,"lower":lo,"upper":hi},s
def testing(df,kind,feature,other="mean texture",reference=14,threshold=14,group="All"):
    a=df.loc[df.diagnosis.eq("Benign"),feature]; b=df.loc[df.diagnosis.eq("Malignant"),feature]
    if kind=="One-sample t-test":
        s=df[feature] if group=="All" else df.loc[df.diagnosis.eq(group),feature]
        result=stats.ttest_1samp(s,reference); h0=f"Mean of {feature} ({group}) equals {reference:g}"; detail=f"Observed mean = {s.mean():.4g}; n={len(s)}. Assumes independent observations; t-test is robust with large samples."
    elif kind=="Welch independent t-test":
        result=stats.ttest_ind(a,b,equal_var=False); h0=f"Population means of {feature} are equal across diagnosis groups"; detail=f"Benign mean = {a.mean():.4g}; malignant mean = {b.mean():.4g}. Welch test allows unequal variances."
    elif kind=="One-way ANOVA":
        result=stats.f_oneway(a,b); h0=f"Group means of {feature} are equal"; detail="Two diagnosis groups. Classical ANOVA assumes independent, roughly normal residuals and equal group variances; use Welch for unequal variances."
    elif kind=="Chi-square test":
        table=pd.crosstab(df.diagnosis,df[feature].gt(threshold)); 
        if table.shape!=(2,2): raise ValueError("Choose a threshold that splits the data into two categories.")
        statistic,p,_,expected=stats.chi2_contingency(table,correction=False); h0=f"Diagnosis and {feature} > {threshold:g} are independent"
        return statistic,p,h0,f"2x2 counts: {table.to_dict()}; minimum expected count = {expected.min():.4g}. {'Expected counts adequate.' if expected.min()>=5 else 'Warning: small expected count; chi-square approximation may be unreliable.'}"
    elif kind=="Pearson correlation":
        result=stats.pearsonr(df[feature],df[other]); h0="Population linear correlation equals zero"; detail=f"{feature} versus {other}. Coefficient measures linear association; correlation is not causation."
    elif kind=="Spearman correlation":
        result=stats.spearmanr(df[feature],df[other]); h0="Population rank correlation equals zero"; detail=f"{feature} versus {other}. Coefficient measures monotonic association."
    else: raise ValueError("Unknown test")
    return float(result.statistic),float(result.pvalue),h0,detail
def cohens_d(df, feature="mean radius"):
    a = df.loc[df.diagnosis == "Malignant", feature]
    b = df.loc[df.diagnosis == "Benign", feature]

    n1 = len(a)
    n2 = len(b)

    pooled_std = np.sqrt(
        ((n1 - 1) * a.var() + (n2 - 1) * b.var())
        / (n1 + n2 - 2)
    )

    return float((a.mean() - b.mean()) / pooled_std)
def plot(df,kind,feature="mean radius",other="mean texture",bins=24):
    fig=Figure(figsize=(8.4,4.8),facecolor="#ffffff",layout="constrained"); ax=fig.add_subplot()
    if kind=="Histogram":
        edges=np.histogram_bin_edges(df[feature],bins=bins)
        for name,color in COLORS.items(): ax.hist(df.loc[df.diagnosis.eq(name),feature],bins=edges,alpha=.65,color=color,label=name)
        ax.set(xlabel=feature,ylabel="Count",title=f"Distribution of {feature}"); ax.legend()
    elif kind=="Box Plot":
        bp=ax.boxplot([df.loc[df.diagnosis.eq(g),feature] for g in COLORS],tick_labels=list(COLORS),patch_artist=True)
        for patch,color in zip(bp["boxes"],COLORS.values()):patch.set_facecolor(color);patch.set_alpha(.65)
        ax.set(ylabel=feature,title=f"{feature} by diagnosis")
    elif kind=="Bar Chart":
        c=df.diagnosis.value_counts().reindex(COLORS); bar=ax.bar(c.index,c,color=list(COLORS.values())); ax.bar_label(bar,padding=3); ax.set(ylabel="Cases",title="Diagnosis counts")
    elif kind=="Scatter Plot":
        for name,color in COLORS.items():
            sub=df[df.diagnosis.eq(name)]; ax.scatter(sub[feature],sub[other],s=14,alpha=.65,c=color,label=name,edgecolors="none")
        ax.set(xlabel=feature,ylabel=other,title=f"{other} vs {feature}");ax.legend()
    elif kind=="Heatmap":
        cols=[c for c in features(df) if c.startswith("mean ")]; corr=df[cols].corr()
        im=ax.imshow(corr,vmin=-1,vmax=1,cmap="RdBu_r"); labels=[x.replace("mean ","") for x in cols]
        ax.set_xticks(range(len(cols)),labels,rotation=45,ha="right",fontsize=8);ax.set_yticks(range(len(cols)),labels,fontsize=8)
        for i in range(len(cols)):
            for j in range(len(cols)): ax.text(j,i,f"{corr.iloc[i,j]:.2f}",ha="center",va="center",fontsize=7,color="white" if abs(corr.iloc[i,j])>.65 else "#172C39")
        fig.colorbar(im,ax=ax,label="Pearson r");ax.set_title("Correlation of mean features")
    elif kind=="Normal Q-Q":
        s=df.loc[df.diagnosis.eq("Benign"),feature]; (osm,osr),(slope,intercept,r)=stats.probplot(s)
        ax.scatter(osm,osr,s=14,c=COLORS["Benign"]);ax.plot(osm,slope*osm+intercept,c="#CE5472");ax.set(xlabel="Theoretical quantiles",ylabel="Observed quantiles",title=f"Normal Q-Q: benign {feature}")
    ax.spines[["top","right"]].set_visible(False); ax.grid(alpha=.12,axis="y");return fig

