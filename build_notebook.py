import json, io, contextlib, base64
from pathlib import Path
import os
from stats_core import *
os.chdir(Path(__file__).resolve().parent)
cells=[]; env={"display":lambda x:None}
def md(s):cells.append({"cell_type":"markdown","metadata":{},"source":s.splitlines(True)})
def code(s,figure=False):
    out=io.StringIO()
    with contextlib.redirect_stdout(out):exec(s,env)
    outputs=[]
    if out.getvalue():outputs.append({"output_type":"stream","name":"stdout","text":out.getvalue().splitlines(True)})
    if figure:
        f=env["fig"]; buf=io.BytesIO();f.savefig(buf,format="png",dpi=130,bbox_inches="tight");outputs.append({"output_type":"display_data","data":{"image/png":base64.b64encode(buf.getvalue()).decode(),"text/plain":["<Matplotlib figure>"]},"metadata":{}})
    cells.append({"cell_type":"code","execution_count":sum(c["cell_type"]=="code" for c in cells)+1,"metadata":{},"source":s.splitlines(True),"outputs":outputs})
md("""# Breast Cancer Wisconsin (Diagnostic)
## Probability and Statistics | Group project
**Hani Mohamad, Haryad Ardalan, Hastyar Majid**  
Koya University — Software Engineering Department

**Research questions:** (1) How do measured nuclear characteristics differ between benign and malignant observations? (2) What empirical and theoretical probabilities can we estimate? (3) Do statistical tests support a difference or association?

This is an educational statistical study, not a screening or diagnosis tool. Source: Wolberg, Mangasarian, Street & Street (1993), UCI Machine Learning Repository, [DOI](https://doi.org/10.24432/C5DW2B), CC BY 4.0. The packaged scikit-learn copy preserves the 30 features and omits the original ID.""")
md("## 1. Dataset exploration\nMeasurements were extracted from digitized fine-needle aspirate images: radius, texture, perimeter, area, smoothness, compactness, concavity, concave points, symmetry and fractal dimension. Each has mean, standard error and worst (mean of the three largest values) summaries. Diagnosis is categorical; the measurements are quantitative.")
code(r"""import numpy as np
from scipy import stats
from stats_core import (load_data, features, describe, group_stats, outliers,
                        plot, empirical, binomial, normal, sample_ci, testing, cohens_d)
try: from IPython.display import display
except ImportError: pass
df = load_data()
print('Rows and columns:', df.shape)
print('Measurement features:', len(features(df)))
print(df.diagnosis.value_counts())
print('Missing cells:', df.isna().sum().sum())
print('Duplicate rows:', df.duplicated().sum())
print(df.head(5).iloc[:, :8].to_string(index=False))""")
md("There are 569 observations, 30 numerical variables plus diagnosis. No missing cells or identical rows are found. The class counts are not balanced; benign is more common in this dataset. We retain all rows, including flagged outliers.")
md("## 2. Descriptive statistics\nMean = sum / n; median = middle ordered value; mode = most frequent value (first listed if tied; frequency and number tied are shown). Range = max minus min. Sample variance = sum of squared deviations / (n−1); standard deviation is its square root. Q1, Q2, Q3 and P10/P90 describe ordered values; outliers lie outside Q1 − 1.5 IQR or Q3 + 1.5 IQR, with IQR = Q3 − Q1. Continuous variables can have multiple modes due to recorded precision.")
md("Worked example: calculate the statistics of mean radius directly, then use the shared function to repeat the calculations for all 30 measurements. The NumPy operations follow the same pattern as the descriptive-statistics practice examples.")
code(r"""radius = df['mean radius'].to_numpy()
mean = np.mean(radius)
median = np.median(radius)
variance = np.var(radius, ddof=1)
std = np.std(radius, ddof=1)
q1, q2, q3 = np.percentile(radius, [25, 50, 75])
iqr = q3 - q1
cv = std / mean * 100
print('Mean:', round(mean, 5))
print('Median:', round(median, 5))
print('Sample variance:', round(variance, 5))
print('Sample standard deviation:', round(std, 5))
print('IQR:', round(iqr, 5))
print('CV (%):', round(cv, 5))""")
code(r"""summary = describe(df)
print(summary.round(5).to_string())
summary.to_csv('figures/descriptive_statistics.csv')""")
code(r"""for f in ['mean radius','mean texture','mean area','mean smoothness']:
    print('\n',f)
    print(group_stats(df,f).round(5).to_string())
print('\nMean radius IQR outliers:',outliers(df['mean radius']).sum())""")
md("Mean radius, area and texture tend to be higher in malignant observations; smoothness shows a smaller difference. Compare within each variable, because their scales differ. IQR flags unusual measurements, not invalid data.")
md("Mean radius has a positive skewness of 0.94238, indicating a right-skewed distribution. Its coefficient of variation is 24.94%, meaning its standard deviation is approximately 24.94% of its mean.")
md("## 3. Visualizations")
for kind,interpret,feat,other in [
("Histogram","The radius distributions overlap but malignant cases are shifted toward larger values.","mean radius","mean texture"),
("Box Plot","Malignant mean-radius median and spread are larger, with points outside the whiskers.","mean radius","mean texture"),
("Bar Chart","Benign cases outnumber malignant cases in the dataset; counts are not population prevalence.","mean radius","mean texture"),
("Scatter Plot","Mean radius and perimeter have a strong positive relationship; type groups overlap.","mean radius","mean perimeter"),
("Heatmap","Radius, perimeter and area are strongly correlated; highly related measurements contain overlapping information.","mean radius","mean texture"),
("Normal Q-Q","Benign radius quantiles roughly follow the line centrally but departures at the ends should be considered.","mean radius","mean texture")]:
    md("### "+kind+"\n"+interpret)
    code(f"fig = plot(df, {kind!r}, {feat!r}, {other!r})\nfig.savefig('figures/{kind.lower().replace(' ','_')}.png',dpi=160,bbox_inches='tight')\n# Display the chart in Jupyter\ndisplay(fig)",True)
