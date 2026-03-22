import requests, re, pathlib
from youtube_transcript_api import YouTubeTranscriptApi

HEADERS = {"User-Agent": "Mozilla/5.0"}

PODCASTS = {
    "pivot": {
        "search": "pivot kara swisher scott galloway podcast",
        "match": ["pivot"],
    },
    "prof-g": {
        "search": "prof g pod scott galloway podcast",
        "match": ["prof g"],
    },
    "on-with-kara-swisher": {
        "search": "on with kara swisher podcast full episode",
        "match": ["on with kara swisher"],
    },
    "kafka-on-media": {
        "search": "peter kafka media podcast 2026",
        "match": ["kafka"],
    },
    "mixed-signals": {
        "search": "mixed signals ben smith max tani semafor podcast",
        "match": ["mixed signals", "semafor"],
    },
}

def find_episodes(search_query, match_terms, limit=8):
    url = f"https://www.youtube.com/results?search_query={search_query.replace(' ', '+')}"
    resp = requests.get(url, headers=HEADERS)
    pairs = re.findall(r'"videoId":"([^"]+)".*?"text":"([^"]{10,120}?)"', resp.text)
    results = []
    seen = set()
    for vid, title in pairs:
        if vid in seen:
            continue
        if any(kw in title.lower() for kw in match_terms):
            results.append((vid, title))
            seen.add(vid)
        if len(results) >= limit:
            break
    return results

def slugify(t):
    t = t.lower().strip()
    t = re.sub(r"[^\w\s-]", "", t)
    t = re.sub(r"[-\s]+", "-", t)
    return t[:100]

ytt = YouTubeTranscriptApi()

for folder, config in PODCASTS.items():
    out_dir = pathlib.Path(f"C:/dev/podcast-transcripts/{folder}")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Clear old files
    for f in out_dir.glob("*.md"):
        f.unlink()
    
    print(f"\n{'='*60}")
    print(f"  {folder}")
    print(f"{'='*60}")
    
    episodes = find_episodes(config["search"], config["match"])
    if not episodes:
        print("  No episodes found!")
        continue
    
    print(f"  Found {len(episodes)} candidates, downloading top 5...\n")
    
    saved = 0
    for vid, title in episodes:
        if saved >= 5:
            break
        try:
            t = ytt.fetch(vid, languages=['en'])
            text = '\n\n'.join(s.text for s in t)
            words = len(text.split())
            
            if words < 500:
                print(f"  [SKIP] {title} ({words} words)")
                continue
            
            slug = slugify(title)
            # Add video ID to prevent overwrites from duplicate titles
            fn = f"{slug}-{vid}.md"
            content = f"""---
title: "{title}"
source: https://www.youtube.com/watch?v={vid}
podcast: {folder}
transcript_source: YouTube auto-generated
words: {words}
---

# {title}

{text}
"""
            (out_dir / fn).write_text(content, encoding="utf-8")
            print(f"  [OK] {title} ({words:,} words)")
            saved += 1
        except Exception as e:
            err = str(e).split('\n')[0][:80]
            print(f"  [FAIL] {title}: {err}")
    
    print(f"  -> {saved} saved to {out_dir}")

print("\n\nDone!")
