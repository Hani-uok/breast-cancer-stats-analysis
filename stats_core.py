"""Statistical calculations shared by the notebook and GUI."""

from pathlib import Path

import pandas as pd
import numpy as np
from scipy import stats
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "dataset" / "wdbc.csv"
COLORS = {"Benign": "#008D86", "Malignant": "#CE5472"}


def load_data():
    return pd.read_csv(DATA)


def features(df):
    return df.select_dtypes(include="number").columns.tolist()


# Descriptive statistics
def outliers(data):
    q1, q3 = np.percentile(data, [25, 75])
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    return (data < lower) | (data > upper)


def describe(df):
    summary = {}
    for feature in features(df):
        data = df[feature]
        mean = np.mean(data)
        median = np.median(data)

        # Use the recorded frequencies to handle tied modes.
        modes = data.mode()
        mode_frequency = data.value_counts().max()
        mode = np.nan
        mode_count = 0
        if mode_frequency > 1:
            mode = modes.iloc[0]
            mode_count = len(modes)

        # ddof=1 gives sample variance and standard deviation.
        data_range = np.ptp(data.to_numpy())
        variance = np.nan
        std = np.nan
        if len(data) > 1:
            variance = np.var(data.to_numpy(), ddof=1)
            std = np.std(data.to_numpy(), ddof=1)

        q1, q2, q3 = np.percentile(data, [25, 50, 75])
        p10, p90 = np.percentile(data, [10, 90])
        cv = np.nan
        if mean != 0:
            cv = std / mean * 100

        summary[feature] = {
            "mean": mean,
            "median": median,
            "mode": mode,
            "mode count": mode_count,
            "mode frequency": mode_frequency,
            "range": data_range,
            "variance": variance,
            "std": std,
            "skewness": data.skew(),
            "coefficient of variation (%)": cv,
            "min": data.min(),
            "Q1": q1,
            "Q2": q2,
            "Q3": q3,
            "P10": p10,
            "P90": p90,
            "max": data.max(),
            "IQR outliers": outliers(data).sum(),
        }
    return pd.DataFrame(summary).T


def group_stats(df, feature):
    return df.groupby("diagnosis")[feature].agg(
        ["count", "mean", "median", "std", "min", "max"]
    )


# Probability = favorable outcomes / total outcomes
def empirical(df, diagnosis, feature, threshold):
    event_a = df["diagnosis"] == diagnosis
    event_b = df[feature] > threshold
    total = len(df)
    a_count = int(event_a.sum())
    b_count = int(event_b.sum())
    joint_count = int((event_a & event_b).sum())

    p_a = a_count / total
    p_b = b_count / total
    p_joint = joint_count / total
    p_a_given_b = np.nan
    p_b_given_a = np.nan
    if b_count > 0:
        p_a_given_b = joint_count / b_count
    if a_count > 0:
        p_b_given_a = joint_count / a_count

    return {
        "P(A)": p_a,
        "P(A complement)": 1 - p_a,
        "P(B)": p_b,
        "P(A and B)": p_joint,
        "P(A given B)": p_a_given_b,
        "P(B given A)": p_b_given_a,
        "A count": a_count,
        "B count": b_count,
        "joint count": joint_count,
    }


def binomial(n, k, p):
    exact_probability = stats.binom.pmf(k, n, p)
    cumulative_probability = stats.binom.cdf(k, n, p)
    # Survival function gives P(X > k-1), or P(X >= k).
    at_least_probability = stats.binom.sf(k - 1, n, p)
    expected_value = n * p
    variance = n * p * (1 - p)
    return {
        "P(X = k)": exact_probability,
        "P(X <= k)": cumulative_probability,
        "P(X >= k)": at_least_probability,
        "E(X)": expected_value,
        "Var(X)": variance,
    }


