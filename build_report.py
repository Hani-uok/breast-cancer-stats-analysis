from pathlib import Path
import textwrap, os
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from stats_core import *
os.chdir(Path(__file__).resolve().parent)
df=load_data(); p=empirical(df,"Malignant","mean radius",14); b=binomial(10,4,p["P(A)"]);norm=normal(df,"mean radius","Benign",10,14);ci,_=sample_ci(df,"mean radius")
navy="#123743"; teal="#008D86"; rose="#CE5472";gray="#425D67"
def page(pdf,section,title,paras,chart=None):
    fig=plt.figure(figsize=(8.27,11.69),facecolor="white")
    fig.text(.075,.955,"KOYA UNIVERSITY  /  PROBABILITY & STATISTICS",fontsize=10,color=teal,weight="bold")
    fig.text(.075,.91,section.upper(),fontsize=10,color=rose,weight="bold")
    fig.text(.075,.873,title,fontsize=22,color=navy,weight="bold")
    y=.828
    for head,body in paras:
        fig.text(.075,y,head,fontsize=12,color=navy,weight="bold");y-=.030
        lines=textwrap.wrap(body,82)
        fig.text(.075,y,"\n".join(lines),fontsize=10.5,color=gray,va="top",linespacing=1.45)
        y-=.023*len(lines)+.026
    if chart:
        ax=fig.add_axes([.075,.11,.85,max(.22,y-.13)])
        ax.imshow(plt.imread(chart));ax.axis("off")
    fig.text(.075,.048,"Source: UCI Breast Cancer Wisconsin (Diagnostic), DOI 10.24432/C5DW2B",fontsize=8,color=gray)
    fig.text(.925,.048,f"{pdf.get_pagecount()+1:02d}",fontsize=9,color=teal,ha="right")
    pdf.savefig(fig);plt.close(fig)