md("## 4. Probability\nA = malignant; B = mean radius > 14 (an illustrative threshold, not a clinical boundary). Empirical P(A) = count(A)/569; complement = 1−P(A); joint = count(A∩B)/569; conditional P(A|B) = count(A∩B)/count(B).")
code(r"""event_a = df['diagnosis'] == 'Malignant'
event_b = df['mean radius'] > 14
a_count = event_a.sum()
b_count = event_b.sum()
joint_count = (event_a & event_b).sum()
print('P(A) =', round(a_count / len(df), 6))
print('P(A and B) =', round(joint_count / len(df), 6))
print('P(A given B) =', round(joint_count / b_count, 6))

# Use the same shared function for every probability.
p = empirical(df, 'Malignant', 'mean radius', 14)
for label, value in p.items():
    print(label, '=', round(value, 6))""")
md("The conditional probability is higher than the overall malignant fraction, showing an association in the dataset. It is not an individual's risk.")
md("### Binomial distribution\nLet X count malignant cases in 10 independent draws **with replacement** from this dataset, using p = 212/569. P(X=k) = C(n,k)p^k(1−p)^(n−k). E(X)=np and Var(X)=np(1−p).")
code(r"""n = 10
k = 4
success_probability = p['P(A)']
exact_probability = stats.binom.pmf(k, n, success_probability)
print('P(X = 4) using PMF:', round(exact_probability, 6))
for label, value in binomial(n, k, success_probability).items():
    print(label, '=', round(value, 6))""")
md("The expected number is about 3.73 cases out of 10 over repeated draws; the variance describes dispersion, not an observed count.")
md("### Normal distribution investigation\nFit a normal model to benign mean radius using the sample mean and standard deviation. Compare empirical and fitted probability for 10 to 14. Shapiro–Wilk H0 is normality; reject if p < .05. Inspect the earlier Q-Q plot too. A normal approximation is not exact.")
code(r"""for label, value in normal(df, 'mean radius', 'Benign', 10, 14).items():
    print(label, '=', round(value, 8))""")
