import json
from pathlib import Path
from datetime import date, timezone, datetime
import requests
from bs4 import BeautifulSoup

url = 'https://scholar.google.com/citations'
r = requests.get(url, params={'user':'2t7wQ24AAAAJ','hl':'en'}, timeout=30)
r.raise_for_status()
soup = BeautifulSoup(r.text, 'html.parser')
metrics = {}
for row in soup.select('#gsc_rsb_st tbody tr'):
    cells = row.find_all('td')
    if len(cells) >= 3:
        metrics[cells[0].get_text(strip=True).lower()] = int(cells[1].get_text(strip=True).replace(',', ''))
keys = {'citations':'citations','h-index':'h_index','i10-index':'i10_index'}
if not all(k in metrics for k in keys):
    raise RuntimeError('Google Scholar metrics unavailable; retaining existing data.')
data = {v:metrics[k] for k,v in keys.items()}
p = Path('_data/scholar.json')
if p.exists():
    old = json.loads(p.read_text())
    if all(old.get(k)==v for k,v in data.items()):
        print('Metrics unchanged'); raise SystemExit(0)
data['updated'] = datetime.now(timezone.utc).date().isoformat()
p.parent.mkdir(exist_ok=True)
p.write_text(json.dumps(data, indent=2)+'\n')
