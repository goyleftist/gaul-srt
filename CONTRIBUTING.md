# Contributing to gaul-srt

Thanks for helping. The easiest contribution is one new word in the glossary, and you can do it in your browser without installing anything.

## Add a word to the glossary

1. Open [`glossary.json`](glossary.json) on GitHub.
2. Click the pencil icon in the top right of the file.
3. Add your line (see the examples below).
4. Click **Commit changes**, choose **Create a new branch for this commit and start a pull request**, and click **Propose changes**.
5. On the next page, click **Create pull request**.

In the pull request description, include one example of how the word showed up in a real caption. A caption from your own video works well.

### What a good entry looks like

Spelling variants go in the `spelling` section. The left side is the variant, and the right side is the spelling you want in the final caption:

```json
"yg": "yang",
"kapkut": "CapCut"
```

Brand names go in the `brands` list, written with the correct casing:

```json
"TikTok Shop"
```

### Rules for entries

- Keep the JSON valid. Every line except the last one in a section ends with a comma.
- Pick words that mean one thing. If a variant can stand for two different words, leave it out. For example, a short form like `sm` can stand for more than one word.
- Add one word per pull request when you can. Small pull requests get reviewed faster.
- Do not paste movie or TV subtitles into examples. They are copyrighted. Use a caption you wrote or one from your own video.

## Change the code

1. Fork the repo and clone your fork.
2. Make your change in `gaul_srt.py`. The tool uses only the Python standard library, so please do not add packages.
3. Run it on the demo file and check the output:

   ```
   python gaul_srt.py demo-casual.srt
   ```

4. Open a pull request and describe what changed and why.

The open issues labeled `good first issue` are a good place to start.

## Report a problem

Open an issue with:

- the command you ran
- a few caption lines that went wrong (your own text, please)
- what you expected instead

## Bahasa Indonesia

Cara termudah buat bantu: tambah satu kata ke `glossary.json`. Semuanya bisa dari browser, nggak perlu install apa-apa.

1. Buka `glossary.json` di GitHub.
2. Klik ikon pensil di kanan atas.
3. Tambah barisnya, misalnya `"yg": "yang"`.
4. Klik **Commit changes**, pilih **Create a new branch for this commit and start a pull request**, lalu **Propose changes**.
5. Di halaman berikutnya, klik **Create pull request**.

Tulis satu contoh kalimat dari caption asli di deskripsi pull request. Jangan pakai subtitle film, karena itu dilindungi hak cipta. Pastikan format JSON-nya benar: tiap baris diakhiri koma, kecuali baris terakhir di bagiannya.
