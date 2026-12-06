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

    def test_three_line_caption_splits_with_proportional_timestamps_and_renumbering(self):
        blocks = [
            {
                "time": "00:00:00,000 --> 00:00:03,400",
                "text": "satu dua tiga empat lima enam tujuh",
            },
            {
                "time": "00:00:03,400 --> 00:00:05,000",
                "text": "pendek",
            },
        ]
        cleaned = gaul_srt.clean_blocks(blocks, [], width=15)
        self.assertEqual(len(cleaned), 3)
        self.assertEqual(
            cleaned[0],
            {"time": "00:00:00,000 --> 00:00:02,900", "text": "satu dua tiga\nempat lima enam"},
        )
        self.assertEqual(
            cleaned[1],
            {"time": "00:00:02,900 --> 00:00:03,400", "text": "tujuh"},
        )
        self.assertEqual(
            cleaned[2],
            {"time": "00:00:03,400 --> 00:00:05,000", "text": "pendek"},
        )

        srt_output = gaul_srt.write_srt(cleaned)
        self.assertEqual(
            srt_output,
            (
                "1\n00:00:00,000 --> 00:00:02,900\nsatu dua tiga\nempat lima enam\n\n"
                "2\n00:00:02,900 --> 00:00:03,400\ntujuh\n\n"
                "3\n00:00:03,400 --> 00:00:05,000\npendek\n"
            ),
        )

    def test_four_line_caption_splits_into_two_two_line_captions(self):
        blocks = [
            {
                "time": "00:00:10,000 --> 00:00:14,000",
                "text": "aaaa bbbb cccc dddd eeee ffff gggg hhhh",
            }
        ]
        cleaned = gaul_srt.clean_blocks(blocks, [], width=10)
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(
            cleaned[0],
            {"time": "00:00:10,000 --> 00:00:12,000", "text": "aaaa bbbb\ncccc dddd"},
        )
        self.assertEqual(
            cleaned[1],
            {"time": "00:00:12,000 --> 00:00:14,000", "text": "eeee ffff\ngggg hhhh"},
        )

    def test_one_and_two_line_captions_remain_unsplit(self):
        one_line = {"time": "00:00:00,000 --> 00:00:02,500", "text": "halo dunia"}
        two_line = {"time": "00:00:02,500 --> 00:00:05,123", "text": "baris satu dua\nbaris tiga empat"}
        self.assertEqual(gaul_srt.split_caption(one_line), [one_line])
        self.assertEqual(gaul_srt.split_caption(two_line), [two_line])

        cleaned = gaul_srt.clean_blocks([one_line, two_line], [], width=16)
        self.assertEqual(cleaned, [one_line, two_line])

    def test_proportional_split_unbalanced_halves_exact_ms_and_continuity(self):
        block = {
            "time": "00:00:01,000 --> 00:00:02,000",
            "text": "aaaaaaaaaa\nbbbbbbbbbb\ncc",
        }
        parts = gaul_srt.split_caption(block)
        self.assertEqual(len(parts), 2)

        # len("aaaaaaaaaa\nbbbbbbbbbb") = 21, len("cc") = 2, total = 23
        # split_ms = 1000 + round(1000 * 21 / 23) = 1913
        part1_start, part1_end = parts[0]["time"].split(" --> ")
        part2_start, part2_end = parts[1]["time"].split(" --> ")

        self.assertEqual(part1_start, "00:00:01,000")
        self.assertEqual(part1_end, "00:00:01,913")
        self.assertEqual(part1_end, part2_start)
        self.assertEqual(part2_end, "00:00:02,000")

    def test_split_caption_with_html_tags_uses_visible_length(self):
        block = {
            "time": "00:00:00,000 --> 00:00:21,000",
            "text": '<i><b><font color="#ff0000">hello</font></b></i>\n<i>world</i>\nplain text',
        }
        parts = gaul_srt.split_caption(block)
        self.assertEqual(len(parts), 2)
        # Visible lengths: "hello\nworld" (11) vs "plain text" (10) -> 11 / 21 * 21000 = 11000 ms
        self.assertEqual(parts[0]["time"], "00:00:00,000 --> 00:00:11,000")
        self.assertEqual(parts[1]["time"], "00:00:11,000 --> 00:00:21,000")

    def test_timestamp_parsing_and_formatting_across_minute_and_hour_boundaries(self):
        cases = [
            ("00:00:59,999", 59_999),
            ("00:01:00,000", 60_000),
            ("00:59:59,500", 3_599_500),
            ("01:00:00,000", 3_600_000),
            ("02:05:09,042", 7_509_042),
        ]
        for ts, ms in cases:
            self.assertEqual(gaul_srt.parse_timestamp(ts), ms)
            self.assertEqual(gaul_srt.format_timestamp(ms), ts)

        # Dot separator in input should parse and normalize to comma on format.
        self.assertEqual(gaul_srt.parse_timestamp("00:01:02.345"), 62_345)
        self.assertEqual(gaul_srt.format_timestamp(62_345), "00:01:02,345")

        # Splitting across an hour boundary produces exact HH:MM:SS,mmm timestamps.
        block = {
            "time": "00:59:58,000 --> 01:00:02,000",
            "text": "aaa\nbbb\nccc\nddd",
        }
        parts = gaul_srt.split_caption(block)
        self.assertEqual(parts[0]["time"], "00:59:58,000 --> 01:00:00,000")
        self.assertEqual(parts[1]["time"], "01:00:00,000 --> 01:00:02,000")


if __name__ == "__main__":
    unittest.main()
