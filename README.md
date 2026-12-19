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