def normal(df, feature, group, lower, upper):
    data = df[feature]
    if group != "All":
        data = df.loc[df["diagnosis"] == group, feature]
    mean = np.mean(data)
    std = np.std(data.to_numpy(), ddof=1)
    lower_probability = stats.norm.cdf(lower, mean, std)
    upper_probability = stats.norm.cdf(upper, mean, std)
    fitted_probability = upper_probability - lower_probability
    observed_probability = data.between(lower, upper).sum() / len(data)
    shapiro_result = stats.shapiro(data)
    return {
        "mean": mean,
        "standard deviation": std,
        "P(lower <= X <= upper), fitted": fitted_probability,
        "observed interval fraction": observed_probability,
        "Shapiro p": shapiro_result.pvalue,
    }


# Inference: population standard deviation is unknown, so use a t interval.
def sample_ci(df, feature, n=50, seed=42):
    sample = df.sample(n=n, random_state=seed)[feature]
    mean = np.mean(sample)
    sample_std = np.std(sample.to_numpy(), ddof=1)
    standard_error = sample_std / np.sqrt(n)
    lower, upper = stats.t.interval(
        0.95, n - 1, loc=mean, scale=standard_error
    )
    return {
        "n": n,
        "mean": mean,
        "sample sd": sample_std,
        "SE": standard_error,
        "lower": lower,
        "upper": upper,
    }, sample


def testing(df, kind, feature, other="mean texture", reference=14,
            threshold=14, group="All"):
    benign = df.loc[df["diagnosis"] == "Benign", feature]
    malignant = df.loc[df["diagnosis"] == "Malignant", feature]

    if kind == "One-sample t-test":
        data = df[feature]
        if group != "All":
            data = df.loc[df["diagnosis"] == group, feature]
        statistic, p_value = stats.ttest_1samp(data, reference)
        h0 = f"Mean of {feature} ({group}) equals {reference:g}"
        detail = (
            f"Observed mean = {data.mean():.4g}; n={len(data)}. "
            "Assumes independent observations; t-test is robust with large samples."
        )
    elif kind == "Welch independent t-test":
        statistic, p_value = stats.ttest_ind(benign, malignant, equal_var=False)
        h0 = f"Population means of {feature} are equal across diagnosis groups"
        detail = (
            f"Benign mean = {benign.mean():.4g}; malignant mean = {malignant.mean():.4g}. "
            "Welch test allows unequal variances."
        )
    elif kind == "One-way ANOVA":
        statistic, p_value = stats.f_oneway(benign, malignant)
        h0 = f"Group means of {feature} are equal"
        detail = (
            "Two diagnosis groups. Classical ANOVA assumes independent, roughly normal "
            "residuals and equal group variances; use Welch for unequal variances."
        )
    elif kind == "Chi-square test":
        table = pd.crosstab(df["diagnosis"], df[feature] > threshold)
        if table.shape != (2, 2):
            raise ValueError("Choose a threshold that splits the data into two categories.")
        statistic, p_value, dof, expected = stats.chi2_contingency(
            table, correction=False
        )
        h0 = f"Diagnosis and {feature} > {threshold:g} are independent"
        minimum_expected = expected.min()
        if minimum_expected >= 5:
            warning = "Expected counts adequate."
        else:
            warning = "Warning: small expected count; chi-square approximation may be unreliable."
        detail = (
            f"2x2 counts: {table.to_dict()}; minimum expected count = "
            f"{minimum_expected:.4g}. {warning}"
        )
    elif kind == "Pearson correlation":
        statistic, p_value = stats.pearsonr(df[feature], df[other])
        h0 = "Population linear correlation equals zero"
        detail = (
            f"{feature} versus {other}. Coefficient measures linear association; "
            "correlation is not causation."
        )
    elif kind == "Spearman correlation":
        statistic, p_value = stats.spearmanr(df[feature], df[other])
        h0 = "Population rank correlation equals zero"
        detail = f"{feature} versus {other}. Coefficient measures monotonic association."
    else:
        raise ValueError("Unknown test")
    return float(statistic), float(p_value), h0, detail


