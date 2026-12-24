import contextlib
import csv
import io
import json
import os
import unittest

from t3d2 import tubecheck, cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CXR = os.path.join(ROOT, "data", "cxr_slice_features.csv")


def base_image(**over):
    img = {"file_name": "SYN-0001.jpeg", "width": 1500, "height": 1200, "components": 1, "precision": 8, "file_bytes": 200000, "bytes_per_pixel": 0.10}
    img.update(over)
    return img


class TubeCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = tubecheck.TubeReference.from_csv(CXR)

    def test_reference_from_real_slice(self):
        self.assertEqual(self.ref.n_rows, 24)
        self.assertGreater(self.ref.median_bpp, 0)
        self.assertGreater(self.ref.mad_bpp, 0)

    def test_real_slice_is_evaluated_without_diagnosis(self):
        with open(CXR, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        statuses = []
        for row in rows:
            rec = {"file_name": row["file_name"], "width": int(row["width"]), "height": int(row["height"]), "components": int(row["components"]), "precision": int(row["precision"]), "file_bytes": int(row["file_bytes"]), "bytes_per_pixel": float(row["bytes_per_pixel"])}
            out = self.ref.predict(rec)
            statuses.append(out["status"])
            self.assertIn(out["status"], {"PASS", "REVIEW", "FLAG"})
            self.assertIn("does not diagnose", out["diagnostic_output"])
        self.assertEqual(statuses.count("FLAG"), 0)
        self.assertGreaterEqual(statuses.count("PASS"), 20)

    def test_non_grayscale_or_16bit_flags(self):
        rgb = self.ref.predict(base_image(components=3, precision=8))
        self.assertEqual(rgb["status"], "FLAG")
        self.assertIn("components_not_grayscale", rgb["hard_findings"])
        deep = self.ref.predict(base_image(precision=16))
        self.assertEqual(deep["status"], "FLAG")
        self.assertIn("precision_not_8_bit", deep["hard_findings"])

    def test_bpp_outlier_goes_to_review(self):
        out = self.ref.predict(base_image(bytes_per_pixel=0.9))
        self.assertEqual(out["status"], "REVIEW")
        self.assertIn("bytes_per_pixel_outside_reference_band", out["soft_findings"])

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            self.ref.predict(base_image(width=-1))
        with self.assertRaises(ValueError):
            self.ref.predict(base_image(components=2))
        with self.assertRaises(ValueError):
            self.ref.predict({"file_name": "x.jpeg"})
        with self.assertRaises(ValueError):
            self.ref.predict(base_image(bytes_per_pixel="big"))

    def test_cli_returns_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["tubecheck", "--reference", CXR, "--image", json.dumps(base_image())])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["model"], "TUBECHECK")


if __name__ == "__main__":
    unittest.main()
