import re
import streamlit as st
from brain import (
    extract_video_id, get_transcript, build_learning_notes,
    translate_text, format_timestamp
)

st.set_page_config(page_title="YouTube Brain AI | Tech With Zen", page_icon="🧠", layout="wide")

st.markdown("""
<style>
.block-container {max-width: 1050px; padding-top: 2rem;}
.hero {padding: 1.5rem; border-radius: 18px; background: linear-gradient(120deg,#111827,#253b63); color: white;}
.hero h1 {margin:0; font-size:2.2rem;}
.hero p {color:#dbeafe; margin-bottom:0;}
.small-muted {color: #888; font-size: .9rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🧠 YouTube Brain AI</h1><p>Understand the important parts of a video — without watching it all. · Tech With Zen</p></div>', unsafe_allow_html=True)
st.write("")

with st.sidebar:
    st.header("⚙️ Settings")
    output_language = st.text_input("Output language code", value="ar", help="Examples: ar (Arabic), en (English), fr (French), es (Spanish), de (German), tr (Turkish).")
    summary_size = st.select_slider("Summary length", options=["Short", "Medium", "Detailed"], value="Medium")
    st.caption("Free mode: uses available YouTube captions and a local extractive summarizer. Translation uses an optional public service and may be rate-limited.")
    st.divider()
    st.markdown("**Tech With Zen**\nAI · Technology · News · Tutorials")

st.subheader("1. Paste a YouTube link")
url = st.text_input("YouTube URL", placeholder="https://www.youtube.com/watch?v=...")
analyze = st.button("🧠 Analyze video", type="primary", use_container_width=True)

if analyze:
    video_id = extract_video_id(url)
    if not video_id:
        st.error("Please enter a valid YouTube video URL.")
        st.stop()
    with st.spinner("Getting available captions..."):
        try:
            transcript, source_language, caption_kind = get_transcript(video_id)
        except Exception as exc:
            st.error(f"Could not retrieve captions: {exc}")
            st.info("This video may have captions disabled, be restricted, or block transcript access. Try another public video with captions.")
            st.stop()

    if not transcript:
        st.error("No usable transcript was found.")
        st.stop()

    notes = build_learning_notes(transcript, summary_size)
    st.session_state["notes"] = notes
    st.session_state["source_language"] = source_language
    st.session_state["caption_kind"] = caption_kind
    st.session_state["video_id"] = video_id
    st.session_state["output_language"] = output_language.strip().lower() or "ar"

if "notes" in st.session_state:
    notes = st.session_state["notes"]
    source_language = st.session_state["source_language"]
    st.success(f"Transcript loaded · source language: {source_language} · captions: {st.session_state['caption_kind']}")
    st.subheader("2. Your learning brief")

    target = st.session_state.get("output_language", "ar")
    content = {
        "summary": notes["summary"],
        "explanation": notes["explanation"],
        "key_points": notes["key_points"],
        "terms": notes["terms"],
    }
    if target and target != source_language:
        if st.button(f"🌍 Translate results to: {target}", use_container_width=True):
            with st.spinner("Translating the learning brief..."):
                try:
                    st.session_state["translated"] = {
                        key: translate_text(value, target) if isinstance(value, str)
                        else [translate_text(item, target) for item in value]
                        for key, value in content.items()
                    }
                    st.success("Translation ready.")
                except Exception as exc:
                    st.warning(f"Translation is temporarily unavailable: {exc}. Showing the original transcript language.")

    result = st.session_state.get("translated", content)
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 📝 Summary")
        st.write(result["summary"])
    with col2:
        st.markdown("### 💡 Simple explanation")
        st.write(result["explanation"])

    st.markdown("### 🎯 Key takeaways")
    for point in result["key_points"]:
        st.markdown(f"- {point}")

    st.markdown("### 📚 Important terms")
    for term in result["terms"]:
        st.markdown(f"- {term}")

    st.markdown("### ⏱️ Transcript highlights")
    for item in notes["highlights"]:
        st.markdown(f"**[{format_timestamp(item['start'])}]** {item['text']}")

    export_text = (
        "# YouTube Brain AI — Learning Notes\n\n"
        f"Video ID: {st.session_state['video_id']}\n"
        f"Source language: {source_language}\n\n"
        f"## Summary\n{result['summary']}\n\n"
        f"## Simple explanation\n{result['explanation']}\n\n"
        "## Key takeaways\n" + "\n".join(f"- {x}" for x in result["key_points"]) +
        "\n\n## Important terms\n" + "\n".join(f"- {x}" for x in result["terms"]) +
        "\n\n## Highlights\n" + "\n".join(f"- [{format_timestamp(x['start'])}] {x['text']}" for x in notes["highlights"])
    )
    st.download_button("⬇️ Download learning notes (.md)", export_text, file_name="youtube-brain-notes.md", mime="text/markdown", use_container_width=True)

st.divider()
st.caption("Important: summaries are generated from captions, not from the video’s visuals. Accuracy depends on caption quality and availability. This project does not bypass private videos, paywalls, or access restrictions.")
