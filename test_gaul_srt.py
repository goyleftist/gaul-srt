import unittest
from pathlib import Path

import gaul_srt


class TestGaulSrt(unittest.TestCase):
    def test_wrap_ignores_html_tags_for_width(self):
        text = "<i>aku suka sekali makan nasi</i>"
        # Visible text is 31 chars, which fits in width=32 even though raw text is 38 chars.
        self.assertEqual(gaul_srt.wrap(text, 32), text)

    def test_wrap_keeps_html_tags_across_wrapped_lines(self):
        text = "<i>satu dua tiga empat</i> <b>lima enam tujuh</b>"
        wrapped = gaul_srt.wrap(text, 20)
        self.assertIn("<i>", wrapped)
        self.assertIn("</i>", wrapped)
        self.assertIn("<b>", wrapped)
        self.assertIn("</b>", wrapped)
        for line in wrapped.splitlines():
            self.assertLessEqual(gaul_srt.visible_len(line), 20)

    def test_hyphen_speaker_lines_stay_separate(self):
        raw = "1\n00:00:01,000 --> 00:00:04,000\n- halo, apa kabar?\n- baik, kamu gimana?\n"
        blocks = gaul_srt.parse_srt(raw)
        self.assertEqual(blocks[0]["text"], "- halo, apa kabar?\n- baik, kamu gimana?")
        wrapped = gaul_srt.wrap(blocks[0]["text"], 32)
        self.assertEqual(wrapped.splitlines(), ["- halo, apa kabar?", "- baik, kamu gimana?"])

    def test_speaker_line_wraps_within_itself(self):
        raw = "1\n00:00:01,000 --> 00:00:06,000\n- halo apa kabar teman semuanya\n- baik sekali, kamu sendiri gimana?\n"
        wrapped = gaul_srt.wrap(gaul_srt.parse_srt(raw)[0]["text"], 20)
        lines = wrapped.splitlines()
        self.assertEqual(lines[0], "- halo apa kabar")
        self.assertTrue(lines[1].startswith("teman"))
        self.assertTrue(any(l.startswith("- baik") for l in lines))
        for line in lines:
            self.assertLessEqual(gaul_srt.visible_len(line), 20)

    def test_plain_lines_still_join(self):
        raw = "1\n00:00:01,000 --> 00:00:04,000\naku mau cerita\nsedikit dulu\n"
        self.assertEqual(gaul_srt.parse_srt(raw)[0]["text"], "aku mau cerita sedikit dulu")

    def test_continuation_line_joins_its_speaker_turn(self):
        raw = "1\n00:00:01,000 --> 00:00:04,000\n- halo\nlagi di mana?\n"
        self.assertEqual(gaul_srt.parse_srt(raw)[0]["text"], "- halo lagi di mana?")

    def test_sample_srt_matches_expected(self):
        here = Path(__file__).resolve().parent
        glossary = gaul_srt.json.loads((here / "glossary.json").read_text(encoding="utf-8"))
        rules = gaul_srt.build_rules(glossary)
        blocks = gaul_srt.parse_srt((here / "sample.srt").read_text(encoding="utf-8-sig"))
        stats = gaul_srt.Counter()
        for block in blocks:
            block["text"] = gaul_srt.wrap(gaul_srt.apply_rules(block["text"], rules, stats), 32)
        expected = (here / "sample.clean.srt").read_text(encoding="utf-8")
        self.assertEqual(gaul_srt.write_srt(blocks), expected)


if __name__ == "__main__":
    unittest.main()
