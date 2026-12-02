from pathlib import Path
import json, csv, html
ROOT=Path(__file__).resolve().parents[1]
DATE='2026-12-02'
# Each entry: title, category, audience, value, eligibility, status, geography, official URL, next step
rows=[
('Google Antigravity Science','AI 权益','科研身份','入选者 6 个月最高档使用权益，含 Gemini 4 Argon','面向科研人员；资格、容量及筛选约束','申请入口已公布；名额待确认','以申请表为准','https://antigravity.google/use-cases/science/','查看官方申请表；准备研究问题、验证方案及真实身份信息。'),
('Anthropic 科学家订阅计划','AI 权益','科研身份','科学家标准席位免费；高级席位优惠价 $15/月，为期一年（公告口径）','面向科学家；需核对计划最新资格','计划已公布；名额待确认','全球计划；地区和服务可用性需复核','https://www.anthropic.com/news/expanding-support-for-scientists','先核对研究领域及当前计划条款，不把优惠席位视为自动可领。'),
('Anthropic AI for Science','AI 权益','资格待核','竞争性 Claude API 研究额度','研究影响与 AI 加速价值；公告称科研机构研究者，最新规则另列个人条款，独立资格需确认','申请计划已公布；额度和资格需复核','以官方规则为准','https://www.anthropic.com/ai-for-science-program-rules','同时阅读公告 https://www.anthropic.com/news/ai-for-science-program ，确认当前申请入口和资格。'),
('OpenAI Researcher Access','AI 权益','科研身份','最高 $1,000 API credits；不是现金或 ChatGPT 会员','活跃科研机构、研究组织或研究型非营利组织隶属关系；负责的 AI 部署、风险或社会影响研究','按季度评审；以官方表单为准','API 支持地区','https://help.openai.com/en/articles/10139500-researcher-access-program-faq','通过 https://openai.com/form/researcher-access-program/ 提交真实研究计划和预算。'),
('ChatGPT for Academic Researchers','AI 权益','科研身份','下一轮入选者 3 个 Plus 席位，12 个月（官方页面口径）','研究型教师或博士后；具体资格及批次需复核','计划页面已公布；当前批次待确认','官方页面注明中国及香港除外','https://openai.com/science/researcher-access/','查阅当前批次；确认席位、截止时间和地区。'),
('Rosalind Academic Plan','AI 权益','科研身份','获批实验室最多 30 个 Business Standard 席位，最多 12 个月','美国大学的生命科学实验室；PI 或指定负责人；模型另需获批','计划已公布；需审批','美国大学','https://openai.com/science/researcher-access/','由真实实验室负责人申请；设置需付款卡，不含 API 额度。'),
('Google Cloud Research Credits','云算力','科研身份','博士研究生最高 $1,000 云额度（资格 FAQ）','合格院校或非营利研究机构的教师、博士生、博士后；普通研究生不符合 FAQ 所述资格','资格页面可查；以申请状态为准','指定国家及地区；中国大陆未列出','https://support.google.com/google-cloud-higher-ed/answer/10324705','核对身份和地区，列出计算、存储、数据传输预算。'),
('AWS Cloud Credit for Research','云算力','科研身份','学生最高 $5,000 AWS promotional credit；教职/研究人员金额按申请','认证研究机构的全职教师、研究人员及在读研究生等；机构邮箱','滚动审核；名额不保证','FAQ 目前排除大中华区','https://aws.amazon.com/government-education/research-and-technical-computing/cloud-credit-for-research/faqs/','核对研究范围、支持服务和地区；额度不等于现金，避免超额账单。'),
('GitHub Student Developer Pack','教育权益','在读学生','学生开发工具、合作伙伴权益及 Copilot Student 等','13 岁以上，真实在读学位或文凭课程；需学校邮箱或在读证明','学生验证入口','以各合作产品地区为准','https://education.github.com/pack','提交真实在读证明；每项权益的有效期和限制单独核查。'),
('Experiment 科研众筹','科研资助','独立可用','竞争性众筹或专项资助，不保证成功','接受独立研究者；项目需科学性、可行性审核；地区、收款及伦理要求','滚动提交项目；专项有期限','收款资格及地区限制以平台为准','https://experiment.com/faq','阅读 https://experiment.com/guide/create ；准备预算、方法、AI 使用披露；众筹存在费用与失败风险。'),
('Experiment Research Challenges','科研资助','独立可用','专题奖金或科研资助','可创建项目；具体专项的主题、地区与资质另行规定','按专项截止日期；不可视为始终开放','按专项条款','https://experiment.com/grants','选择匹配课题；逐项核对当前状态、金额、支付和平台费。'),
('Experiment Living Thresholds – Oceans','科研资助','独立可用','入选项目最多 $10,000；预算需计入 8% 平台费','独立研究者、院校实验室、NGO、业余研究者等；不资助营利企业；海洋与沿海生态','具体截止日期待复核；不可默认开放','可从美国合法收款并满足 PayPal 等限制','https://experiment.com/programs/living-thresholds','核对截止日期、主题和收款条件；优先现有数据研究。'),
('Anthropic Fellows Program','科研协作','独立可用','导师与研究算力；津贴及地区看当前岗位','技术能力优先；公告说明不要求博士、既往 ML 经历或论文','历史招募公告；新批次需复核','工作地点、授权以当前岗位为准','https://alignment.anthropic.com/2025/anthropic-fellows-program-2026/','准备可复现实验、代码和研究陈述；核查当前是否开放。'),
('NASA Citizen Science','科研协作','独立可用','参加真实公民科学项目，部分可在线参与','无需博士；具体项目可能要求设备、地点或年龄条件','项目目录持续更新','许多项目国际开放；具体项目有约束','https://science.nasa.gov/citizen-science/','从 Galaxy Zoo 等在线分类项目开始；遵循项目规则，不保证署名或报酬。'),
('Zooniverse','科研协作','独立可用','志愿参与真实科研和数据分类','各年龄、背景可参与；具体项目规则适用','平台开放；具体项目状态变化','全球在线','https://www.zooniverse.org/','选择感兴趣的项目，完成教程，记录个人贡献；署名和报酬非自动获得。'),
('Gemini for Science','AI 工具','独立可用','文献综合、假设生成和计算探索工具入口','部分实验工具需账户、地区或权限；免费范围待核查','官方工具目录','以产品条款为准','https://ai.google/gemini-for-science/','从公开论文或非敏感数据开始；核对每个工具可用性与成本。'),
('Antigravity Scientific Literature','AI 工具','独立可用','Paper Finder、Dataset Curator、Citation Checker 等科研工作流','需可用的 Antigravity 账户及相应功能；不保证免费使用','官方公布；使用限制以产品为准','以产品条款为准','https://deepmind.google/blog/scientific-data-curation-citation-verification-with-google-antigravity/','安装 Scientific Literature 插件；先用少量开放论文核对提取结果和引用。'),
('Google Colab','云算力','独立可用','免费托管 notebook，有限 GPU/TPU','普通用户；动态配额、闲置终止和使用条款','免费层；资源不保证','服务可用地区','https://research.google.com/colaboratory/faq.html','先用 CPU 复现实验；不要把免费额度当作持续服务器。'),
('Kaggle Notebooks','云算力','独立可用','免费 notebook 和有限 GPU/TPU','账户及平台使用规则；算力有限','免费层；配额动态变化','服务可用地区','https://www.kaggle.com/docs/notebooks','先用公开数据集，记录 notebook 版本与随机种子。'),
('Jupyter','研究工具','独立可用','开源本地交互式计算与 notebook','可在本地安装；计算设备成本自行承担','开源软件','无机构身份要求','https://jupyter.org/','安装 JupyterLab，运行代码并记录环境和输出。'),
('OpenAlex','文献检索','独立可用','开放学术知识图谱及 CC0 数据','公开目录；API 配额或费用以当前文档为准','开放数据','无机构身份要求；访问遵循条款','https://openalex.org/transparency','用关键词、年份及作者定位文献；不要把引文数当作证据质量。'),
('Crossref REST API','文献检索','独立可用','DOI、书目元数据及更正/撤稿相关信息','公开 API，遵循访问规范；元数据不等于全文授权','公开 API','无机构身份要求','https://www.production.crossref.org/documentation/retrieve-metadata/rest-api/','用 DOI 校验标题、作者和年份，再回到原文确认主张。'),
('PubMed','文献检索','独立可用','生物医学文献索引','公开检索；全文可能有权限或付费限制','公开检索','无机构身份要求','https://pubmed.ncbi.nlm.nih.gov/','使用 MeSH 和明确纳入标准；找到开放全文，不绕过付费墙。'),
('Zotero','研究工具','独立可用','免费开源文献管理及引用工具','本地使用；扩展云存储可能付费','免费软件','无机构身份要求','https://www.zotero.org/','创建项目文献库、去重、标注原文页码并导出 BibTeX。'),
('ORCID','成果发布','独立可用','免费永久研究者标识','参与研究、学术或创新即可自行注册；不等于学生或机构认证','开放注册','无机构身份要求','https://info.orcid.org/researcher-faq/','注册 ORCID iD，真实填写研究成果和隶属关系。'),
('OSF','成果发布','独立可用','开放科研协作、项目管理与注册','可创建无机构隶属的项目；具体服务条款适用','开放平台','无机构身份要求','https://help.osf.io/article/342-getting-started-on-the-osf','建项目，先记录研究设计，再公开适合分享的材料。'),
('Zenodo','成果发布','独立可用','归档研究材料、软件和数据；发布记录可获 DOI','按存储配额、内容和版权条款；DOI 不是同行评审','开放归档入口','无机构身份要求；以服务规则为准','https://help.zenodo.org/docs/deposit/','发布代码、报告、数据许可及版本；需要时先预留 DOI。'),
('arXiv','成果发布','资格待核','学科预印本传播','新作者或首次进入部分学科需 endorsement，并通过平台 moderation','开放阅读；投稿有条件','按学科及提交规则','https://info.arxiv.org/help/endorsement.html','先检查学科范围及背书要求；不把预印本当成正式同行评审论文。'),
('World Bank Open Data','开放数据','独立可用','全球发展指标及开放数据','查看各数据集许可；部分微观数据有单独限制','开放数据目录','全球数据；访问遵循条款','https://data.worldbank.org/','下载有来源和时间口径的数据；记录缺失值、版本及统计定义。'),
('UCI Machine Learning Repository','开放数据','独立可用','公开机器学习基准数据集（Iris 等）','按各数据集许可；不能假定所有数据均可任意再分发','开放数据目录','无机构身份要求','https://archive.ics.uci.edu/dataset/53/iris','用 Iris 复现第一个可验证的基准实验；保留引用、版本及限制。'),
]
keys=['title','category','audience','value','eligibility','status','region','url','action']
data=[dict(zip(keys,r),id=f'FA-{i:03}',checked=DATE) for i,r in enumerate(rows,1)]
(ROOT/'data/opportunities.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
with (ROOT/'data/opportunities.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['id']+keys+['checked']);w.writeheader();w.writerows(data)
# Markdown catalog for no-JS and GitHub users.
text=['# 全球学术机会目录','',f'首轮来源核对：{DATE}。官方页面可访问不代表当前仍有名额。金额、地区、期限及资格必须申请前再次核对。','']
for x in data:
 text += [f"## {x['id']} · {x['title']}",f"- 类别：{x['category']}｜身份：{x['audience']}",f"- 资源：{x['value']}",f"- 资格：{x['eligibility']}",f"- 状态：{x['status']}",f"- 地区：{x['region']}",f"- 下一步：{x['action']}",f"- 官方来源：{x['url']}",'']
(ROOT/'docs/OPPORTUNITIES.md').write_text('\n'.join(text))
# Data is embedded so file:// works; escaped for safe embedding.
page=(ROOT/'tools/site.template.html').read_text()
page=page.replace('@@DATA@@',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')).replace('@@DATE@@',DATE)
(ROOT/'index.html').write_text(page)
print(f'Built {len(data)} records')
