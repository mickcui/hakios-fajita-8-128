"""Test that geometry, class selection, and surface allocation are independent gates."""

from pathlib import Path
import runpy
import unittest


analyze = runpy.run_path(str(Path(__file__).with_name("check_wallpaper_run.py")))["analyze"]
DISPLAY = "backboardd [Display] StartWindowServer: main display info: size:{1080,2340} scale:3"
CLASS = "WallpaperKit: Looking for default wallpaper based on deviceProductType 'fixture'; logicalScreenClass: '360w-780h@3x~iphone'."
SURFACE = "MiniIOSurface: CollectionsPoster[126] created surface 5: 1080x2340 'BGRA', 4352 bytes per row"


class WallpaperEvidenceTest(unittest.TestCase):
    def test_matching_log_keeps_visible_output_unverified(self):
        result = analyze("\n".join((DISPLAY, CLASS, SURFACE)))
        self.assertEqual(result["log_status"], "SIGNALS_PRESENT")
        self.assertEqual(result["visible_output_and_persistence"], "UNVERIFIED")

    def test_posterboard_surface_does_not_prove_collection_output(self):
        result = analyze("\n".join((DISPLAY, CLASS, SURFACE.replace("CollectionsPoster", "PosterBoard"))))
        self.assertEqual(result["log_status"], "UNVERIFIED")
        self.assertIn("native-sized CollectionsPoster surface", result["missing"])

    def test_earlier_one_pixel_surface_and_ipc_failure_are_reported(self):
        tiny = SURFACE.replace("1080x2340", "1x1")
        failure = "failed lookup: name = com.apple.mobileassetd.v2, flags = 0x8, requestor = CollectionsPoster[126], error = 3: No such process"
        result = analyze("\n".join((tiny, failure, DISPLAY, CLASS, SURFACE)))
        self.assertEqual(result["log_status"], "BLOCKED")
        self.assertEqual(len(result["blockers"]), 2)
        self.assertEqual(result["lookup_and_activation_errors"][0]["lines"], [2])

    def test_old_display_and_a_separate_springboard_lookup(self):
        old = DISPLAY.replace("1080,2340} scale:3", "750,1624} scale:2")
        failure = "failed lookup: name = com.apple.homed.xpc, requestor = SpringBoard[8], error = 3: No such process"
        result = analyze("\n".join((old, failure)))
        self.assertEqual(result["log_status"], "BLOCKED")
        self.assertEqual(len(result["blockers"]), 1)
        self.assertFalse(result["lookup_and_activation_errors"][0]["wallpaper_chain"])


if __name__ == "__main__":
    unittest.main()