def cohens_d(df, feature="mean radius"):
    malignant = df.loc[df["diagnosis"] == "Malignant", feature]
    benign = df.loc[df["diagnosis"] == "Benign", feature]
    n1 = len(malignant)
    n2 = len(benign)
    pooled_variance = (
        (n1 - 1) * malignant.var() + (n2 - 1) * benign.var()
    ) / (n1 + n2 - 2)
    pooled_std = np.sqrt(pooled_variance)
    return float((malignant.mean() - benign.mean()) / pooled_std)


# Matplotlib figures: use an Axes rather than plt.show() to embed in Tkinter.
def plot(df, kind, feature="mean radius", other="mean texture", bins=24):
    fig = Figure(figsize=(8.4, 4.8), facecolor="#ffffff", layout="constrained")
    ax = fig.add_subplot()

    if kind == "Histogram":
        edges = np.histogram_bin_edges(df[feature], bins=bins)
        for name, color in COLORS.items():
            data = df.loc[df["diagnosis"] == name, feature]
            ax.hist(data, bins=edges, alpha=0.65, color=color, label=name)
        ax.set_xlabel(feature)
        ax.set_ylabel("Count")
        ax.set_title(f"Distribution of {feature}")
        ax.legend()
    elif kind == "Box Plot":
        groups = []
        for name in COLORS:
            groups.append(df.loc[df["diagnosis"] == name, feature])
        boxes = ax.boxplot(groups, tick_labels=list(COLORS), patch_artist=True)
        for patch, color in zip(boxes["boxes"], COLORS.values()):
            patch.set_facecolor(color)
            patch.set_alpha(0.65)
        ax.set_ylabel(feature)
        ax.set_title(f"{feature} by diagnosis")
    elif kind == "Bar Chart":
        counts = df["diagnosis"].value_counts().reindex(COLORS)
        bars = ax.bar(counts.index, counts, color=list(COLORS.values()))
        ax.bar_label(bars, padding=3)
        ax.set_ylabel("Cases")
        ax.set_title("Diagnosis counts")
    elif kind == "Scatter Plot":
        for name, color in COLORS.items():
            data = df[df["diagnosis"] == name]
            ax.scatter(data[feature], data[other], s=14, alpha=0.65,
                       c=color, label=name, edgecolors="none")
        ax.set_xlabel(feature)
        ax.set_ylabel(other)
        ax.set_title(f"{other} vs {feature}")
        ax.legend()
    elif kind == "Heatmap":
        columns = []
        for name in features(df):
            if name.startswith("mean "):
                columns.append(name)
        correlation = df[columns].corr()
        image = ax.imshow(correlation, vmin=-1, vmax=1, cmap="RdBu_r")
        labels = [name.replace("mean ", "") for name in columns]
        ax.set_xticks(range(len(columns)), labels, rotation=45, ha="right", fontsize=8)
        ax.set_yticks(range(len(columns)), labels, fontsize=8)
        for i in range(len(columns)):
            for j in range(len(columns)):
                value = correlation.iloc[i, j]
                color = "#172C39"
                if abs(value) > 0.65:
                    color = "white"
                ax.text(j, i, f"{value:.2f}", ha="center", va="center",
                        fontsize=7, color=color)
        fig.colorbar(image, ax=ax, label="Pearson r")
        ax.set_title("Correlation of mean features")
    elif kind == "Normal Q-Q":
        data = df.loc[df["diagnosis"] == "Benign", feature]
        (theoretical, observed), (slope, intercept, r) = stats.probplot(data)
        ax.scatter(theoretical, observed, s=14, c=COLORS["Benign"])
        ax.plot(theoretical, slope * theoretical + intercept, c="#CE5472")
        ax.set_xlabel("Theoretical quantiles")
        ax.set_ylabel("Observed quantiles")
        ax.set_title(f"Normal Q-Q: benign {feature}")

    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.12, axis="y")
    return fig
