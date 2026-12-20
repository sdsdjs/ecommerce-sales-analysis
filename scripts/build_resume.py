# -*- coding: utf-8 -*-
"""生成中英两份标准单页简历（.docx）。个人信息以占位符标注，填写后重新运行即可。"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DARK = (0x1F, 0x1F, 0x1F)
GREY = (0x55, 0x55, 0x55)


def style_run(run, size=10, bold=False, cn='宋体', en='Calibri', color=DARK):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = en
    run._element.rPr.rFonts.set(qn('w:eastAsia'), cn)
    run.font.color.rgb = RGBColor(*color)


def set_margins(doc):
    for sec in doc.sections:
        sec.top_margin = Cm(1.6)
        sec.bottom_margin = Cm(1.6)
        sec.left_margin = Cm(1.9)
        sec.right_margin = Cm(1.9)


def add_name(doc, name):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(name)
    style_run(r, 20, True, cn='宋体', en='Calibri')


def add_contact(doc, line):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(line)
    style_run(r, 9.5, False, cn='宋体', en='Calibri', color=GREY)


def add_section(doc, title):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title)
    style_run(r, 11, True, cn='宋体', en='Calibri')
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '2')
    bottom.set(qn('w:color'), '999999')
    pbdr.append(bottom)
    pPr.append(pbdr)


def add_line(doc, left, right, bold_left=True):
    """一行：左标题加粗，右时间/地点右对齐（用制表位实现）。"""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.12
    tabs = p.paragraph_format.tab_stops
    tabs.add_tab_stop(Cm(17.2))
    r1 = p.add_run(left)
    style_run(r1, 10, bold_left)
    r2 = p.add_run('\t' + right)
    style_run(r2, 9.5, False, color=GREY)
    return p


def add_sub(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    style_run(r, 9.5, False, color=GREY)


def add_bullet(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.12
    p.paragraph_format.left_indent = Cm(0.5)
    r = p.add_run('•  ' + text)
    style_run(r, 10)


def add_note(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    style_run(r, 9.5, False, color=GREY)


# ---------------------------------------------------------------- 中文

def build_chinese(path):
    doc = Document()
    set_margins(doc)

    add_name(doc, '朱贺')
    add_contact(doc, '电话：13369323456　｜　邮箱：1916280577@qq.com　｜　GitHub：github.com/sdsdjs/ecommerce-sales-analysis')

    add_section(doc, '个人概述')
    add_note(doc, '数据科学与工程硕士在读，本科数据科学与大数据技术；掌握 SQL 多表关联分析、Python（pandas）数据处理与可视化，独立完成电商多表经营分析、钻石价格分析两个公开数据集项目，覆盖数据清洗、指标口径定义、留存与漏斗分析、交互看板搭建。雅思 6.5、英语六级 530，可阅读英文技术资料。')

    add_section(doc, '求职意向')
    add_note(doc, '数据分析实习生 / 数据助理｜远程或坐班均可｜实习时长可协商｜全国不限城市')

    add_section(doc, '教育背景')
    add_line(doc, '新南威尔士大学（UNSW）｜ 数据科学与工程硕士（Master of Data Science and Engineering）', '悉尼，澳大利亚')
    add_sub(doc, '2025 – 2027（预计毕业）')
    add_line(doc, '齐鲁工业大学　｜　数据科学与大数据技术', '济南，中国')
    add_sub(doc, '2021.09 – 2025.06')

    add_section(doc, '专业技能')
    add_bullet(doc, '数据分析与 SQL：多表 JOIN、CTE、窗口函数（ROW_NUMBER / RANK）、Cohort 留存、生命周期漏斗、客户分层 / RFM；指标口径定义与数据清洗')
    add_bullet(doc, 'Python 数据处理：pandas、NumPy、分组聚合、探索性分析（EDA）、matplotlib / seaborn 可视化')
    add_bullet(doc, '建模与评估：RFM 分群、K-means 聚类、逻辑回归、特征编码与标准化、混淆矩阵 / 召回率 / AUC 评估')
    add_bullet(doc, '可视化与 BI：Excel、HTML / CSS / JavaScript、Plotly 交互看板；了解 Tableau、Power BI')
    add_bullet(doc, '数据库与工具：SQLite、Git / GitHub、Jupyter Notebook')
    add_bullet(doc, '语言：中文（母语）、英语（雅思 6.5，CET-6 530）')

    add_section(doc, '项目经历')
    add_line(doc, '项目一 ｜ 巴西电商多表经营分析（Olist 公开数据集）', '2026')
    add_bullet(doc, '在 SQLite 中清洗并整合 8 张关系表（99,441 订单、32,951 商品、3,095 卖家、112,650 订单项），建立索引并校验关联完整性，孤儿外键为 0。')
    add_bullet(doc, '编写 9 条 ANSI SQL 查询，使用多表 JOIN、CTE、窗口函数、Cohort 留存与生命周期漏斗，分析 GMV、客单价、复购、类目、支付方式与评价分布。')
    add_bullet(doc, '发现复购客（≥2 单）仅占客户 3.0%、贡献 5.6% GMV，人均消费约为新客 1.9 倍；生命周期漏斗：首单 93,358 → 复购 2,801 → 高价值 228。')
    add_bullet(doc, '搭建可交互 HTML / JS 看板，支持按客户州、类目、卖家州联动筛选，并撰写分析报告说明结论与局限。')
    add_bullet(doc, '基于 9.3 万客户构建 RFM 特征，使用 K-means（K=4）完成客户分群，输出高价值新客、忠实复购客、低评价客、低价普通客四类画像及差异化运营策略。')
    add_bullet(doc, '采用无泄漏口径（仅使用首单可得特征）构建逻辑回归复购预测模型，完成训练/测试划分与混淆矩阵、召回率、AUC 评估，判断首单信息对复购的预测能力有限。')

    add_line(doc, '项目二 ｜ 真实钻石价格数据分析', '2026')
    add_bullet(doc, '清洗 53,775 条真实成交样本，用 pandas 与 8 条 SQL 查询完成分组、窗口排名、价格分层与交叉分析。')
    add_bullet(doc, '按切工、颜色、净度分组对比均价与每克拉价格，识别出品质等级与克拉大小相互交织、均价差异不能直接等同于品质溢价；将样本分为四档价格层，约 56% 集中在 $3,000 以下，高端层（≥$7,000）占 17.2%、平均克拉 1.55。')
    add_bullet(doc, '识别克拉重量为最强价格驱动因素（r = 0.922），产出交互式价格分析看板。')

    doc.save(path)


# ---------------------------------------------------------------- 英文

def build_english(path):
    doc = Document()
    set_margins(doc)

    add_name(doc, 'Zhu He')
    add_contact(doc, 'Phone: 13369323456　｜　Email: 1916280577@qq.com　｜　GitHub: github.com/sdsdjs/ecommerce-sales-analysis')

    add_section(doc, 'Profile')
    add_note(doc, "Master's student in Data Science and Engineering, BSc in Data Science and Big Data Technology. Proficient in SQL multi-table analysis and Python (pandas) processing/visualization; independently completed two public-dataset projects (e-commerce multi-table analytics, diamond price analysis) covering data cleaning, metric definition, cohort/funnel analysis and interactive dashboards. IELTS 6.5, CET-6 530, able to read English technical materials.")

    add_section(doc, 'Objective')
    add_note(doc, 'Data Analyst Intern / Data Assistant | Remote or on-site | Flexible duration | Open to nationwide locations')

    add_section(doc, 'Education')
    add_line(doc, 'University of New South Wales (UNSW) | Master of Data Science and Engineering', 'Sydney, Australia')
    add_sub(doc, '2025 – 2027 (Expected)')
    add_line(doc, 'Qilu University of Technology | Data Science and Big Data Technology', 'Jinan, China')
    add_sub(doc, '2021.09 – 2025.06')

    add_section(doc, 'Technical Skills')
    add_bullet(doc, 'Data Analysis & SQL: multi-table JOINs, CTEs, window functions (ROW_NUMBER / RANK), cohort retention, lifecycle funnel, customer segmentation / RFM; metric definition and data cleaning')
    add_bullet(doc, 'Python: pandas, NumPy, aggregation, EDA, matplotlib / seaborn')
    add_bullet(doc, 'Modeling & Evaluation: RFM segmentation, K-means clustering, logistic regression, feature encoding and scaling, confusion matrix / recall / AUC')
    add_bullet(doc, 'Visualization & BI: Excel, HTML / CSS / JavaScript, Plotly interactive dashboards; familiarity with Tableau, Power BI')
    add_bullet(doc, 'Databases & Tools: SQLite, Git / GitHub, Jupyter Notebook')
    add_bullet(doc, 'Languages: Native Chinese; English (IELTS 6.5, CET-6 530)')

    add_section(doc, 'Projects')
    add_line(doc, 'Olist Brazilian E-Commerce Multi-Table Analytics | Personal Portfolio', '2026')
    add_bullet(doc, 'Cleaned and integrated 8 relational tables (99,441 orders, 32,951 products, 3,095 sellers, 112,650 order items) in SQLite; built indexes and verified referential integrity with 0 orphan foreign keys.')
    add_bullet(doc, 'Developed 9 ANSI SQL queries using multi-table JOINs, CTEs, window functions, cohort retention and lifecycle funnels to analyze GMV, AOV, repurchase, category, payment method and review scores.')
    add_bullet(doc, 'Found repeat customers (≥2 orders) are only 3.0% of customers yet contribute 5.6% of GMV, spending ~1.9x per customer; funnel: 93,358 first-time → 2,801 repeat → 228 high-value.')
    add_bullet(doc, 'Built an interactive HTML / JS dashboard with cross-filtering by customer state, category and seller state, and documented findings and caveats in a written report.')
    add_bullet(doc, 'Built RFM features for 93k+ customers and applied K-means clustering (K=4) to segment them into four profiles (high-potential new buyers, loyal repeat buyers, low-review buyers, price-sensitive buyers) with tailored strategies.')
    add_bullet(doc, 'Built a leakage-free logistic regression repurchase model using first-order features only; split train/test and evaluated with confusion matrix, recall and AUC, concluding first-order features have limited predictive power for repurchase.')

    add_line(doc, 'Diamond Price Analysis | Personal Portfolio', '2026')
    add_bullet(doc, 'Cleaned 53,775 real transaction samples; analyzed price drivers with pandas and 8 SQL queries (grouping, window ranking, tiering, cross-tabulation).')
    add_bullet(doc, 'Compared prices and per-carat price across cut, color and clarity, finding quality grades are confounded with carat size so raw price gaps do not equal quality premiums; segmented samples into four price tiers, ~56% below $3,000 and the top tier (≥$7,000) at 17.2% and 1.55 carats on average.')
    add_bullet(doc, 'Identified carat as the strongest price driver (r = 0.922) and built an interactive dashboard.')

    doc.save(path)


if __name__ == '__main__':
    build_chinese('resume/简历_中文.docx')
    build_english('resume/Resume_English.docx')
    print('done: resume/简历_中文.docx, resume/Resume_English.docx')
