import os, re, json, pathlib
from firecrawl import Firecrawl

OUTPUT_DIR = pathlib.Path("C:/dev/podcast-transcripts/vergecast")
OUTPUT_DIR.mkdir(exist_ok=True)

URLS = [
    "https://www.theverge.com/podcast/897900/ai-trust-gap-killer-app-vergecast",
    "https://www.theverge.com/podcast/895910/claude-code-future-developers-vergecast",
    "https://www.theverge.com/podcast/883604/claude-code-ai-future-creator-privacy-vergecast",
    "https://www.theverge.com/podcast/874768/epstein-files-tech-anthropic-ads-vergecast",
    "https://www.theverge.com/podcast/863340/siri-is-a-gemini",
    "https://www.theverge.com/podcast/845198/prediction-markets-mcp-vergecast",
    "https://www.theverge.com/podcast/839718/sublime-ai-taste-curation-vergecast",
]

def slugify(t):
    t = t.lower().strip()
    t = re.sub(r"[^\w\s-]", "", t)
    t = re.sub(r"[-\s]+", "-", t)
    return t[:120]

app = Firecrawl(api_key=os.environ["FIRECRAWL_API_KEY"])
print(f"Batch scraping {len(URLS)} Vergecast episodes...")
result = app.batch_scrape(URLS, formats=["markdown"], only_main_content=True)

for i, doc in enumerate(result.data):
    md = getattr(doc, "markdown", "") or ""
    meta = getattr(doc, "metadata", None)
    if meta and hasattr(meta, "__dict__"):
        meta = {k: v for k, v in vars(meta).items() if not k.startswith("_")}
    elif not isinstance(meta, dict):
        meta = {}
    title = meta.get("title", meta.get("og_title", f"Episode {i+1}"))
    source = meta.get("source_url", meta.get("sourceURL", URLS[i]))
    date = meta.get("published_time", meta.get("article:published_time", ""))
    if date: date = str(date)[:10]
    author = meta.get("author", "")
    desc = meta.get("og_description", meta.get("description", ""))
    if not md or len(md) < 200:
        print(f"  [SKIP] {i+1}. {title} ({len(md)} chars)")
        continue
    slug = slugify(str(title)) if title else f"vergecast-{i+1}"
    fn = f"{date}-{slug}.md" if date else f"{slug}.md"
    content = f"---\ntitle: \"{title}\"\ndate: {date}\nauthor: {author}\nsource: {source}\npodcast: The Vergecast\n---\n\n# {title}\n\n*{desc}*\n\n{md}\n"
    (OUTPUT_DIR / fn).write_text(content, encoding="utf-8")
    print(f"  [OK]   {i+1}. {fn} ({len(md.split()):,} words)")

print("Done.")
