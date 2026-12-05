# FreeAcademia · Free 学术

**让普通人也能借助 AI 开展真实、可验证的研究。**

An open directory of research opportunities, resources, and reproducible AI-assisted research workflows.

[在线目录](https://aipmandy.github.io/FreeAcademia/) · [品牌官网 · AI 酋长 / 星觉](https://metaver.vip/) · [机会目录](docs/OPPORTUNITIES.md) · [科研手册](docs/RESEARCH_PLAYBOOK.md) · [English overview](README.en.md)

## 开始使用

```bash
git clone https://github.com/AIPMAndy/FreeAcademia.git
cd FreeAcademia
python tools/build.py
python tools/validate.py
```

构建与数据校验仅需 Python 3 标准库；直接打开 `index.html` 即可离线浏览。教学实验的独立依赖及运行指令见 [实验说明](examples/README.md)。网站不要求登录、不需要 API Key、不会发送用户查询。支持组合筛选身份、目录类别、中国大陆资格和资源性质，搜索名称、金额、资格与地区，并导出当前结果。中国大陆资格以常驻大陆、无高校或科研机构身份的个人为准。条目列出限制原因、官方来源与核对日期。

- **40 条**机会与工具（V0.2；28 条独立研究者可探索），包含 AI 使用权益、云额度、科研资助、文献、数据及开放科研平台。
- [7 天科研入门](docs/RESEARCH_PLAYBOOK.md)：从研究问题到公开可复现材料。
- [科研 Agent 指令库](docs/PROMPTS.md)：检索、证据提取、实验、审稿和申请。
- [科研资助实战指南](docs/FUNDING_PLAYBOOK.md)：五道资格闸门、30 天研究路线、预算、申请限制。
- [申请资助模板](docs/APPLICATION.md)：以真实研究计划和计算预算为核心。
- [可复现教学实验](examples/README.md)：使用真实公开 Iris 数据，检验分类基线。
- [数据 CSV](data/opportunities.csv) / [JSON](data/opportunities.json)：可二次开发。

## PDF 手册（候选生成链路）

PDF 从现有科研手册、申请模板、Agent 指令库、教学实验说明及结构化目录生成；不另写一份事实来源。需安装 Pandoc、Noto CJK 字体和 Python 依赖 `weasyprint==68.0 pymupdf==1.26.7`，运行：

```bash
python tools/build.py
python tools/validate.py
python tools/build_pdf.py
```

输出位于 `build/pdf/`，包含 PDF、源文件哈希清单及逐页渲染。CI 仅保存候选产物供检查；未完成视觉审核及 Pages 发布前不提供正式 PDF 下载承诺。

人工逐页视觉审核时记录实际 PDF SHA-256。发布前在拟发布版本的检出目录运行 `python tools/check_pdf_release.py --candidate build/pdf --reviewed-sha <人工审核记录的SHA-256>`。该命令检查实际 PDF 字节、QA manifest 与当前全部知识源及记录数量/日期是否一致；旧数据或重新生成的不同字节均拒绝。它不代替人工审核、不自动发布；正式发布后仍须校验公网下载字节。

## 为什么做 FreeAcademia

AI 降低文献梳理、编码、数据分析和部分计算实验的执行成本；研究者仍须负责问题质量、伦理、数据使用权、证据验证和结论的准确性。Google Antigravity 的科学计划、Anthropic 科研权益与 OpenAI 科研资助说明这一趋势值得持续关注。项目的目标不是刷资格、批量生成论文，而是让真实科研更容易开展。

## 最近新增记录：2026-12-03

“独立可用”表示无需默认具备学术机构身份就有合理入口可以探索，不意味着自动批准、完全免费或不限地区。部分记录为历史公告或待核项目，状态已明确标注。金额、截止时间、地区、收款限制以官方页面为准。

## 部署与维护

1. 本项目公开仓库：[AIPMAndy/FreeAcademia](https://github.com/AIPMAndy/FreeAcademia)。
2. Settings → Pages → Build and deployment → Deploy from a branch → `main` / `/ (root)` → Save。
3. 等 GitHub 完成实际部署后，以 Pages 设置页面显示的真实网址为准。
4. 更新 `data/opportunities.json` 的条目及对应核对日期（不要批量刷新未复核记录），然后运行 `python tools/build.py`，同步生成 CSV、Markdown 及网页。`python tools/validate.py` 验证文件与数据一致性。

所有第三方权益是信息索引，不代表与相关机构存在合作、授权或担保。禁止假身份、买卖账号、伪造论文或捏造结果。[MIT 许可证](LICENSE) 仅覆盖本项目原创代码和文档，不覆盖链接中的第三方内容或数据。

## 参与贡献

参见 [CONTRIBUTING.md](CONTRIBUTING.md)。优先收录有官方出处、明确资格、实际价值、可核查入口的项目，保留过期与待核状态。欢迎贡献开放的复现实验及对已有条目的纠错。

## 作者与联系

AI 酋长 Andy / 星觉科技 · 微信 `AIPMAndy` · [个人官网](https://metaver.vip/) · [公司官网](https://www.a6no1.cn/) · [咨询与服务](https://metaver.vip/services)。服务不包含保证科研资助、身份认证或论文发表。
