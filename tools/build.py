"""Build the web directory and exports from the canonical JSON dataset."""
from pathlib import Path
import csv, json
ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'data/opportunities.json').read_text(encoding='utf-8'))
cols = ['id','title','category','audience','value','eligibility','status','region','url','action','checked']
assert data and len(data) == len({x['id'] for x in data})
assert all(set(x) == set(cols) and all(isinstance(v,str) and v for v in x.values()) for x in data)
latest = max(x['checked'] for x in data)
with (ROOT / 'data/opportunities.csv').open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(data)
text = ['# 全球学术机会目录','',f'最近新增或复核记录：{latest}（每条的核对日期见下方）。官方页面可访问不代表仍有名额。金额、地区、期限及资格必须申请前再次核对。','']
for x in data:
    text += [f"## {x['id']} · {x['title']}",f"- 类别：{x['category']}｜身份：{x['audience']}",f"- 资源：{x['value']}",f"- 资格：{x['eligibility']}",f"- 状态：{x['status']}",f"- 地区：{x['region']}",f"- 下一步：{x['action']}",f"- 官方来源：{x['url']}",f"- 核对日期：{x['checked']}",'']
(ROOT / 'docs/OPPORTUNITIES.md').write_text('\n'.join(text), encoding='utf-8')
template = (ROOT / 'tools/site.template.html').read_text(encoding='utf-8')
assert template.count('@@DATA@@') == 1 and template.count('@@DATE@@') == 1
page = template.replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')).replace('@@DATE@@',latest)
(ROOT / 'index.html').write_text(page, encoding='utf-8')
print(f'Built {len(data)} records; most recent record date {latest}')
