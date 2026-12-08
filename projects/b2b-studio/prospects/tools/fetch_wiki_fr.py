import requests
import json

companies = [
    ("The Peninsula Paris", "hospitality"),
    ("Shangri-La Hotel Paris", "hospitality"),
    ("Four Seasons Hotel George V", "hospitality"),
    ("Le Bristol Paris", "hospitality"),
    ("Hotel Plaza Athenee", "hospitality"),
    ("Cartier", "jewellery"),
    ("Van Cleef & Arpels", "jewellery"),
    ("Boucheron", "jewellery"),
    ("Chaumet", "jewellery"),
    ("Mauboussin", "jewellery"),
    ("Chanel", "fashion"),
    ("Dior", "fashion"),
    ("Hermès", "fashion"),
    ("Louis Vuitton", "fashion"),
    ("Saint Laurent", "fashion"),
    ("Givenchy", "fashion"),
    ("Balmain", "fashion"),
    ("L'Oréal", "beauty"),
    ("Guerlain", "beauty"),
    ("Yves Rocher", "beauty"),
    ("Nuxe", "beauty"),
    ("Caudalie", "beauty"),
    ("Moët & Chandon", "wine"),
    ("Veuve Clicquot", "wine"),
    ("Dom Pérignon", "wine"),
    ("Krug", "wine"),
    ("Château Margaux", "wine"),
    ("Château Lafite Rothschild", "wine"),
    ("Renault", "automotive"),
    ("Peugeot", "automotive"),
    ("Citroën", "automotive"),
    ("Bugatti", "automotive"),
    ("Alpine (automobile)", "automotive"),
    ("Unibail-Rodamco-Westfield", "real_estate"),
    ("Altarea Cogedim", "real_estate"),
    ("Nexity", "real_estate"),
    ("Kaufman & Broad", "real_estate"),
]

results = {}
for title, sector in companies:
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "prop": "extracts|info",
        "titles": title,
        "exintro": True,
        "explaintext": True,
        "format": "json",
        "inprop": "url"
    }
    try:
        r = requests.get(url, params=params, headers={"User-Agent": "BigDogmaProspectResearch/1.0 (https://bigdogma.tech)"}, timeout=10)
        data = r.json()
        pages = data.get('query', {}).get('pages', {})
        for page_id, page in pages.items():
            if page_id != '-1':
                results.setdefault(sector, []).append({
                    'title': page.get('title'),
                    'extract': page.get('extract', '')[:300],
                    'url': page.get('fullurl', '')
                })
    except Exception as e:
        print(f"Error getting {title}: {e}")

for sector, items in results.items():
    print(f"\n=== {sector.upper()} ({len(items)}) ===")
    for item in items:
        print(f"  - {item['title']}: {item['extract'][:120]}...")
        print(f"    URL: {item['url']}")

with open('/a0/usr/projects/vast/.scratch/france_wiki_data.json', 'w') as f:
    json.dump(results, f, indent=2)