with PdfPages("final_report.pdf") as pdf:
    page(pdf,"Research report","Breast Cancer Wisconsin",[
        ("Statistical analysis of diagnostic measurements","Hani Mohamad, Haryad Ardalan, Hastyar Majid | Software Engineering Department | Koya University | Instructor: Mr. Kewan | December 2026"),
        ("Research questions","How do benign and malignant measurements differ? What empirical and theoretical probabilities apply? Do hypothesis tests support group differences and associations?"),
        ("Executive summary","The dataset contains 569 observations and 30 numeric measurements. Benign cases number 357 and malignant cases number 212. Mean radius is 12.1465 for benign and 17.4628 for malignant observations. Welch's test supports a difference in mean radius; radius and perimeter have a very strong association. The analyses are educational, not a medical diagnosis or classification model."),
        ("Source and scope","Wolberg, W., Mangasarian, O., Street, N., & Street, W. (1993). Breast Cancer Wisconsin (Diagnostic). UCI Machine Learning Repository. https://doi.org/10.24432/C5DW2B. CC BY 4.0. The scikit-learn copy omits identifiers and includes 30 numerical attributes plus diagnosis.")
    ])
    page(pdf,"01 Dataset exploration","Data quality and structure",[
        ("Variables","Measurements from digitized fine-needle aspirate images describe cell nuclei: radius, texture, perimeter, area, smoothness, compactness, concavity, concave points, symmetry and fractal dimension. Each has mean, standard error and worst-value summary. Diagnosis is categorical."),
        ("Quality checks",f"Shape: {len(df)} rows and {len(df.columns)} columns including diagnosis. Missing cells: {df.isna().sum().sum()}. Duplicate rows: {df.duplicated().sum()}. Benign: 357 (62.74%); malignant: 212 (37.26%). No records were removed."),
        ("Interpretation","The class counts show that benign cases are more frequent in this sample. The sample is not necessarily representative of the global population.")
    ],"figures/bar_chart.png")
    d=describe(df).loc["mean radius"]
    page(pdf,"02 Descriptive statistics","Mean radius and variability",[
        ("Central tendency",f"Mean = sum/n = {d['mean']:.4f}; median = center ordered value = {d['median']:.4f}; mode = most frequent recorded value = {d['mode']:.4f} (frequency {d['mode frequency']:.0f}, tied modes {d['mode count']:.0f})."),
        ("Dispersion and percentiles",f"Range = max - min = {d['range']:.4f}; sample variance = sum of squared deviations/(n-1) = {d['variance']:.4f}; standard deviation = square root of variance = {d['std']:.4f}. Q1 = {d['Q1']:.3f}, Q2 = {d['Q2']:.3f}, Q3 = {d['Q3']:.3f}; P10 = {d['P10']:.3f}, P90 = {d['P90']:.3f}."),
        ("Outliers and group comparison",f"IQR = Q3-Q1. Flag values outside Q1-1.5 IQR or Q3+1.5 IQR: {int(d['IQR outliers'])} mean-radius cases. These may reflect genuine measurements. Benign mean 12.1465 (SD 1.7805); malignant mean 17.4628 (SD 3.2040). All 30-variable summaries appear in the notebook and CSV.")
    ],"figures/box_plot.png")
    page(pdf,"03 Visual evidence","Distributions differ",[
        ("Histogram","The mean-radius distributions overlap; malignant cases generally have larger radius. The histogram uses identical bins for both groups."),
        ("Box plot interpretation","The median and middle half of malignant radius values sit higher than the benign group's. Malignant cases also show greater dispersion. Separation is imperfect, so neither plot supports individual diagnosis.")
    ],"figures/histogram.png")
    page(pdf,"03 Visual evidence","Related measurements",[
        ("Scatter plot","Mean radius and mean perimeter are strongly positively related, reflecting their geometric relationship. Points are colored by diagnosis. The relationship does not imply causation.")
    ],"figures/scatter_plot.png")
    page(pdf,"03 Visual evidence","Correlation structure",[
        ("Heatmap","Pearson r measures linear association from -1 to +1. Radius, perimeter and area are strongly positively related. Correlations between the ten mean features indicate overlapping information.")
    ],"figures/heatmap.png")
    page(pdf,"04 Probability","From counts to probability",[
        ("Basic and complementary probability",f"Event A = malignant. P(A) = 212/569 = {p['P(A)']:.4f}; P(A complement) = 357/569 = {p['P(A complement)']:.4f}."),
        ("Joint and conditional probability",f"Event B = mean radius > 14 (illustrative threshold, not a clinical cutoff). P(B) = 232/569 = {p['P(B)']:.4f}; P(A and B) = 180/569 = {p['P(A and B)']:.4f}; P(A given B) = 180/232 = {p['P(A given B)']:.4f}. The malignant fraction among B cases is greater than the overall malignant fraction."),
        ("Binomial distribution",f"X = count of malignant observations in 10 independent draws with replacement, p = 212/569. P(X=k) = C(n,k)p^k(1-p)^(n-k). P(X=4) = {b['P(X = k)']:.4f}; P(X<=4) = {b['P(X <= k)']:.4f}; P(X>=4) = {b['P(X >= k)']:.4f}."),
        ("Expected value and variance",f"E(X) = np = {b['E(X)']:.4f}; Var(X) = np(1-p) = {b['Var(X)']:.4f}. Over repeated groups of 10 draws we expect about 3.73 malignant labels; variance measures dispersion.")
    ])
    page(pdf,"04 Probability","Normal distribution assessment",[
        ("Fitted model",f"Benign mean radius has mean {norm['mean']:.4f} and SD {norm['standard deviation']:.4f}. Model X ~ Normal(mean, SD squared). P(10 <= X <= 14) = F(14)-F(10) = {norm['P(lower <= X <= upper), fitted']:.4f}; observed fraction = {norm['observed interval fraction']:.4f}."),
        ("Normality investigation",f"Shapiro-Wilk p = {norm['Shapiro p']:.4f}; at alpha .05 we fail to reject normality, which does not prove normality. Q-Q plot shows agreement in the center and deviations at the tails. The model is a descriptive approximation.")
    ],"figures/normal_q-q.png")
    page(pdf,"05 Inference","Sampling and confidence intervals",[
        ("Population and sample","A target population might be comparable breast-mass samples; the 569 historical observations are the available sample. A reproducible simple random subsample of 50 rows without replacement uses seed 42."),
        ("95% confidence interval",f"Sample mean = {ci['mean']:.4f}; sample SD = {ci['sample sd']:.4f}; SE = s/sqrt(n) = {ci['SE']:.4f}; t critical = {stats.t.ppf(.975,49):.4f} with 49 degrees of freedom. Interval = mean +/- t*SE = [{ci['lower']:.4f}, {ci['upper']:.4f}]."),
        ("Interpretation","Under repeated sampling from an appropriate population and usual independent-observation assumptions, about 95% of such intervals would capture the population mean. This demonstration uses the ordinary t interval without finite-population correction.")
    ])
    tests=[]
    for kind in ["One-sample t-test","Welch independent t-test","Chi-square test","One-way ANOVA","Pearson correlation","Spearman correlation"]:
        stat,pv,h0,detail=testing(df,kind,"mean radius","mean perimeter",14,14,"All")
        tests.append((kind,f"H0: {h0}. Statistic = {stat:.5g}; p = {'< 1e-300 (numerical underflow)' if pv==0 else f'{pv:.4g}'}. {'Reject H0' if pv<.05 else 'Fail to reject H0'} at alpha=.05. {detail}"))
    page(pdf,"05 Inference","Hypothesis tests",[
        ("Decision rule","H1: corresponding difference or association exists. Reject H0 if p < .05. A p-value is the probability of a statistic at least as extreme under H0 and model assumptions, not the probability H0 is true.")
    ]+tests[:3])
    page(pdf,"05 Inference","ANOVA and correlations",tests[3:]+[
        ("Assumptions and multiple comparisons","Welch is preferred when comparing two groups with unequal variance; ANOVA assumes equal variances. These tests are exploratory and no multiplicity correction is used. Pearson evaluates linear association and Spearman monotonic rank association.")
    ])
    page(pdf,"06 Discussion","Conclusions and limitations",[
        ("Research question 1","Malignant measurements are larger on average for mean radius and area. The box plot, histogram and Welch test support this group difference, although distributions overlap."),
        ("Research question 2","The empirical malignant fraction is 37.26%; among observations with mean radius > 14, it is 77.59%. The binomial example shows independent sampling with replacement; the normal approximation is checked against the data."),
        ("Research question 3","Welch and chi-square tests reject their null hypotheses at .05. The one-sample radius test against the illustrative reference 14 fails to reject. Pearson and Spearman reveal very strong positive radius-perimeter association."),
        ("Limitations","One historical dataset, possible selection bias, correlated variables, multiple exploratory tests, imbalanced class counts, and no external clinical validation. Association is not causation, and these sample fractions are not population prevalence."),
        ("Conclusion","Probability and descriptive and inferential statistics provide an interpretable study of measurements and class differences. They cannot diagnose patients or establish clinical decision thresholds."),
        ("Reference","UCI dataset: https://doi.org/10.24432/C5DW2B. Python libraries: pandas, NumPy, SciPy and Matplotlib. Full calculations and reproducible charts are provided in analysis.ipynb.")
    ])


