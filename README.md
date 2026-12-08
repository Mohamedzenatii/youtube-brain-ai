# 🧠 YouTube Brain AI

**A free, multilingual learning assistant for YouTube videos — built for Tech With Zen.**

Paste a public YouTube URL and turn available captions into a concise learning brief with key points, repeated terms, and timestamped highlights.

## Features (V1)

- Extract captions from videos where captions are available and accessible.
- Prefer human-created captions when available.
- Generate an extractive summary and key takeaways locally with Python.
- Display timestamped transcript highlights.
- Optional translation of the learning brief using the public Google Translate service through `deep-translator`.
- Export notes as Markdown.
- Responsive Streamlit interface; works in a mobile browser.

## Important language note

The app can read any language supported by the available YouTube captions. For translated output, enter a language code supported by the translation service (examples: `ar`, `en`, `fr`, `es`, `de`, `tr`). Coverage depends on the source captions and the external translation service. Translation is optional, free-tier availability is not guaranteed, and rate limits or service changes may temporarily interrupt it.

## Run on Android (Termux)

1. Install Termux from its official F-Droid or GitHub distribution.
2. Open Termux and run:

```bash
pkg update && pkg upgrade -y
pkg install python git -y
git clone https://github.com/Mohamedzenatii/youtube-brain-ai.git
cd youtube-brain-ai
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0
```

3. Open the local address shown by Streamlit in your Android browser (usually `http://127.0.0.1:8501`).

## Run on a computer

```bash
git clone https://github.com/Mohamedzenatii/youtube-brain-ai.git
cd youtube-brain-ai
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
streamlit run app.py
```

## Deploy free with Streamlit Community Cloud

1. Sign in at https://share.streamlit.io/ using GitHub.
2. Create an app from `Mohamedzenatii/youtube-brain-ai`.
3. Select branch `main` and main file `app.py`.
4. Deploy. Free hosting has usage and resource limits; availability and policies may change.

## Project structure

```text
youtube-brain-ai/
├── app.py
├── brain.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
└── tests/
    └── test_brain.py
```

## Limitations and responsible use

- This V1 summarizes captions, not the video image, music, or on-screen text.
- A video without accessible captions cannot be summarized by this V1.
- YouTube may restrict transcript access; the app does not bypass private-video access, paywalls, or other restrictions.
- The summary is extractive and should be checked against the original video for important or sensitive decisions.
- Translation uses a third-party public service. Do not submit confidential content.

## Roadmap

- V1: captions, extractive summary, highlights, optional translation, Markdown export.
- V2: optional local speech-to-text (Whisper), chapter detection, richer notes, and downloadable PDF.
- V3: question answering grounded in transcript segments and multilingual interface.

## License

MIT. See [LICENSE](LICENSE).
