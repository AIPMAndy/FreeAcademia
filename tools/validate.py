import csv
import json
import re
from datetime import date
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

from build import BENEFIT_TYPES, CN_STATUSES, COLS, ROOT, render_markdown

data = json.loads((ROOT / 'data/opportunities.json').read_text(encoding='utf-8'))
assert data and len(data) == len({x['id'] for x in data})
for row in data:
    assert set(row) == set(COLS) and all(isinstance(x, str) and x.strip() for x in row.values())
    assert re.fullmatch(r'FA-\d{3,}', row['id'])
    assert all(date.fromisoformat(row[key]).isoformat() == row[key] for key in ('checked', 'cn_checked'))
    for key in ('url', 'cn_source'):
        url = urlparse(row[key])
        assert url.scheme == 'https' and url.netloc, row['id']
    assert row['audience'] in {'独立可用', '科研身份', '在读学生', '资格待核'}
    assert row['cn_eligibility'] in CN_STATUSES and row['benefit_type'] in BENEFIT_TYPES

with (ROOT / 'data/opportunities.csv').open(encoding='utf-8-sig', newline='') as f:
    reader = csv.DictReader(f)
    assert reader.fieldnames == COLS and list(reader) == data
html = (ROOT / 'index.html').read_text(encoding='utf-8')
match = re.search(r'^const data=(\[.*\]);$', html, re.M)
assert match and json.loads(match[1]) == data
assert (ROOT / 'docs/OPPORTUNITIES.md').read_text(encoding='utf-8') == render_markdown(data)
for link in re.findall(r'href="([^"#]+)"', html):
    if '://' not in link and not link.startswith('${'):
        assert (ROOT / link).is_file(), link
assert (ROOT / 'examples/iris_results.json').is_file()
print('PASS: JSON/CSV/HTML/Markdown 一致；唯一 ID；必填字段、资格枚举、来源和日期；本地链接')
print(f"Records: {len(data)} | Independent route: {sum(x['audience'] == '独立可用' for x in data)}")

# Discovery metadata and brand checks; the repository homepage is the canonical Pages URL.
canonical = 'https://aipmandy.github.io/FreeAcademia/'
assert html.count('<link rel="canonical" href="'+canonical+'">') == 1
ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)[1])
assert ld['@type']=='WebSite' and ld['url']==canonical and ld['creator']['name']=='AI 酋长 Andy'
assert 'Sitemap: '+canonical+'sitemap.xml' in (ROOT/'robots.txt').read_text()
assert [e.text for e in ET.parse(ROOT/'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]==[canonical]
assert all(x in html for x in ('AIPMAndy','https://metaver.vip/','https://www.a6no1.cn/','https://metaver.vip/services'))
print('PASS: canonical, JSON-LD, robots, sitemap, brand')
