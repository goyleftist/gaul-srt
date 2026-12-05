#!/usr/bin/env python3
"""gaul-srt: clean up casual Indonesian subtitle (SRT) files.

Fixes spelling variants with a glossary you can edit, keeps brand names
spelled correctly, and re-wraps lines for vertical video.
Uses only the Python standard library.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

TIME_RE = re.compile(r"^\d{2}:\d{2}:\d{2}[,.]\d{3} --> \d{2}:\d{2}:\d{2}[,.]\d{3}")
HTML_TAG_RE = re.compile(r"<[^>]+>")


def parse_srt(raw):
    """Return a list of {"time": ..., "text": ...} blocks."""
    raw = raw.lstrip("\ufeff").replace("\r\n", "\n").strip()
    blocks = []
    for chunk in re.split(r"\n{2,}", raw):
        lines = chunk.split("\n")
        for i, line in enumerate(lines):
            if TIME_RE.match(line):
                text = ""
                for text_line in (l.strip() for l in lines[i + 1:] if l.strip()):
                    # Lines starting with "-" are separate speaker turns, so
                    # keep each one on its own line instead of joining flat.
                    if not text:
                        text = text_line
                    elif text_line.startswith("-"):
                        text += "\n" + text_line
                    else:
                        text += " " + text_line
                blocks.append({"time": line.strip(), "text": text})
                break
    return blocks


def match_case(original, replacement):
    """Copy the capitalization of the original word onto the replacement."""
    if len(original) > 1 and original.isupper():
        return replacement.upper()
    if original[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def build_rules(glossary):
    """Turn the glossary into (pattern, replacement, adapt_case, label) rules."""
    rules = []
    for wrong, right in glossary.get("spelling", {}).items():
        pattern = re.compile(rf"\b{re.escape(wrong)}\b", re.IGNORECASE)
        rules.append((pattern, right, True, f"{wrong} -> {right}"))
    for name in glossary.get("brands", []):
        pattern = re.compile(rf"\b{re.escape(name)}\b", re.IGNORECASE)
        rules.append((pattern, name, False, f"brand: {name}"))
    return rules


def apply_rules(text, rules, stats):
    for pattern, right, adapt_case, label in rules:
        def swap(match):
            new = match_case(match.group(0), right) if adapt_case else right
            if new != match.group(0):
                stats[label] += 1
            return new
        text = pattern.sub(swap, text)
    return text


def visible_len(text):
    """Return character length excluding HTML tags."""
    return len(HTML_TAG_RE.sub("", text))


def wrap(text, width):
    # Wrap each existing line on its own so speaker turns stay separate.
    return "\n".join(_wrap_segment(segment, width) for segment in text.split("\n"))


def _wrap_segment(text, width):
    words = text.split()
    if not words:
        return text

    lines = []
    current_line = []
    current_len = 0

    for word in words:
        w_len = visible_len(word)
        space = 1 if current_len > 0 and w_len > 0 else 0
        if not current_line or current_len + space + w_len <= width:
            current_line.append(word)
            current_len += space + w_len
        else:
            lines.append(" ".join(current_line))
            current_line = [word]
            current_len = w_len

    if current_line:
        lines.append(" ".join(current_line))

    return "\n".join(lines)


def write_srt(blocks):
    parts = [f"{n}\n{b['time']}\n{b['text']}\n" for n, b in enumerate(blocks, 1)]
    return "\n".join(parts)


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description="Clean casual Indonesian SRT files.")
    ap.add_argument("input", help="SRT file to clean")
    ap.add_argument("-o", "--output", help="output file (default: <input>.clean.srt)")
    ap.add_argument("-g", "--glossary", default=str(here / "glossary.json"),
                    help="glossary JSON file (default: glossary.json next to the script)")
    ap.add_argument("-w", "--width", type=int, default=32,
                    help="max characters per line (default: 32)")
    args = ap.parse_args()

    src = Path(args.input)
    out = Path(args.output) if args.output else src.with_suffix(".clean.srt")
    glossary = json.loads(Path(args.glossary).read_text(encoding="utf-8"))
    rules = build_rules(glossary)

    blocks = parse_srt(src.read_text(encoding="utf-8-sig"))
    if not blocks:
        sys.exit("No subtitle blocks found. Is this an SRT file?")

    stats = Counter()
    for block in blocks:
        block["text"] = wrap(apply_rules(block["text"], rules, stats), args.width)

    out.write_text(write_srt(blocks), encoding="utf-8")

    print(f"Wrote {out} ({len(blocks)} captions)", file=sys.stderr)
    if stats:
        print("Fixes made:", file=sys.stderr)
        for label, count in stats.most_common():
            print(f"  {count:>3}  {label}", file=sys.stderr)
    else:
        print("No glossary fixes needed.", file=sys.stderr)


if __name__ == "__main__":
    main()
