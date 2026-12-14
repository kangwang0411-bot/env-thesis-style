import csv
from pathlib import Path

ROOT = Path(WORKSPACES[0]) if WORKSPACES else Path(__file__).resolve().parent.parent
CATALOG = ROOT / "manifests" / "catalog.csv"
NOTES_PAPERS = ROOT / "notes" / "papers"
NOTES_THEMES = ROOT / "notes" / "themes"
NOTES_PAPERS.mkdir(parents=True, exist_ok=True)
NOTES_THEMES.mkdir(parents=True, exist_ok=True)

with open(CATALOG, "r", encoding="utf-8-sig", newline="") as f:
    ROWS = list(csv.DictReader(f))

# Split 34 papers into 12 disjoint chunks (<= 3 papers each)
CHUNKS = [ROWS[i : i + 3] for i in range(0, len(ROWS), 3)]
WAVE1 = CHUNKS[:6]
WAVE2 = CHUNKS[6:]


def build_paper_prompt(chunk: list[dict]) -> str:
    items_desc = []
    for r in chunk:
        slice_path = ROOT / "extracted" / r["topic_folder"] / f"{r['id']}_{r['author']}_slices.md"
        full_path = ROOT / "extracted" / r["topic_folder"] / f"{r['id']}_{r['author']}_full.txt"
        out_path = NOTES_PAPERS / f"{r['id']}_{r['author']}_style.md"
        items_desc.append(
            f"- **{r['id']} | {r['author']} ({r['institution']}, {r['year']})**: 《{r['title']}》\n"
            f"  - 所属专题：`{r['topic_folder']}`\n"
            f"  - 切片文件：`{slice_path}`\n"
            f"  - 全文文件（仅在切片缺段时按行按需查阅）：`{full_path}`\n"
            f"  - 必须写入的输出笔记路径：`{out_path}`"
        )
    joined = "\n".join(items_desc)
    return f"""你是环境科学与工程中文博士论文语言风格分析专家。请深度阅读以下 {len(chunk)} 篇博士论文的章节切片文件，并为每一篇**分别**写入一份独立、扎实的语言风格分析卡片（严禁合并成一个文件）。

待分析论文与输出路径：
{joined}

每份 `notes/papers/<id>_<author>_style.md` 必须严格包含以下 7 个板块（全部基于原文真实文本提炼，不得臆造数值或原文没有的表述）：
1. **基本信息与篇章结构**：章节总数、各章推进逻辑（如“方法建立→赋存特征→影响因素/机理→风险评估/生态效应”）、一级/二级/三级小节标题的典型命名句式。
2. **摘要与绪论写法**：摘要四要素结构（背景痛点→方法手段→核心发现→意义结论）及篇幅节奏；绪论中从研究背景切入到“研究不足/科学空白”再到“本文研究内容/科学问题”的精确衔接句式（摘录 2–3 句原句骨架）。
3. **材料与方法表述风格**：实验试剂与仪器（纯度/厂家/型号括号标注法）、样品采集与前处理、QA/QC（空白/平行样/回收率/检出限）、质谱/统计/机器学习/风险/生信参数如何客观、紧凑、可复现地交代。
4. **结果与讨论表述风格（核心重点）**：
   - 引图引表习惯（段首/句中/括号引用比例与高频模板）；
   - 定量数据陈述节奏（均值/中位数/范围/百分比/贡献率/倍数的紧凑写法）；
   - 组间对比与空间/时间分异表述方式；
   - 与已有文献对比句式（印证/差异/解释）；
   - 机理推演与审慎限定（hedging）措辞（如“可能归因于”“提示”“一定程度上”“尚需进一步验证”）；
   - 本章小结结构与收束句式。
5. **全文结论、创新点与展望写法**：如何分条凝练主要结论、创新点表述的克制程度、研究局限与展望的衔接方式。
6. **高频学术动词、术语搭配与过渡句清单**：至少摘录 15 个该论文高频/精准学术动词与搭配，以及 5–8 个真实段落过渡句。
7. **脱敏典范微段落（3–5 段，每段 3–6 句）**：忠实保留原文句式骨架与学术语感，仅将具体采样地名、样品编号或敏感细节替换为 `[研究区域]`、`[某类污染物]`、`[XX%]` 等占位符（或保留典型范式），注明所属章节与功能（如“材料与方法-QA/QC”“结果与讨论-机理推演与审慎限定”）。

请逐篇读取切片后调用 `write_file` 写入各自对应的输出路径，全部写完后通过 `finish` 返回已写入的文件路径列表与每篇字数概览。"""


