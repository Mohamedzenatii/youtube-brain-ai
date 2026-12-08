# 🧠 YouTube Brain AI

**A free-first, multilingual video learning assistant by Tech With Zen.**

Turn available YouTube captions or your own uploaded media into learning notes. Ask questions and find relevant passages with timestamps.

## V2 features

- Fetch available captions from public YouTube videos.
- Prefer human-created captions when available.
- Extractive summary, key takeaways, repeated terms, and timestamped highlights.
- Optional translation to language codes supported by the translation service.
- **Optional local Whisper transcription** for user-uploaded audio/video files.
- **Transcript Q&A retrieval**: finds relevant passages and timestamps. It does not fabricate answers.
- Markdown export.
- Streamlit interface suitable for mobile browsers.

## Important: what "multilingual" means

The app can process the language of captions it can access. Whisper can detect many spoken languages in uploaded files. Translation coverage depends on the external translation provider and may be rate-limited. No system can guarantee every language for every video.

## Run on Android with Termux

Basic captions mode:

```bash
pkg update && pkg upgrade -y
pkg install python git -y
git clone https://github.com/Mohamedzenatii/youtube-brain-ai.git
cd youtube-brain-ai
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0
```

Open `http://127.0.0.1:8501` in your Android browser.

### Optional Whisper on Android

Whisper requires more storage, RAM, CPU time, and compatible native dependencies. It may be very slow or fail on some Android devices. Install only if your Termux environment supports it:

```bash
pip install -r requirements-whisper.txt
```

Start with the `tiny` model. The first run downloads model weights. For reliable Whisper performance, a computer is recommended.

## Run on a computer

```bash
git clone https://github.com/Mohamedzenatii/youtube-brain-ai.git
cd youtube-brain-ai
python -m venv .venv
# Activate the environment
pip install -r requirements.txt
streamlit run app.py
```

Optional local Whisper:

```bash
pip install -r requirements-whisper.txt
```

Choose the Whisper tab, upload a media file you own or are authorized to process, and select a model. Whisper runs on the host machine; no paid API key is needed. Model weights are downloaded on first use.

## Free deployment

The captions and retrieval features can be deployed on Streamlit Community Cloud, subject to its current resource limits. Local Whisper is not recommended on a small free cloud instance because model downloads, memory, CPU, and execution time may exceed its limits.

Deploy from https://share.streamlit.io/ using repository `Mohamedzenatii/youtube-brain-ai`, branch `main`, file `app.py`.

## Project structure

```text
youtube-brain-ai/
├── app.py
├── brain.py
├── requirements.txt
├── requirements-whisper.txt
├── README.md
├── .gitignore
├── .streamlit/config.toml
├── tests/test_brain.py
└── .github/workflows/tests.yml
```

## Accuracy, privacy, and responsible use

- Summaries and Q&A are grounded in transcript text, not visual scenes, slides, or on-screen text.
- Q&A returns matching source passages instead of inventing a natural-language answer.
- If captions are unavailable, use the optional Whisper upload workflow with a file you are authorized to process.
- The app does not download YouTube videos or bypass private-video access, paywalls, or other restrictions.
- Uploaded media is temporarily written for local Whisper processing and the temporary file is deleted after processing. The transcript remains in Streamlit session memory while the session is active.
- Translation is an optional third-party service; do not send confidential transcripts to it.

## Roadmap

- V1: captions, extractive summary, translation, Markdown export.
- V2: local Whisper upload, transcript question retrieval, expanded language handling.
- Future: semantic retrieval, chapter extraction, PDF export, and optional local language-model explanations.

## License

MIT. See [LICENSE](LICENSE).
