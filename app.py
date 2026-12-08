import os
import tempfile
import streamlit as st
from brain import (
    extract_video_id, get_transcript, transcribe_local_file,
    build_learning_notes, answer_question, translate_text, format_timestamp
)

st.set_page_config(page_title="YouTube Brain AI | Tech With Zen", page_icon="🧠", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1050px; padding-top: 2rem;}
.hero {padding: 1.5rem; border-radius: 18px; background: linear-gradient(120deg,#111827,#253b63); color: white;}
.hero h1 {margin:0; font-size:2.2rem;}
.hero p {color:#dbeafe; margin-bottom:0;}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🧠 YouTube Brain AI</h1><p>Understand videos, extract key ideas, and ask questions. · Tech With Zen</p></div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Settings")
    output_language = st.text_input("Output language code", value="ar", help="Examples: ar, en, fr, es, de, tr.")
    summary_size = st.select_slider("Summary length", options=["Short", "Medium", "Detailed"], value="Medium")
    st.caption("Free-first mode. Captions and extractive summaries are processed locally. Translation uses an optional public service.")
    st.divider()
    st.markdown("**Tech With Zen**\nAI · Technology · News · Tutorials")

st.subheader("1. Get the transcript")
tab_youtube, tab_upload = st.tabs(["▶️ YouTube captions", "🎙️ Local Whisper (upload file)"])

with tab_youtube:
    url = st.text_input("YouTube URL", placeholder="https://www.youtube.com/watch?v=...", key="youtube_url")
    if st.button("Get captions and analyze", type="primary", use_container_width=True):
        video_id = extract_video_id(url)
        if not video_id:
            st.error("Enter a valid YouTube URL.")
        else:
            try:
                with st.spinner("Loading available captions..."):
                    rows, language, source = get_transcript(video_id)
                st.session_state["transcript"] = rows
                st.session_state["source_language"] = language
                st.session_state["transcript_source"] = source
                st.session_state["video_id"] = video_id
                st.session_state.pop("translated", None)
                st.success(f"Loaded {len(rows)} caption segments.")
            except Exception as exc:
                st.error(f"Could not load captions: {exc}")
                st.info("This video may have captions disabled, be restricted, or block transcript access. You can instead upload a media file you are authorized to use in the Whisper tab.")

with tab_upload:
    st.write("Upload an audio/video file that you own or are authorized to process. Whisper runs locally on the machine hosting this app.")
    media = st.file_uploader("Audio or video file", type=["mp3","wav","m4a","mp4","mpeg","mpga","webm","ogg","flac"])
    model_size = st.selectbox("Whisper model", ["tiny", "base", "small"], index=1, help="Tiny is fastest; small is more accurate but needs more RAM and time.")
    if st.button("Transcribe locally with Whisper", use_container_width=True, disabled=media is None):
        temp_path = None
        try:
            suffix = os.path.splitext(media.name)[1] or ".media"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(media.getvalue())
                temp_path = tmp.name
            with st.spinner("Loading Whisper model and transcribing. First run downloads the model; this may take time..."):
                rows, language, source = transcribe_local_file(temp_path, model_size)
            st.session_state["transcript"] = rows
            st.session_state["source_language"] = language
            st.session_state["transcript_source"] = source
            st.session_state["video_id"] = media.name
            st.session_state.pop("translated", None)
            st.success(f"Transcribed {len(rows)} segments. Detected language: {language}.")
        except Exception as exc:
            st.error(str(exc))
        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

if "transcript" in st.session_state:
    rows = st.session_state["transcript"]
    language = st.session_state.get("source_language", "unknown")
    st.divider()
    st.success(f"Transcript ready · {st.session_state.get('transcript_source')} · language: {language}")
    notes = build_learning_notes(rows, summary_size)
    st.subheader("2. Learning brief")
    target = output_language.strip().lower() or language
    content = {"summary": notes["summary"], "explanation": notes["explanation"],
               "key_points": notes["key_points"], "terms": notes["terms"]}
    if target and target != language:
        if st.button(f"🌍 Translate brief to {target}", use_container_width=True):
            try:
                with st.spinner("Translating..."):
                    st.session_state["translated"] = {
                        key: translate_text(value, target) if isinstance(value, str)
                        else [translate_text(item, target) for item in value]
                        for key, value in content.items()
                    }
                st.success("Translation ready.")
            except Exception as exc:
                st.warning(f"Translation unavailable right now: {exc}")
    result = st.session_state.get("translated", content)
    left, right = st.columns(2)
    with left:
        st.markdown("### 📝 Summary")
        st.write(result["summary"])
    with right:
        st.markdown("### 💡 Explanation")
        st.write(result["explanation"])
    st.markdown("### 🎯 Key takeaways")
    for point in result["key_points"]:
        st.markdown(f"- {point}")
    st.markdown("### 📚 Repeated terms")
    for term in result["terms"]:
        st.markdown(f"- {term}")
    st.markdown("### ⏱️ Highlights")
    for item in notes["highlights"]:
        st.markdown(f"**[{format_timestamp(item['start'])}]** {item['text']}")

    st.divider()
    st.subheader("3. Ask the transcript")
    st.caption("Answers are grounded in matching transcript passages. This V2 retrieval feature does not invent information or generate unsupported answers.")
    question = st.text_input("Ask a question about this video", placeholder="What are the three main ideas?")
    if st.button("Find answer in transcript", disabled=not question.strip()):
        matches = answer_question(rows, question)
        st.session_state["qa_matches"] = matches
        st.session_state["qa_question"] = question
    if st.session_state.get("qa_question"):
        st.markdown(f"**Question:** {st.session_state['qa_question']}")
        matches = st.session_state.get("qa_matches", [])
        if matches:
            st.markdown("**Relevant passages from the transcript:**")
            for item in matches:
                st.info(f"[{format_timestamp(item['start'])}] {item['text']}")
        else:
            st.warning("I could not find a matching passage in this transcript. Try different keywords or ask in the transcript's original language.")

    export_text = (
        "# YouTube Brain AI — Learning Notes\n\n"
        f"Source: {st.session_state.get('video_id','uploaded file')}\n"
        f"Language: {language}\n\n## Summary\n{result['summary']}\n\n"
        f"## Explanation\n{result['explanation']}\n\n## Key takeaways\n"
        + "\n".join(f"- {x}" for x in result["key_points"])
        + "\n\n## Repeated terms\n" + "\n".join(f"- {x}" for x in result["terms"])
        + "\n\n## Transcript highlights\n"
        + "\n".join(f"- [{format_timestamp(x['start'])}] {x['text']}" for x in notes["highlights"])
    )
    st.download_button("⬇️ Download notes (.md)", export_text, file_name="youtube-brain-notes.md", mime="text/markdown", use_container_width=True)

st.divider()
st.caption("Privacy and limits: uploaded files are processed by the machine hosting this app and temporary files are deleted after transcription. Whisper is optional and runs locally. YouTube caption access depends on availability and platform restrictions. No private videos, paywalls, or access controls are bypassed.")
