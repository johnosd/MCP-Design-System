import itertools,unittest
from website_downloader.design_system import identity as I


def context(cid, frame="main", parent=None, mode="desktop", page="p1", state="initial", **content):
    row = {"context_id": cid, "page_id": page, "mode": mode, "state_id": state, "frame_id": frame, "parent_id": parent}
    if content:
        row["ui"] = {"content": content}
    return row


class ColourTests(unittest.TestCase):
    def test_parses_literals_used_by_computed_styles(self):
        self.assertEqual(I.to_css(I.parse_colour("#d6f866")), "rgb(214, 248, 102)")
        self.assertEqual(I.to_css(I.parse_colour("hsl(0 100% 50%)")), "rgb(255, 0, 0)")
        self.assertEqual(I.to_css(I.parse_colour("color(srgb 0 0 1)")), "rgb(0, 0, 255)")
        self.assertEqual(I.to_css(I.parse_colour("oklch(0.627955 0.257683 29.2339)")), "rgb(255, 0, 0)")
        self.assertAlmostEqual(I.parse_colour("rgba(1, 2, 3, 0.5)")[3], .5)
        for invalid in ("var(--x)", "linear-gradient(red, blue)", "rgb(1,2)", "", None, "inherit"):
            self.assertIsNone(I.parse_colour(invalid))

    def test_oklab_round_trip_and_wcag_limits(self):
        for value in ("rgb(10, 12, 10)", "rgb(214, 248, 102)", "rgb(29, 78, 216)"):
            self.assertEqual(I.to_css(I.from_oklab(I.to_oklab(I.parse_colour(value)))), value)
        black, white = I.parse_colour("black"), I.parse_colour("white")
        self.assertAlmostEqual(I.contrast_ratio(black, white), 21)
        self.assertLess(I.contrast_ratio(I.parse_colour("rgba(255,255,255,.1)"), black), 2)

    def test_groups_near_colours_keeps_real_value_and_ignores_order(self):
        uses = [{"value": "rgb(10, 12, 10)", "weight": 5}, {"value": "rgb(11, 13, 11)", "weight": 2},
                {"value": "rgb(24, 28, 24)", "weight": 3}, {"value": "rgba(10, 12, 10, 0.5)", "weight": 1},
                {"value": "rgba(0, 0, 0, 0)", "weight": 99}]
        expected = None
        for order in itertools.permutations(uses):
            groups = [(g["value"], g["weight"], sorted(g["values"])) for g in I.group_colours(order)]
            expected = expected or groups
            self.assertEqual(groups, expected)
        self.assertEqual([g[0] for g in expected], ["rgb(10, 12, 10)", "rgb(24, 28, 24)", "rgba(10, 12, 10, 0.5)"])
        self.assertEqual(expected[0][1], 7)

    def test_neutral_and_distinct_accents(self):
        self.assertLess(I.chroma(I.parse_colour("rgb(120, 122, 120)")), I.CHROMATIC)
        lime, blue = I.parse_colour("rgb(214, 248, 102)"), I.parse_colour("rgb(29, 78, 216)")
        self.assertGreater(I.chroma(lime), I.CHROMATIC)
        self.assertGreater(I.colour_distance(lime, blue), I.DISTINCT_ACCENT)


class ContextTests(unittest.TestCase):
    def test_shell_is_replaced_by_nested_content(self):
        rows = [context("a/main", text_chars=12, frame_cover=1),
                context("a/f1", "f1", "main", text_chars=40, frame_cover=.95),
                context("a/f2", "f2", "f1", text_chars=900, frame_cover=.9)]
        for order in itertools.permutations(rows):
            result = I.choose_contexts(order)
            self.assertEqual(result, {"primary": "a/f2", "content": ["a/f2"], "shells": ["a/f1", "a/main"]})

    def test_small_or_shorter_frames_do_not_replace_main(self):
        rows = [context("a/main", text_chars=500, frame_cover=1),
                context("a/ad", "ad", "main", text_chars=9000, frame_cover=.2),
                context("a/video", "video", "main", text_chars=3, frame_cover=.9)]
        self.assertEqual(I.choose_contexts(rows), {"primary": "a/main", "content": ["a/main"], "shells": []})

    def test_entry_page_then_desktop_and_missing_measurements(self):
        rows = [context("p2/d", page="p2"), context("p1/m", mode="mobile"), context("p1/d"), context("p1/s", state="s1")]
        rows = [rows[1], rows[2], rows[0], rows[3]]
        self.assertEqual(I.choose_contexts(rows)["content"], ["p1/d", "p1/m", "p2/d"])
        self.assertEqual(I.choose_contexts([]), {"primary": None, "content": [], "shells": []})


if __name__ == "__main__":
    unittest.main()
