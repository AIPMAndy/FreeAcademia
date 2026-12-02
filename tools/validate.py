from pathlib import Path
import json,csv,re
from datetime import date
from urllib.parse import urlparse
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'data/opportunities.json').read_text())
fields={'id','title','category','audience','value','eligibility','status','region','url','action','checked'}
assert len(d)==len({x['id'] for x in d})
assert all(set(x)==fields and all(x.values()) for x in d)
assert all(re.fullmatch(r'FA-\d{3,}',x['id']) and date.fromisoformat(x['checked']) for x in d)
assert all(urlparse(x['url']).scheme=='https' and urlparse(x['url']).netloc for x in d)
assert all(x['audience'] in {'独立可用','科研身份','在读学生','资格待核'} for x in d)
with (root/'data/opportunities.csv').open(encoding='utf-8-sig') as f:
 assert list(csv.DictReader(f))==d
html=(root/'index.html').read_text()
m=re.search(r'const data=(\[.*?\]);const q=',html,re.S)
assert m and json.loads(m[1])==d
for link in re.findall(r'href="([^"#]+)"',html):
 if '://' not in link and not link.startswith('${'): assert (root/link).is_file(),link
assert (root/'examples/iris_results.json').is_file()
print('PASS: JSON/CSV/HTML一致；唯一ID；必填字段；本地链接；实验结果文件')
print(f"Records: {len(d)} | Independent route: {sum(x['audience']=='独立可用' for x in d)}")

# Discovery metadata and brand checks; the repository homepage is the canonical Pages URL.
from xml.etree import ElementTree as ET
canonical = 'https://aipmandy.github.io/FreeAcademia/'
assert html.count('<link rel="canonical" href="'+canonical+'">') == 1
ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)[1])
assert ld['@type']=='WebSite' and ld['url']==canonical and ld['creator']['name']=='AI 酋长 Andy'
assert 'Sitemap: '+canonical+'sitemap.xml' in (root/'robots.txt').read_text()
assert [e.text for e in ET.parse(root/'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]==[canonical]
assert all(x in html for x in ('AIPMAndy','https://metaver.vip/','https://www.a6no1.cn/','https://metaver.vip/services'))
print('PASS: canonical, JSON-LD, robots, sitemap, brand')
