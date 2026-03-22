import time, re, pathlib, requests
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig

PROXY = GenericProxyConfig(
    http_url='http://100.98.185.58:9999',
    https_url='http://100.98.185.58:9999',
)
ytt = YouTubeTranscriptApi(proxy_config=PROXY)
HEADERS = {"User-Agent": "Mozilla/5.0"}

def find_episodes(query, match_terms, limit=10):
    url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
    resp = requests.get(url, headers=HEADERS)
    pairs = re.findall(r'"videoId":"([^"]+)".*?"text":"([^"]{10,120}?)"', resp.text)
    results, seen = [], set()
    for vid, title in pairs:
        if vid in seen: continue
        if any(kw in title.lower() for kw in match_terms):
            results.append((vid, title)); seen.add(vid)
        if len(results) >= limit: break
    return results

def slugify(t):
    t = t.lower().strip()
    t = re.sub(r"[^\w\s-]", "", t)
    t = re.sub(r"[-\s]+", "-", t)
    return t[:100]

def download_episodes(folder, episodes, limit=5):
    out_dir = pathlib.Path(f"C:/dev/podcast-transcripts/{folder}")
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = {f.name for f in out_dir.glob("*.md")}
    
    saved = 0
    for vid, title in episodes:
        if saved >= limit: break
        # Skip if we already have this video ID
        if any(vid in f for f in existing):
            print(f"  [HAVE] {title}")
            saved += 1
            continue
        try:
            t = ytt.fetch(vid, languages=['en'])
            text = '\n\n'.join(s.text for s in t)
            words = len(text.split())
            if words < 500:
                print(f"  [SKIP] {title} ({words} words)")
                continue
            slug = slugify(title)
            fn = f"{slug}-{vid}.md"
            content = f'---\ntitle: "{title}"\nsource: https://www.youtube.com/watch?v={vid}\npodcast: {folder}\ntranscript_source: YouTube auto-generated\nwords: {words}\n---\n\n# {title}\n\n{text}\n'
            (out_dir / fn).write_text(content, encoding="utf-8")
            print(f"  [OK] {title} ({words:,} words)")
            saved += 1
        except Exception as e:
            print(f"  [FAIL] {title}: {type(e).__name__}")
        time.sleep(1)
    return saved

PODCASTS = {
    "ezra-klein": {
        "search": "the ezra klein show full episode 2026",
        "match": ["ezra klein"],
        "limit": 5,
    },
    "on-with-kara-swisher": {
        "search": "on with kara swisher full episode podcast 2026",
        "match": ["on with kara swisher"],
        "limit": 5,
    },
    "kafka-on-media": {
        "search": "peter kafka media podcast interview 2025 2026",
        "match": ["kafka"],
        "limit": 5,
    },
    "mixed-signals": {
        "search": "mixed signals semafor ben smith max tani podcast 2025 2026",
        "match": ["mixed signals", "semafor"],
        "limit": 5,
    },
}

for folder, config in PODCASTS.items():
    print(f"\n{'='*60}")
    print(f"  {folder}")
    print(f"{'='*60}")
    episodes = find_episodes(config["search"], config["match"])
    if not episodes:
        print("  No episodes found!")
        continue
    print(f"  Found {len(episodes)} candidates\n")
    saved = download_episodes(folder, episodes, config["limit"])
    print(f"  -> {saved} total in {folder}")

# Also grab more for podcasts we already have partially
MORE = {
    "pivot": {
        "search": "pivot kara swisher scott galloway podcast 2026",
        "match": ["pivot"],
        "limit": 5,
    },
    "prof-g": {
        "search": "prof g pod scott galloway podcast 2026",
        "match": ["prof g"],
        "limit": 5,
    },
}

for folder, config in MORE.items():
    out_dir = pathlib.Path(f"C:/dev/podcast-transcripts/{folder}")
    existing_count = len(list(out_dir.glob("*.md")))
    if existing_count >= 5:
        print(f"\n  {folder}: already have {existing_count}, skipping")
        continue
    print(f"\n{'='*60}")
    print(f"  {folder} (filling up)")
    print(f"{'='*60}")
    episodes = find_episodes(config["search"], config["match"])
    if episodes:
        download_episodes(folder, episodes, config["limit"])

print("\n\nAll done!")
