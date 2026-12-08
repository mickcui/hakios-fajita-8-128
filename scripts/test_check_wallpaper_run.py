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

    def test_collections_poster_errors_block_even_with_native_signals(self):
        errors = (
            "Failed to update static descriptors for com.apple.WallpaperKit.CollectionsPoster; error: (null)",
            "failed to load homeConfig for com.apple.WallpaperKit.CollectionsPoster:configuration:fixture/0-0",
            "Failed to load complication layout from <PRSPosterConfiguration: com.apple.WallpaperKit.CollectionsPoster>",
            "(SWITCHER_FULLQUALITY-(CollectionsPoster)) _populateSnapshotsFromDiskIfPossible; file doesn't exist for definition",
            "com.apple.WallpaperKit.CollectionsPoster finished refresh and found new descriptors' -- Failed; proactive timed out",
        )
        result = analyze("\n".join((DISPLAY, CLASS, SURFACE, *errors)))
        self.assertEqual(result["log_status"], "BLOCKED")
        self.assertEqual([entry["line"] for entry in result["wallpaper_errors"]], list(range(4, 9)))

    def test_layered_heic_composite_and_probe_class_are_accepted(self):
        probe_class = "wallpaper-probe: CollectionsPoster[147] logicalScreenClass='360w-780h@3x~iphone'"
        probe_open = "wallpaper-probe: CollectionsPoster[147] open /System/Library/Wallpaper/Collections/iOS_16~iphone.wallpaperCollection/7400.WWDC_2022-360w-780h@3x~iphone.wallpaper/Wallpaper.plist"
        layer_tex = "MiniIOSurface: CollectionsPoster[147] created surface 18: 1271x1823 'BGRA', 6144 bytes per row"
        bb_surf = "MiniIOSurface: backboardd[13] created surface 1: 1080x2340 'BGRA', 4352 bytes per row"
        snap = "hakios: layers: CALayer 0x1 \"-\" 0,0 360x780 opacity 1 contents <CGImage 0x2> (IP) width = 1080, height = 2340, bpc = 8 of UIImageView"
        result = analyze("\n".join((DISPLAY, probe_class, probe_open, layer_tex, bb_surf, snap)))
        self.assertEqual(result["log_status"], "SIGNALS_PRESENT")
        self.assertEqual(result["requested_classes"][0]["class"], "360w-780h@3x~iphone")
        self.assertEqual(len(result["opened_variants"]), 1)

    def test_probe_wrong_class_still_blocks(self):
        wrong = "wallpaper-probe: CollectionsPoster[147] logicalScreenClass='375w-812h@3x~iphone'"
        result = analyze("\n".join((DISPLAY, wrong, SURFACE)))
        self.assertEqual(result["log_status"], "BLOCKED")
        self.assertIn("WallpaperKit requested a different logical screen class", result["blockers"])

    def test_mobileassetd_coretelephony_is_recorded_without_wallpaper_chain_block(self):
        ct = "failed lookup: name = com.apple.commcenter.coretelephony.xpc, flags = 0x8, requestor = mobileassetd[39], error = 3: No such process"
        result = analyze("\n".join((DISPLAY, CLASS, SURFACE, ct)))
        self.assertEqual(result["log_status"], "SIGNALS_PRESENT")
        self.assertEqual(len(result["lookup_and_activation_errors"]), 1)
        self.assertFalse(result["lookup_and_activation_errors"][0]["wallpaper_chain"])


if __name__ == "__main__":
    unittest.main()
