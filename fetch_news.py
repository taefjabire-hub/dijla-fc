import json, os, re, html
from datetime import datetime, timezone
import feedparser

FEEDS = [
    ("BBC Sport", "https://feeds.bbci.co.uk/sport/football/rss.xml"),
    ("The Guardian", "https://www.theguardian.com/football/rss"),
    ("Sky Sports", "https://www.skysports.com/rss/12040"),
]
TR = re.compile(r"\b(transfers?|signing|signs?|loan|bid|fee|contract|medical|deal|joins?|target)\b", re.I)

def clean(t, n):
    t = re.sub(r"<[^>]+>", " ", t or "")
    t = html.unescape(re.sub(r"\s+", " ", t)).strip()
    return t[:n]

items, seen = [], set()
for src, url in FEEDS:
    try:
        d = feedparser.parse(url, agent="Mozilla/5.0")
        for e in d.entries[:30]:
            link = e.get("link")
            if not link or link in seen:
                continue
            seen.add(link)
            p = e.get("published_parsed") or e.get("updated_parsed")
            dt = datetime(*p[:6], tzinfo=timezone.utc) if p else datetime.now(timezone.utc)
            title = clean(e.get("title"), 200)
            summ = clean(e.get("summary"), 180)
            items.append({
                "title": title,
                "summary": summ,
                "link": link,
                "source": src,
                "date": dt.isoformat(),
                "transfer": bool(TR.search(title + " " + summ)),
            })
    except Exception as ex:
        print("skip", src, ex)

items.sort(key=lambda x: x["date"], reverse=True)
os.makedirs("data", exist_ok=True)
with open("data/news.json", "w", encoding="utf-8") as f:
    json.dump({"updated": datetime.now(timezone.utc).isoformat(), "items": items[:80]}, f, ensure_ascii=False)
print(len(items), "items")
