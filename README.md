# gaul-srt

Clean up casual Indonesian subtitle (SRT) files.

Captions of casual speech can mix spellings of the same word (`gak`, `ga`, `enggak`, `nggak`) and miss the casing of brand names (`tiktok`, `capcut`). gaul-srt fixes both from a glossary you can edit, and re-wraps the lines so they fit vertical video.

It does not transcribe anything. You give it an SRT you already have. It needs no AI model, no internet, and no packages beyond Python itself, so it runs on any laptop.

## Example

Before:

```
gak usah ribet, udh banget gampang kok caranya di tiktok
```

After:

```
nggak usah ribet, udah banget
gampang kok caranya di TikTok
```

## Quick start

You need Python 3.8 or newer.

```
git clone https://github.com/goyleftist/gaul-srt.git
cd gaul-srt
python gaul_srt.py demo-casual.srt
```

The tool writes `demo-casual.clean.srt` and prints every fix it made. On Windows, use `py` if `python` is not found.

## Options

| Option | What it does | Default |
|---|---|---|
| `input` | The SRT file to clean | required |
| `-o`, `--output` | Where to write the result | `<input>.clean.srt` |
| `-g`, `--glossary` | Glossary file to use | `glossary.json` next to the script |
| `-w`, `--width` | Maximum characters per line | 32 |

## The glossary

`glossary.json` has two sections:

```json
{
  "spelling": { "gak": "nggak", "udh": "udah" },
  "brands": ["TikTok", "CapCut"]
}
```

- `spelling` maps a variant to the spelling you want. Capitalization carries over, so `Gak` becomes `Nggak`.
- `brands` lists names with their correct casing. Any casing in the caption is replaced with the one you list.

Edit the file to match how you write. Your changes apply on the next run.

## What it does not do yet

- It does not fix words that the captioning tool misheard, unless you add them to the glossary.
- It joins multi-line captions into one line before wrapping, so speaker lines that start with a hyphen run together.
- It wraps long captions into more than two lines instead of splitting them into separate timed captions.
- It counts HTML tags like `<i>` toward the line width.

## Contributing

The easiest way to help is to add words to `glossary.json`. Open the file, add a line, and send a pull request. Please include one example of how the word showed up in a real caption. Do not paste movie or TV subtitles, since they are copyrighted. The steps are in [CONTRIBUTING.md](CONTRIBUTING.md), and you can do all of them in the browser.

Good first issues:

1. Handle speaker lines that start with a hyphen.
2. Split captions that wrap to more than two lines into separate timed captions.
3. Ignore HTML tags when counting line width.
4. Add Javanese and Sundanese words to the starter glossary.

## Bahasa Indonesia

gaul-srt merapikan file subtitle (.srt) untuk video bahasa gaul. Kamu kasih file SRT, lalu tool ini menyamakan ejaan yang beda-beda (`gak`, `ga`, `enggak` jadi `nggak`), membetulkan huruf besar nama brand (`TikTok`, `CapCut`), dan memendekkan baris supaya pas di video vertikal.

Tool ini nggak butuh internet dan jalan di laptop apa aja.

Cara pakai:

```
python gaul_srt.py file-kamu.srt
```

Mau nambah kata? Edit `glossary.json`, lalu kirim pull request. Kasih satu contoh kalimat dari caption asli, tapi jangan pakai subtitle film karena itu dilindungi hak cipta.

## License

See the `LICENSE` file.