md("## 5. Inferential statistics\nThe target population would be comparable breast-mass samples; our available dataset is a limited observational sample, not a representative global sample. For demonstration a simple random sample of 50 rows is drawn without replacement using seed 42. The usual t interval assumes independent observations from a population, and is an approximate demonstration without a finite-population correction.")
code(r"""ci, sample = sample_ci(df, 'mean radius', 50, 42)
print('Selected row indices:', sample.index.tolist())
print(ci)
# Unknown population SD: use the sample SD and a t interval.
standard_error = np.std(sample.to_numpy(), ddof=1) / np.sqrt(len(sample))
lower, upper = stats.t.interval(0.95, len(sample)-1,
                                loc=np.mean(sample), scale=standard_error)
print('95% confidence interval:', (lower, upper))""")
md("The 95% confidence interval estimates the mean radius of an appropriate source population under sampling assumptions. Over repeated samples, about 95% of such intervals would cover the true mean; this does not mean there is a 95% probability the fixed mean lies in a particular computed interval.")
md("### Hypothesis tests\nSignificance level α = 0.05. For each test: H1 is a difference or association; reject H0 when p < α, otherwise fail to reject. P-value is the chance of a test statistic at least as extreme under H0 and model assumptions. It does not measure the probability H0 is true. These are illustrative analyses; no multiplicity correction, causal claim or clinical conclusion.")
code(r"""# Direct example of the independent t-test taught in class.
benign = df.loc[df['diagnosis'] == 'Benign', 'mean radius']
malignant = df.loc[df['diagnosis'] == 'Malignant', 'mean radius']
t_stat, p_value = stats.ttest_ind(benign, malignant, equal_var=False)
print('Welch t-statistic:', t_stat)
print('p-value:', p_value)
if p_value < 0.05:
    print('Reject H0')
else:
    print('Fail to reject H0')

# Run all the required tests using the shared function.
for kind,feature,other,reference,threshold,group in [
    ('One-sample t-test','mean radius','mean texture',14,14,'All'),
    ('Welch independent t-test','mean radius','mean texture',14,14,'All'),
    ('Chi-square test','mean radius','mean texture',14,14,'All'),
    ('One-way ANOVA','mean radius','mean texture',14,14,'All'),
    ('Pearson correlation','mean radius','mean perimeter',14,14,'All'),
    ('Spearman correlation','mean radius','mean perimeter',14,14,'All')]:
    statistic, p_value, h0, detail = testing(df, kind, feature, other, reference, threshold, group)
    if p_value < 0.05:
        decision = 'Reject H0'
    else:
        decision = 'Fail to reject H0'
    p_display = p_value
    if p_value == 0:
        p_display = '< 1e-300 (numerical underflow)'
    print(kind, '\n H0:', h0, '\n Statistic:', statistic, 'p=', p_display,
          '\n Decision:', decision, '\n', detail, '\n')""")
md("The one-sample comparison uses 14 as an illustrative benchmark. Welch's test directly compares group means and allows unequal variances. Chi-square assesses association after categorizing radius. ANOVA is shown for two groups and requires equal variances, so Welch is preferred for this comparison. Pearson measures linear association; Spearman measures rank association. The strong positive radius–perimeter correlation is expected from their geometric relationship.")
md("### Effect Size (Cohen's d)")
code(r"""print("Cohen's d:", round(cohens_d(df, "mean radius"), 4))""")
md("Cohen's d is approximately 2.2055, indicating a large standardized difference between malignant and benign mean radius measurements.")
md("## 6. Discussion and conclusion\n- Malignant observations have substantially greater mean radius and area on average, with considerable overlap.\n- Empirical probabilities, a binomial model with replacement, and a fitted normal distribution demonstrate distinct probability concepts.\n- The tests support diagnosis–radius association and strong radius–perimeter association under their assumptions; they do not establish causation.\n- Limitations: one historical dataset, possible selection bias, class imbalance, correlated features, no clinical validation, and multiple exploratory tests. The dataset does not estimate global prevalence.\n- Conclusion: descriptive and inferential statistics explain group patterns without training a classifier. Results are academic and cannot diagnose individuals.")
Path('analysis.ipynb').write_text(json.dumps({"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python","version":"3"}},"nbformat":4,"nbformat_minor":4},indent=1),encoding="utf-8")



