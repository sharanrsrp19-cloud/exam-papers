import json, datetime, requests
from urllib.parse import urljoin
from bs4 import BeautifulSoup

sources = json.load(open("sources.json"))
papers = json.load(open("papers.json", encoding="utf-8"))
seen = {p["url"] for p in papers}

for s in sources:
    try:
        r = requests.get(s["url"], timeout=30,
                         headers={"User-Agent": "PaperIndexBot/1.0"})
        r.raise_for_status()
    except requests.RequestException as e:
        print("Failed:", s["board"], e)
        continue
    for a in BeautifulSoup(r.text, "html.parser").find_all("a", href=True):
        url = urljoin(s["url"], a["href"])
        if url.lower().endswith(".pdf") and url not in seen:
            seen.add(url)
            papers.append({
                "board": s["board"],
                "title": a.get_text(" ", strip=True) or url.split("/")[-1],
                "url": url,
                "added": str(datetime.date.today())
            })

json.dump(papers, open("papers.json", "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)