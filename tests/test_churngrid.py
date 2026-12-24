import contextlib
import io
import json
import os
import unittest

from t3d2 import churn_grid, cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TELCO = os.path.join(ROOT, "data", "telco_slice.csv")


def base_customer(**over):
    c = {"Contract": "Month-to-month", "InternetService": "Fiber optic", "PaymentMethod": "Electronic check", "TechSupport": "No", "OnlineSecurity": "No", "PaperlessBilling": "Yes", "tenure": 2, "MonthlyCharges": 79.85}
    c.update(over)
    return c


class ChurnGridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = churn_grid.ChurnGridModel.from_csv(TELCO)

    def test_trains_on_real_slice(self):
        self.assertEqual(self.model.n_rows, 30)
        self.assertGreater(self.model.churn_rows, 0)

    def test_high_risk_above_calm_and_action(self):
        hot = self.model.predict(base_customer())
        calm = self.model.predict(base_customer(Contract="Two year", InternetService="DSL", PaymentMethod="Credit card (automatic)", TechSupport="Yes", OnlineSecurity="Yes", PaperlessBilling="No", tenure=60, MonthlyCharges=25.0))
        self.assertGreater(hot["churn_probability"], calm["churn_probability"])
        self.assertEqual(hot["band"], "HIGH")
        self.assertEqual(hot["action"], "SAVE_CALL_WITH_CONTRACT_OFFER")
        self.assertEqual(calm["band"], "LOW")
        self.assertEqual(hot["currency"], "EUR")
        self.assertGreater(hot["monthly_value_at_risk_eur"], calm["monthly_value_at_risk_eur"])

    def test_value_at_risk_is_probability_times_charge(self):
        out = self.model.predict(base_customer(MonthlyCharges=100.0, Contract="One year"))
        self.assertAlmostEqual(out["monthly_value_at_risk_eur"], round(out["churn_probability"] * 100.0, 2))

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            self.model.predict(base_customer(Contract="Lifetime"))
        with self.assertRaises(ValueError):
            self.model.predict(base_customer(tenure=-1))
        with self.assertRaises(ValueError):
            self.model.predict(base_customer(MonthlyCharges=-5))
        with self.assertRaises(ValueError):
            self.model.predict({"Contract": "Two year"})
        with self.assertRaises(ValueError):
            self.model.predict(base_customer(MonthlyCharges="lots"))

    def test_cli_returns_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["churngrid", "--data", TELCO, "--customer", json.dumps(base_customer())])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["model"], "CHURNGRID")

    def test_cli_reports_bad_input(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["churngrid", "--data", TELCO, "--customer", "{not json"])
        self.assertEqual(code, 2)
        self.assertIn("error", json.loads(buf.getvalue()))


if __name__ == "__main__":
    unittest.main()
