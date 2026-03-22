import re, pathlib
from youtube_transcript_api import YouTubeTranscriptApi

OUTPUT_DIR = pathlib.Path("C:/dev/podcast-transcripts/vergecast")

EPISODES = [
    # (video_id, title, date)
    ("d_s-owPs-G8", "The future of code is exciting and terrifying", "2026-03-17"),
    ("IvDnGRFMmgE", "How Claude Code Claude Codes", "2026-02-24"),
    ("ok-NBCg8tGk", "How Epstein became a tech influencer", "2026-02-06"),
    ("3R5ovQeMehY", "Siri is a Gemini", "2026-01-16"),
    ("GDqMUrqsL_E", "Everything is gambling now", "2025-12-16"),
    ("eu33dkX-rrY", "A very human vision for going all in on AI", "2025-12-07"),
]

def slugify(t):
    t = t.lower().strip()
    t = re.sub(r"[^\w\s-]", "", t)
    t = re.sub(r"[-\s]+", "-", t)
    return t[:120]

ytt = YouTubeTranscriptApi()

for vid, title, date in EPISODES:
    print(f"Fetching: {title}...")
    try:
        transcript = ytt.fetch(vid, languages=['en'])
        text = '\n\n'.join(s.text for s in transcript)
        words = len(text.split())

        slug = slugify(title)
        fn = f"{date}-{slug}.md"
        content = f"""---
title: "{title}"
date: {date}
source: https://www.youtube.com/watch?v={vid}
podcast: The Vergecast
transcript_source: YouTube auto-generated
---

# {title}

{text}
"""
        (OUTPUT_DIR / fn).write_text(content, encoding="utf-8")
        print(f"  [OK] {fn} ({words:,} words)")
    except Exception as e:
        print(f"  [FAIL] {e}")

print("Done.")