def build_theme_prompt(topic_folder: str, papers: list[dict]) -> str:
    card_paths = [str(NOTES_PAPERS / f"{r['id']}_{r['author']}_style.md") for r in papers]
    stylometrics_path = str(NOTES / "corpus_stylometrics.md") if "NOTES" in globals() else str(ROOT / "notes" / "corpus_stylometrics.md")
    out_path = NOTES_THEMES / f"{topic_folder}_guide.md"
    cards_list = "\n".join(f"- `{p}`" for p in card_paths)
    return f"""你是环境科学与工程中文博士论文写作风格总编。请阅读本专题（`{topic_folder}`）下全部 {len(papers)} 篇博士论文的风格分析卡片，以及语料库定量统计报告，综合提炼一份可直接指导后续构建 Skill 的专题写作风格指南。

输入文件：
- 定量统计报告：`{stylometrics_path}`
- 本专题逐篇风格卡片：
{cards_list}

输出文件（使用 `write_file` 写入）：`{out_path}`

`{out_path}` 必须包含以下 5 个部分：
1. **专题语体定位与篇章组织规律**（本专题 {len(papers)} 篇博论共有的逻辑链条与小节标题模板）。
2. **高频核心术语、标准缩写与精准动词搭配表**（至少 25 组“名词/方法 + 精准动词”及英文缩写规范）。
3. **“材料与方法”必写要素清单与可复用句式骨架**（含仪器参数、前处理/模型构建、QA/QC 与验证口径的紧凑写法）。
4. **“结果与讨论”段落推进模板与学术审慎表达库**（含定量陈述模板、对比与文献互证模板、机理推演与严格限定相关/因果边界的 hedging 句式、本章小结模板）。
5. **精选脱敏典范微段落（6–10 段）**：从本专题多篇卡片中筛选最具代表性的“材料与方法”与“结果与讨论”微段落（3–6 句/段），标明来源主题与适用写作场景。

全部读取并综合写入 `{out_path}` 后，通过 `finish` 返回写入确认与核心亮点摘要。"""


phase("Phase 1A: Deep-reading first 6 batches (18 dissertations)")
res_w1 = await parallel(
    WAVE1,
    lambda chunk: agent(
        build_paper_prompt(chunk),
        schema={"type": "string"},
        role=f"Deep-read {chunk[0]['id']}..{chunk[-1]['id']}",
        type_name="self",
        workspace="inherit",
        model="flash",
    ),
)
for r in res_w1:
    log("Wave1:", r[:300])

phase("Phase 1B: Deep-reading remaining 6 batches (16 dissertations)")
res_w2 = await parallel(
    WAVE2,
    lambda chunk: agent(
        build_paper_prompt(chunk),
        schema={"type": "string"},
        role=f"Deep-read {chunk[0]['id']}..{chunk[-1]['id']}",
        type_name="self",
        workspace="inherit",
        model="flash",
    ),
)
for r in res_w2:
    log("Wave2:", r[:300])

# Group papers by topic_folder for Phase 2
TOPICS = {}
for r in ROWS:
    TOPICS.setdefault(r["topic_folder"], []).append(r)

phase("Phase 2: Synthesizing 6 thematic style guides")
res_themes = await parallel(
    list(TOPICS.items()),
    lambda item: agent(
        build_theme_prompt(item[0], item[1]),
        schema={"type": "string"},
        role=f"Synthesize {item[0]}",
        type_name="self",
        workspace="inherit",
        model="flash",
    ),
)
for r in res_themes:
    log("Theme:", r[:300])

log("Workflow complete: 34 paper cards + 6 thematic guides synthesized.")
