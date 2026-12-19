import unittest
from stats_core import *
class StatisticalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df=load_data()
    def test_data(self):
        self.assertEqual(self.df.shape,(569,31))
        self.assertEqual(self.df.isna().sum().sum(),0)
        self.assertEqual(self.df.duplicated().sum(),0)
        self.assertEqual(self.df.diagnosis.value_counts().to_dict(),{"Benign":357,"Malignant":212})
    def test_probability(self):
        e=empirical(self.df,"Malignant","mean radius",14)
        self.assertAlmostEqual(e["P(A)"],212/569)
        self.assertAlmostEqual(e["P(A given B)"],180/232)
        self.assertAlmostEqual(e["P(A)"]+e["P(A complement)"],1)
    def test_binomial(self):
        p=212/569
        r=binomial(10,4,p)
        self.assertAlmostEqual(r["E(X)"],10*p)
        self.assertAlmostEqual(r["P(X <= k)"]+r["P(X >= k)"]-r["P(X = k)"],1)
    def test_ci(self):
        ci,indices=sample_ci(self.df,"mean radius",50,42)
        self.assertEqual(len(indices),50)
        self.assertAlmostEqual(ci["lower"],12.7058429834)
        self.assertAlmostEqual(ci["upper"],14.6565970166)
    def test_hypotheses(self):
        self.assertGreater(testing(self.df,"One-sample t-test","mean radius")[1],.05)
        for k in ["Welch independent t-test","Chi-square test","One-way ANOVA"]:
            self.assertLess(testing(self.df,k,"mean radius")[1],.05)
        for k in ["Pearson correlation","Spearman correlation"]:
            self.assertGreater(testing(self.df,k,"mean radius","mean perimeter")[0],.99)
    def test_descriptive_shape_metrics(self):
        summary = describe(self.df).loc["mean radius"]

        expected_skewness = self.df["mean radius"].skew()

        expected_cv = (
            self.df["mean radius"].std(ddof=1)
            / self.df["mean radius"].mean()
            * 100
        )

        self.assertAlmostEqual(
            summary["skewness"],
            expected_skewness
        )

        self.assertAlmostEqual(
            summary["coefficient of variation (%)"],
            expected_cv
        )
    def test_cohens_d(self):
        data = pd.DataFrame({
            "diagnosis": ["Malignant"] * 3 + ["Benign"] * 3,
            "mean radius": [4, 5, 6, 1, 2, 3]
        })
        result = cohens_d(data, "mean radius")
        self.assertAlmostEqual(result, 3.0)
    def test_charts(self):
        for k in ["Histogram","Box Plot","Bar Chart","Scatter Plot","Heatmap","Normal Q-Q"]:
            self.assertTrue(plot(self.df,k).axes)
if __name__=="__main__":
    unittest.main(verbosity=2)
