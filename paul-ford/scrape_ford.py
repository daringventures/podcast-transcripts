import re, json, pathlib, time
from firecrawl import Firecrawl
import os

app = Firecrawl(api_key=os.environ["FIRECRAWL_API_KEY"])
OUT = pathlib.Path("C:/dev/podcast-transcripts/paul-ford")

WIRED = [
    ("https://www.wired.com/story/ai-normal-after-ai-plateaus/", "The Argument for Letting AI Burn It All Down", "2025-10-27"),
    ("https://www.wired.com/story/generative-ai-totally-shameless/", "Generative AI Is Totally Shameless. I Want to Be It", "2024-05-14"),
    ("https://www.wired.com/story/forget-growth-optimize-resilience/", "Forget Growth. Optimize for Resilience", "2024-01-03"),
    ("https://www.wired.com/story/own-future-artificial-intelligence-read-shakespeare/", "To Own the Future, Read Shakespeare", "2024-01-02"),
    ("https://www.wired.com/story/my-fathers-death-in-7-gigabytes-internet-archive/", "My Father's Death in 7 Gigabytes", "2023-06-15"),
    ("https://www.wired.com/story/god-did-us-a-favor-by-destroying-twitter/", "God Did the World a Favor by Destroying Twitter", "2023-02-12"),
    ("https://www.wired.com/story/new-drug-switched-off-appetite-mounjaro/", "A New Drug Switched Off My Appetite. What's Left?", "2023-02-03"),
    ("https://www.wired.com/story/artists-do-not-fear-ai-image-generators/", "Dear Artists: Do Not Fear AI Image Generators", "2022-11-03"),
    ("https://www.wired.com/story/forget-disruption-tech-fetishize-stability/", "Forget Disruption. Tech Needs to Fetishize Stability", "2022-08-03"),
    ("https://www.wired.com/story/why-we-love-tech-defense-difficult-industry/", "Why I (Still) Love Tech: In Defense of a Difficult Industry", "2019-05-01"),
]

FTRAIN = [
    ("https://www.ftrain.com/wwic.html", "The Web Is a Customer Service Medium", "2011-01-06"),
    ("https://www.ftrain.com/30-years", "30 Years", "2026-01-31"),
    ("https://www.ftrain.com/leading-thoughts", "Leading Thoughts", "2025-01-01"),
    ("https://www.ftrain.com/aboard-kill-boredom-with-robots", "Kill Boredom with Robots", "2024-01-01"),
    ("https://www.ftrain.com/medium-the-great-works-of-software-705b87339971", "The Great Works of Software", "2014-05-01"),
    ("https://www.ftrain.com/medium-revisiting-an-old-piece-cd19b62ae0f", "Revisiting an Old Piece", "2016-01-01"),
]

def slugify(t):
    t = t.lower().strip()
    t = re.sub(r"[^\w\s-]", "", t)
    t = re.sub(r"[-\s]+", "-", t)
    return t[:100]

def scrape_and_save(url, title, date, publication):
    slug = slugify(title)
    fn = f"{date}-{slug}.md"
    if (OUT / fn).exists():
        print(f"  [HAVE] {fn}")
        return
    try:
        result = app.scrape(url, formats=["markdown"], only_main_content=True)
        md = result.markdown or ""
        if len(md) < 200:
            print(f"  [SKIP] {title} ({len(md)} chars)")
            return
        words = len(md.split())
        content = f'---\ntitle: "{title}"\ndate: {date}\nauthor: Paul Ford\npublication: {publication}\nsource: {url}\ntype: essay\nwords: {words}\n---\n\n# {title}\n\n{md}\n'
        (OUT / fn).write_text(content, encoding="utf-8")
        print(f"  [OK] {title} ({words:,} words)")
    except Exception as e:
        print(f"  [FAIL] {title}: {type(e).__name__}: {str(e)[:80]}")
    time.sleep(1)

print("=== Wired ===")
for url, title, date in WIRED:
    scrape_and_save(url, title, date, "Wired")

print("\n=== Ftrain ===")
for url, title, date in FTRAIN:
    scrape_and_save(url, title, date, "Ftrain")

print("\nDone!")
