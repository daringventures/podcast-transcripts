import time, re, pathlib, requests
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig

PROXY = GenericProxyConfig(
    http_url='socks5://127.0.0.1:9050',
    https_url='socks5://127.0.0.1:9050',
)
ytt = YouTubeTranscriptApi(proxy_config=PROXY)

HEADERS = {"User-Agent": "Mozilla/5.0"}

PODCASTS = {
    "on-with-kara-swisher": {
        "search": "on with kara swisher full episode podcast 2026",
        "match": ["on with kara swisher"],
    },
    "kafka-on-media": {
        "search": "peter kafka media podcast interview 2025 2026",
        "match": ["kafka"],
    },
    "mixed-signals": {
        "search": "mixed signals semafor ben smith max tani podcast 2025 2026",
        "match": ["mixed signals", "semafor"],
    },
}

def find_episodes(search_query, match_terms, limit=10):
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

for folder, config in PODCASTS.items():
    out_dir = pathlib.Path(f"C:/dev/podcast-transcripts/{folder}")
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("*.md"):
        f.unlink()

    print(f"\n{'='*60}")
    print(f"  {folder}")
    print(f"{'='*60}")

    episodes = find_episodes(config["search"], config["match"])
    if not episodes:
        print("  No episodes found!")
        continue

    print(f"  Found {len(episodes)} candidates\n")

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
            fn = f"{slug}-{vid}.md"
            content = f'---\ntitle: "{title}"\nsource: https://www.youtube.com/watch?v={vid}\npodcast: {folder}\ntranscript_source: YouTube auto-generated via Tor\nwords: {words}\n---\n\n# {title}\n\n{text}\n'
            (out_dir / fn).write_text(content, encoding="utf-8")
            print(f"  [OK] {title} ({words:,} words)")
            saved += 1
        except Exception as e:
            print(f"  [FAIL] {title}: {type(e).__name__}")
        time.sleep(2)

    print(f"  -> {saved} saved to {out_dir}")

print("\nDone!")
