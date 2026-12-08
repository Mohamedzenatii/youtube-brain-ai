import re
from collections import Counter
from urllib.parse import urlparse, parse_qs

STOPWORDS = set("""
the a an and or but if then than so because as at by for from in into of on onto to with is are was were be been being
this that these those it its i you we they he she them his her our your their my me us not no do does did have has had
what which who when where why how can could should would will may might must about above after again all also any both
each few more most other some such only own same very just over under again
le la les un une des du de et ou mais donc car pour par dans sur avec sans est sont être avoir ce cette ces il elle ils
je tu nous vous on que qui quoi dont où pourquoi comment plus moins pas ne au aux en une se son sa ses leur leurs
el la los las un una y o de del en con por para es son fue ser estar que quien como cuando donde
""".split())

def extract_video_id(url: str):
    if not url:
        return None
    value = url.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", value):
        return value
    try:
        parsed = urlparse(value if "://" in value else "https://" + value)
        host = parsed.netloc.lower().split(":")[0]
        if host.endswith("youtu.be"):
            candidate = parsed.path.strip("/").split("/")[0]
        elif host.endswith("youtube.com") or host.endswith("youtube-nocookie.com"):
            if parsed.path == "/watch":
                candidate = parse_qs(parsed.query).get("v", [""])[0]
            else:
                parts = [p for p in parsed.path.split("/") if p]
                candidate = parts[1] if len(parts) > 1 and parts[0] in {"embed", "shorts", "live"} else ""
        else:
            return None
        return candidate if re.fullmatch(r"[A-Za-z0-9_-]{11}", candidate) else None
    except Exception:
        return None

def get_transcript(video_id: str):
    from youtube_transcript_api import YouTubeTranscriptApi
    api = YouTubeTranscriptApi()
    transcript_list = api.list(video_id)
    candidates = list(transcript_list)
    if not candidates:
        raise RuntimeError("No captions are available for this video.")
    # Prefer manually-created captions, then English, then the first available language.
    candidates.sort(key=lambda t: (getattr(t, "is_generated", False), getattr(t, "language_code", "") != "en"))
    chosen = candidates[0]
    fetched = chosen.fetch()
    rows = []
    for item in fetched:
        if hasattr(item, "text"):
            text, start, duration = item.text, item.start, item.duration
        else:
            text, start, duration = item.get("text", ""), item.get("start", 0), item.get("duration", 0)
        clean = re.sub(r"\s+", " ", str(text)).strip()
        if clean:
            rows.append({"text": clean, "start": float(start), "duration": float(duration)})
    if not rows:
        raise RuntimeError("The captions were empty.")
    return rows, getattr(chosen, "language_code", "unknown"), ("auto-generated" if getattr(chosen, "is_generated", False) else "manual")

def _sentences(transcript):
    full = " ".join(row["text"] for row in transcript)
    parts = re.split(r"(?<=[.!?؟。])\s+", full)
    return [p.strip() for p in parts if len(p.strip()) > 25]

def _rank_sentences(sentences, limit):
    words = re.findall(r"[^\W_]+", " ".join(sentences).lower(), flags=re.UNICODE)
    freq = Counter(w for w in words if w not in STOPWORDS and len(w) > 2)
    scored = []
    for index, sentence in enumerate(sentences):
        tokens = re.findall(r"[^\W_]+", sentence.lower(), flags=re.UNICODE)
        score = sum(freq[t] for t in tokens if t not in STOPWORDS) / max(len(tokens), 1)
        scored.append((score, index, sentence))
    chosen = sorted(sorted(scored, reverse=True)[:limit], key=lambda x: x[1])
    return [x[2] for x in chosen]

def build_learning_notes(transcript, size="Medium"):
    sentences = _sentences(transcript)
    if not sentences:
        sentences = [row["text"] for row in transcript if len(row["text"]) > 25]
    limits = {"Short": 3, "Medium": 6, "Detailed": 10}
    summary_sentences = _rank_sentences(sentences, limits.get(size, 6))
    summary = " ".join(summary_sentences) if summary_sentences else "A transcript was found, but there was not enough sentence structure to create a reliable summary."
    explanation = (
        "This is an extractive learning summary: the sentences below were selected from the available captions. "
        "Use the key points and timestamps to review the original context. The tool does not infer visual information."
    )
    words = re.findall(r"[^\W_]+", " ".join(row["text"] for row in transcript), flags=re.UNICODE)
    counts = Counter(w for w in words if len(w) > 4 and w.lower() not in STOPWORDS and not w.isdigit())
    terms = [f"{word} (mentioned {count} times)" for word, count in counts.most_common(8)]
    highlights = transcript[::max(1, len(transcript)//12)][:12]
    return {
        "summary": summary,
        "explanation": explanation,
        "key_points": summary_sentences[:8] or ["Review the timestamped transcript highlights."],
        "terms": terms or ["No repeated keywords could be identified."],
        "highlights": highlights,
    }

def translate_text(text: str, target: str):
    if not text:
        return text
    from deep_translator import GoogleTranslator
    translator = GoogleTranslator(source="auto", target=target)
    # Split into manageable chunks to reduce request failures.
    chunks = [text[i:i+3500] for i in range(0, len(text), 3500)]
    return " ".join(translator.translate(chunk) or chunk for chunk in chunks)

def format_timestamp(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds//3600:02d}:{(seconds%3600)//60:02d}:{seconds%60:02d}"
