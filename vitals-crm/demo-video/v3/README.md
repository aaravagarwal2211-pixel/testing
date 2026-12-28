# The product video

Makes `demo-video/out/vitals-crm-demo-3.mp4` from the real app, on made-up data, with free tools only.

| File | What it does |
|---|---|
| `story.mjs` | The whole script: what is said, the caption, and what is pressed. Change words and steps here. |
| `seed.mjs` | Builds the made-up business in a new database file. |
| `voice.py` | Speaks each line with Kokoro (free, Apache 2.0, runs on this computer). |
| `facts.mjs` | Collects what the backend slides show from a real server: answers, refusals, tests, speed. |
| `capture.mjs` | Drives the real app and takes a sharp picture after every step. Stops if a button is missing. |
| `slides.js`, `stage.html`, `stage.js`, `timeline.mjs` | The slides, the frame, the pointer, zooms and transitions. |
| `render.mjs` | Draws every frame, 60 a second, with four browsers side by side. |
| `sound.py` | Makes quiet music, lowers it under the voice, and writes subtitles and chapter marks. |

To make it again:

1. Install Playwright with Chromium, ffmpeg, and the Python packages `kokoro-onnx`, `soundfile` and `numpy`.
2. Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the releases of `thewh1teagle/kokoro-onnx` on GitHub into one folder.
3. Run `sh make.sh <work folder> <voice folder> <python>`. It takes about 30 minutes.

The speed slide needs a large sample database: set `BIG_DB` to its path and `BIG_PASSWORD` to its admin password.

- One chapter: `node capture.mjs <work folder> stock`. Several chapters can run at the same time.
- A look at single moments: `node render.mjs <work folder> stills 12.5 60`, then open `<work folder>/stills`.
- The method (look at every screen, rehearse every button, then record) follows the `ui-demo` and `motion-foundations` guides of ECC (`affaan-m/ECC`, MIT licence).
