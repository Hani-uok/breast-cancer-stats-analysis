# Breast Cancer Wisconsin | Statistical Analysis

Probability and Statistics group project. Koya University, Software Engineering Department.  

**Team:** Hani Mohamad, Haryad Ardalan, Hastyar Majid.

## Run
Install Python 3.11 or later with Tkinter support. In this folder:
```sh
python -m pip install -r requirements.txt
python app.py
jupyter notebook analysis.ipynb
```

The app is a desktop GUI; it runs locally, without a medical prediction model or internet access. The bundled dataset is shared under CC BY 4.0. It contains 569 rows, 30 measured features and the diagnosis label (ID is omitted by the scikit-learn distribution).

**Data source:** Wolberg, W., Mangasarian, O., Street, N., & Street, W. (1993). Breast Cancer Wisconsin (Diagnostic). UCI Machine Learning Repository. https://doi.org/10.24432/C5DW2B

## What is included
- `dataset/wdbc.csv`: 569 observations with diagnosis and 30 measurements.
- `stats_core.py`: reusable statistical functions.
- `analysis.ipynb`: executed notebook, with explanations and plots.
- `app.py`: interactive Tkinter GUI with four required tabs.
- `final_report.pdf`: final research report.
- `presentation_final.pptx`: classroom slide deck.
- `figures/`: reproducible charts and all-feature descriptive statistics.
- `test_statistics.py`: eight automated correctness checks.

## GUI screenshots

| Data explorer | Descriptive and visuals |
|---|---|
| ![Data explorer](screenshots/data_explorer.png) | ![Histogram](screenshots/descriptive_visuals.png) |
| **Probability calculator** | **Hypothesis testing lab** |
| ![Probability calculator](screenshots/probability_calculator.png) | ![Hypothesis lab](screenshots/hypothesis_lab.png) |

## Test
```sh
python test_statistics.py
python test_gui.py
python app.py
```

The GUI uses the same statistical functions as the notebook. It supports diagnosis/variable filters, IQR outliers, interactive charts, fitted normal and binomial probabilities, and multiple tests with live alpha interpretation.

## Reading the code

Start with the worked calculations in `analysis.ipynb`, then read the corresponding
functions in `stats_core.py`. The main statistical operations follow the NumPy and
SciPy patterns used in the course practice examples:

- Descriptive statistics: `np.mean`, `np.median`, `np.var`, `np.std`,
  `np.percentile` and the IQR and CV formulas. Use `ddof=1` for sample variance.
- Probability: count events, divide by the appropriate total, and use
  `stats.binom.pmf`, `stats.binom.cdf` and `stats.norm.cdf`.
- Inference: `ttest_1samp`, `ttest_ind(equal_var=False)`,
  `chi2_contingency(correction=False)`, and `f_oneway`. Compare the p-value
  with alpha using an if/else decision. The confidence interval uses
  Student's t rather than Z because the population standard deviation is unknown.
- Visualizations: Matplotlib plots, embedded in the desktop window using its
  Figure and Axes interface.

Pandas handles CSV loading, filtering and tables. Tkinter handles the GUI;
Spearman correlation, Shapiro-Wilk, Q-Q plots and Cohen's d supplement the
course examples or satisfy the assignment's specific requirements. The
`build_notebook.py` script is an optional reproducibility helper, not the
statistical analysis itself.

## Statistical interpretation
The source population is limited. A p-value is not the probability the null hypothesis is true. An observed malignant fraction is not a clinical estimate; radius 14 is an illustrative threshold. No classifier is trained.

### Additional descriptive measures

The descriptive summary includes skewness and coefficient of variation.

- Skewness measures the asymmetry of a distribution.
- Positive skewness indicates a longer right tail.
- Negative skewness indicates a longer left tail.
- The coefficient of variation compares standard deviation to the mean as a percentage.
- A larger coefficient of variation indicates greater relative variability for positive means.

## Versions
- v1.0-notebook: core notebook and report.
- v2.0-gui: GUI, screenshots, tests and presentation.


### Effect Size (Cohen's d)

Cohen's d measures the standardized difference between the means of malignant and benign groups.

- 0.2: Small effect.
- 0.5: Medium effect.
- 0.8: Large effect.

These thresholds are general guidelines.
A positive value means the malignant group has a higher mean.
## GUI Improvements

- Cohen's d is displayed in the Hypothesis Testing Lab.
- Filtered dataset records can be exported to CSV.
- Data Explorer supports readable columns and horizontal scrolling.
- Automated GUI testing verifies filtered CSV exports.
