# Board Reader

A web page that reads a 4x4 letter board from your camera (or a screenshot),
finds every word on it, and traces the longest one.

Files:
- `index.html`: the whole app (camera, letter reading with tesseract.js, solver, path drawing)
- `words.txt`: common English words, one per line, most common first. It is the ENABLE Scrabble list
  filtered by real-world frequency (wordfreq Zipf score: at least 2.5 for 3-6 letters, 3.5 for 7-8,
  4.0 for 9+), with names, places and nationalities removed, so words the game rejects are left out.
  Words of the same length are ranked by their order in this file. Rebuild it with
  `tools/build_words.py` (instructions at the top of that file).

## Run it on your computer
Browsers only allow the camera on `https://` or `localhost`, and the page has to be
served (not opened as a file) so it can load `words.txt`:

    cd board-reader
    python3 -m http.server 8000

Then open http://localhost:8000

## Use it on your phone (GitHub Pages)
1. Create a new public repo, e.g. `board-reader`, and upload `index.html` and `words.txt`.
2. In the repo go to Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
3. After a minute it's live at `https://<your-username>.github.io/board-reader/`.
   Open that on your phone, tap Start camera, and allow camera access.

## Tips
- Fill the white frame with the board's 4x4 tiles (just the tiles, not the tray edge).
- Hold the phone flat over the screen to avoid glare; screen photos can moire, so a
  screenshot upload is the most reliable.
- Any tile it can't read is outlined in red. Tap it and type the letter.
- The first read takes a few seconds while the OCR engine loads; after that it's quick.
