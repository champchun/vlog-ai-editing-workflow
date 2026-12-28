import unittest
from engine.dji_color_probe import classify, exiftool_evidence, ffprobe_evidence


def evidence(gamma=None, model="PP-041"):
    tags = {"com.dji.camera.CameraModel": model, "color_transfer": "bt709"}
    if gamma is not None:
        tags["com.dji.camera.ColorGammaSxS"] = gamma
    return ffprobe_evidence({"format": {"tags": tags}})


class ColorProbeTests(unittest.TestCase):
    def test_dlog(self):
        plan = classify(evidence("D-Log"))
        self.assertEqual(plan["action"], "APPLY_OFFICIAL_LUT")
        self.assertIn("D-Log to Rec.709", plan["lut_filename"])

    def test_dlog2(self):
        plan = classify(evidence("D-Log2"))
        self.assertEqual(plan["action"], "APPLY_OFFICIAL_LUT")
        self.assertIn("D-Log2 to Rec.709", plan["lut_filename"])

    def test_normal(self):
        for gamma in ("Normal", "Rec.709"):
            self.assertEqual(classify(evidence(gamma))["action"], "BYPASS_LUT")

    def test_missing_not_inferred_from_bt709(self):
        self.assertEqual(classify(evidence())["color_profile"], "unknown")

    def test_unrecognized(self):
        self.assertEqual(classify(evidence("new-log"))["action"], "BLOCKED")

    def test_unsupported(self):
        for gamma in ("Rec.2100 HLG", "D-Log M"):
            self.assertEqual(classify(evidence(gamma))["action"], "BLOCKED")

    def test_wrong_model(self):
        self.assertEqual(classify(evidence("D-Log", "other"))["action"], "BLOCKED")

    def test_cross_tool_conflict(self):
        exif = exiftool_evidence("[Keys] DjiCameraColorGammaSxS : D-Log2")
        self.assertEqual(classify(evidence("D-Log") + exif)["reason"], "GAMMA_CONFLICT")

    def test_duplicate_gamma_conflict(self):
        exif = exiftool_evidence("[Keys] DjiCameraColorGammaSxS : D-Log2\n[Keys] DjiCameraColorGammaSxS : D-Log")
        self.assertEqual(classify(evidence() + exif)["reason"], "GAMMA_CONFLICT")

    def test_exiftool_fallback(self):
        exif = exiftool_evidence("[QuickTime] DjiCameraColorGammaSxS : D-Log2\n[Keys] DjiCameraCameraModel : PP-041\n[Keys] DjiCameraWhiteBalance : 4200\n[Keys] DjiCameraWhiteBalance : 5")
        self.assertEqual(classify(exif)["action"], "APPLY_OFFICIAL_LUT")
        self.assertEqual(len(exif), 4)


if __name__ == "__main__":
    unittest.main()
