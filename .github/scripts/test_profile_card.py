"""Self-check for profile-card.py with gh stubbed. Run: python3 .github/scripts/test_profile_card.py"""
import importlib.util
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import timedelta
from unittest import mock

spec = importlib.util.spec_from_file_location("profile_card", os.path.join(os.path.dirname(__file__), "profile-card.py"))
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)

IST = timedelta(hours=5, minutes=30)
STATS = dict(contributions=5197, merged_prs=278, upstream_prs=18, upstream_repos=6)


class ProfileCard(unittest.TestCase):
    def test_hours_convert_to_ist(self):
        hist = pc.hours_histogram(["2026-12-07T12:30:00Z", "2026-12-07T18:10:00.000+05:30", "2026-12-07T23:45:00+00:00"], IST)
        self.assertEqual(hist[18], 2)
        self.assertEqual(hist[5], 1)  # 23:45 UTC is 05:15 IST next day
        self.assertEqual(sum(hist), 3)

    def test_render_is_valid_svg_with_numbers_and_red_peak(self):
        hist = [1] * 24
        hist[18] = 9
        svg = pc.render(STATS, hist, pc.THEMES["light"], "IST")
        root = ET.fromstring(svg)
        texts = "".join(t.text or "" for t in root.iter("{http://www.w3.org/2000/svg}text"))
        for s in ("5,197", "278", "18", "6 projects", "peak 18:00"):
            self.assertIn(s, texts)
        red = [r for r in root.iter("{http://www.w3.org/2000/svg}rect") if r.get("fill") == pc.THEMES["light"]["red"]]
        self.assertEqual(len(red), 1)
        self.assertEqual(red[0].get("x"), str(700 + 18 * 18))

    def test_narrow_layout_fits_its_viewbox(self):
        hist = [1] * 24
        hist[18] = 9
        root = ET.fromstring(pc.render(STATS, hist, pc.THEMES["dark"], "IST", "narrow"))
        self.assertEqual(root.get("viewBox"), "0 0 480 380")
        rects = list(root.iter("{http://www.w3.org/2000/svg}rect"))
        red = [r for r in rects if r.get("fill") == pc.THEMES["dark"]["red"]]
        self.assertEqual(red[0].get("x"), str(32 + 18 * 17))
        self.assertTrue(all(float(r.get("x")) + float(r.get("width")) <= 480 for r in rects))

    def test_every_search_is_limited_to_public_repos(self):
        calls = []

        def fake_gh(*args):
            calls.append(args)
            if "graphql" in args:
                return {"data": {"user": {"contributionsCollection": {"contributionCalendar": {"totalContributions": 1}}}}}
            if "search/commits" in args:
                return {"items": [{"commit": {"author": {"date": "2026-12-07T12:30:00Z"}}}]}
            return {"total_count": 1, "items": [{"repository_url": "r"}]}

        with mock.patch.object(pc, "gh", fake_gh), mock.patch.object(pc.time, "sleep"):
            pc.fetch("u")
        queries = [a for c in calls for a in c if a.startswith("q=")]
        self.assertEqual(len(queries), 3)
        for q in queries:
            self.assertIn("is:public", q.split())

    def test_missing_stat_or_no_commits_is_an_error_not_zero(self):
        with self.assertRaises(ValueError):
            pc.render(dict(STATS, merged_prs=None), [1] * 24, pc.THEMES["dark"], "IST")
        with self.assertRaises(ValueError):
            pc.render(STATS, [0] * 24, pc.THEMES["dark"], "IST")

    def test_failed_fetch_leaves_existing_cards_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("light", "dark"):
                with open(os.path.join(d, f"stats-{n}.svg"), "w") as f:
                    f.write("old")
            for broken in (mock.Mock(side_effect=RuntimeError("gh failed")),
                           mock.Mock(return_value=(dict(STATS, upstream_prs=None), ["2026-12-07T12:30:00Z"]))):
                with mock.patch.object(pc, "fetch", broken), mock.patch.object(sys, "argv", ["x", "u", d]):
                    with self.assertRaises(Exception):
                        pc.main()
                for n in ("light", "dark"):
                    with open(os.path.join(d, f"stats-{n}.svg")) as f:
                        self.assertEqual(f.read(), "old")
            self.assertEqual(sorted(os.listdir(d)), ["stats-dark.svg", "stats-light.svg"])

    def test_main_writes_both_themes(self):
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(pc, "fetch", return_value=(STATS, ["2026-12-07T12:30:00Z"])), \
                mock.patch.object(sys, "argv", ["x", "u", d]):
            pc.main()
            self.assertEqual(sorted(os.listdir(d)), ["stats-dark-narrow.svg", "stats-dark.svg", "stats-light-narrow.svg", "stats-light.svg"])
            for f in os.listdir(d):
                ET.parse(os.path.join(d, f))


if __name__ == "__main__":
    unittest.main(verbosity=1)
