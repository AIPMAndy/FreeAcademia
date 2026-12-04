"""Build a searchable research handbook from the canonical repository sources."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import fitz
from weasyprint import HTML, CSS

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://aipmandy.github.io/FreeAcademia/"
RAW = "https://github.com/AIPMAndy/FreeAcademia/blob/main/"
SOURCES = (
    "docs/RESEARCH_PLAYBOOK.md", "docs/FUNDING_PLAYBOOK.md",
    "docs/APPLICATION.md", "docs/PROMPTS.md", "examples/README.md",
    "docs/OPPORTUNITIES.md",
)


def chapter(path):
    # Existing Markdown is authoritative. Relative links must work offline in PDF.
    text = (ROOT / path).read_text(encoding="utf-8")
    def link(match):
        label, target = match.groups()
        if target.startswith("#") or urlsplit(target).scheme:
            return match.group(0)
        return f"[{label}]({urljoin(RAW + path, target)})"
    return re.sub(r"\[([^\]\n]+)\]\(([^\s)]+)\)", link, text)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build/pdf")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    # Refuse stale generated Markdown by comparing with the canonical renderer.
    from build import render_markdown, latest_review
    data_path = ROOT / "data/opportunities.json"
    data = json.loads(data_path.read_text(encoding="utf-8"))
    assert (ROOT / SOURCES[-1]).read_text(encoding="utf-8") == render_markdown(data)
    latest = latest_review(data)
    intro = f"""# 阅读说明

这是一份可离线检索的科研入门与机会目录。资料来自 FreeAcademia 仓库原始手册及结构化机会台账，共 {len(data)} 条记录。最近新增或核对记录日期：{latest}；不代表所有条目在该日重新核实。

资助、额度、订阅、付款资格与期限均以各官方项目为准；目录分类不是获批、现金收入或可收款承诺。教学实验是公开数据复现练习，不是客户案例或论文发表证明。

作者：AI 酋长 Andy / 星觉科技 · 微信 AIPMAndy

[在线筛选目录]({SITE}) · [个人官网](https://metaver.vip/) · [公司官网](https://www.a6no1.cn/) · [咨询与服务](https://metaver.vip/services)

[源代码与更新记录](https://github.com/AIPMAndy/FreeAcademia)
"""
    # GFM's bare-URL parser consumes adjacent full-width date parentheses.
    # Make the canonical directory's source URLs explicit Markdown autolinks.
    # Do not change dates, destination URLs or the generated source document.
    directory = chapter(SOURCES[-1])
    expected_links = {r[k] for r in data for k in ("url", "cn_source")}
    source_pattern = r"^(- (?:大陆资格依据|官方来源)：)(https?://[^\s（<>]+)(?=（|$)"
    found = re.findall(source_pattern, directory, flags=re.MULTILINE)
    assert len(found) == 2 * len(data), "Unexpected directory source link count"
    assert {url for _, url in found} == expected_links, "Directory source URLs differ from canonical data"
    directory = re.sub(source_pattern, lambda m: f"{m[1]}<{m[2]}>", directory, flags=re.MULTILINE)
    markdown = "\n\n".join([intro] + [chapter(p) for p in SOURCES[:-1]] + [directory])
    html = subprocess.run(
        ["pandoc", "--from=gfm+autolink_bare_uris", "--to=html5", "--standalone",
         "--toc", "--toc-depth=1", "--metadata=title:FreeAcademia · 科研实战手册",
         "--metadata=lang:zh-CN", "--metadata=author:AI 酋长 Andy / 星觉科技"],
        input=markdown, text=True, capture_output=True, check=True,
    ).stdout
    # No network resources are required by the source. Fail closed on unexpected fetch.
    def no_fetch(url):
        raise ValueError(f"Unexpected external asset: {url}")
    pdf = out / "FreeAcademia.pdf"
    HTML(string=html, url_fetcher=no_fetch).write_pdf(
        pdf, stylesheets=[CSS(filename=ROOT / "tools/pdf.css")]
    )
    render_dir = out / "renders"
    render_dir.mkdir(exist_ok=True)
    pages = []
    with fitz.open(pdf) as doc:
        assert len(doc) >= 6, "Incomplete PDF"
        links = set()
        for i, page in enumerate(doc, 1):
            text = page.get_text()
            assert len(text.strip()) >= 35, f"Blank page {i}"
            assert "\ufffd" not in text, f"Replacement character on page {i}"
            for block in page.get_text("blocks"):
                x0, y0, x1, y1 = block[:4]
                assert x0 >= -1 and y0 >= -1 and x1 <= page.rect.width + 1 and y1 <= page.rect.height + 1, (i, block[:4])
            links.update(link["uri"] for link in page.get_links() if "uri" in link)
            page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(render_dir / f"page-{i:03d}.png")
            pages.append(text)
        assert doc.get_toc(), "Missing PDF bookmarks"
    full = "\n".join(pages)
    for value in ("AIPMAndy", "研究问题", "资格检查", "大陆资格依据", "科研 Agent"):
        assert value in full, f"Missing text: {value}"
    for record in data:
        assert record["id"] in full, f"Missing opportunity {record['id']}"
    for url in (SITE, "https://metaver.vip/", "https://www.a6no1.cn/", "https://metaver.vip/services"):
        assert url in links, f"Missing clickable URL: {url}"
    official = {r[k] for r in data for k in ("url", "cn_source")}
    missing = official - links
    assert not missing, f"Missing official source links: {sorted(missing)}"
    manifest = {
        "pdf_sha256": digest(pdf), "pages": len(pages), "records": len(data),
        "latest_record_date": latest, "external_links": len(links),
        "sources": {p: digest(ROOT / p) for p in (*SOURCES, "data/opportunities.json", "tools/build_pdf.py", "tools/pdf.css")},
        "qa": "machine text, bounds, bookmarks, clickable URLs and page rendering; human visual review pending",
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
