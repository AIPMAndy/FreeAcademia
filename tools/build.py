"""Build the web directory and exports from the canonical JSON dataset."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLS = [
    'id', 'title', 'category', 'audience', 'value', 'eligibility', 'status',
    'region', 'url', 'action', 'checked', 'cn_eligibility', 'benefit_type',
    'cn_reason', 'cn_source', 'cn_checked',
]
CN_STATUSES = ['符合条件', '存在明确限制', '需要进一步确认']
BENEFIT_TYPES = ['现金资助', '免费算力', '订阅权益', 'API 额度', '其他资源']
CN_SCOPE = '资格以常驻中国大陆、无高校或科研机构身份的个人为准。符合条件表示有公开适用路径，实际访问、申请和审批以条目规则为准。'
CN_RESTRICTIONS = '明确限制可能来自地区、机构身份、收款或申请窗口。待确认项需先核对官方条款。'


def latest_review(data):
    return max(x[key] for x in data for key in ('checked', 'cn_checked'))


def render_markdown(data):
    text = [
        '# 全球学术机会目录', '',
        f'最近新增或复核记录：{latest_review(data)}。',
        CN_SCOPE, CN_RESTRICTIONS, '',
    ]
    for x in data:
        text += [
            f"## {x['id']} · {x['title']}",
            f"- 类别：{x['category']}｜身份：{x['audience']}｜资源性质：{x['benefit_type']}",
            f"- 资源：{x['value']}",
            f"- 资格：{x['eligibility']}",
            f"- 状态：{x['status']}",
            f"- 地区：{x['region']}",
            f"- 中国大陆独立研究者：{x['cn_eligibility']}。{x['cn_reason']}",
            f"- 大陆资格依据：{x['cn_source']}（核对日期：{x['cn_checked']}）",
            f"- 下一步：{x['action']}",
            f"- 官方来源：{x['url']}",
            f"- 核对日期：{x['checked']}",
            '',
        ]
    return '\n'.join(text)


def script_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def build():
    data = json.loads((ROOT / 'data/opportunities.json').read_text(encoding='utf-8'))
    assert data and len(data) == len({x['id'] for x in data})
    assert all(set(x) == set(COLS) and all(isinstance(v, str) and v for v in x.values()) for x in data)
    template = (ROOT / 'tools/site.template.html').read_text(encoding='utf-8')
    values = {
        '@@DATA@@': script_json(data),
        '@@COLS@@': script_json(COLS),
        '@@CN_STATUSES@@': script_json(CN_STATUSES),
        '@@BENEFIT_TYPES@@': script_json(BENEFIT_TYPES),
        '@@CN_SCOPE@@': CN_SCOPE,
        '@@CN_RESTRICTIONS@@': CN_RESTRICTIONS,
        '@@DATE@@': latest_review(data),
    }
    for placeholder, value in values.items():
        assert template.count(placeholder) == 1, placeholder
        template = template.replace(placeholder, value)
    with (ROOT / 'data/opportunities.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=COLS)
        writer.writeheader()
        writer.writerows(data)
    (ROOT / 'docs/OPPORTUNITIES.md').write_text(render_markdown(data), encoding='utf-8')
    (ROOT / 'index.html').write_text(template, encoding='utf-8')
    print(f'Built {len(data)} records; most recent record date {latest_review(data)}')


if __name__ == '__main__':
    build()
