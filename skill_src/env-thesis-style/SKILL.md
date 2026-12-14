---
name: env-thesis-style
description: >-
  Write, polish, localize (SCI-to-Chinese), and audit Chinese Environmental Science
  and Engineering PhD dissertations using authentic stylometrics distilled from
  34 Chinese PhD dissertations (2021-2026, 4.62M body characters). Use whenever the
  user drafts, rewrites, translates, or reviews PhD thesis sections—especially
  Materials & Methods, Results & Discussion, Abstracts, Introductions, and
  Conclusions—on non-target LC-HRMS/MS screening, plastic additives in soils,
  spatial distribution/drivers, machine learning (semi-quantification, QSAR, SHAP),
  ecological risk/ToxPi prioritization, or soil microbiome/metagenomics.
---

# 环境科学与工程中文博士论文语言风格写作指南 (`env-thesis-style`)

本 Skill 基于 **34 篇中文环境科学与工程博士学位论文**（2021–2026 年，涵盖中科院各院所及清华、浙大、南大、同济、哈工大、中南、中国地质大学等，正文 4,624,961 字、39,920 句）的定量计量统计与逐篇精读提炼而成。

## 一、核心语体基准（所有模式强制对齐）

1. **高信息密度中长句节奏**：34 篇实证平均句长 **63.1 字**，中位句长 **54 字**（IQR：36–78 字）；**中长句（25–60 字，49.6%）与超长句（>60 字，41.4%）合计占 91.0%**，短句（<25 字）仅占 **9.1%**。标准句式骨架为：`前置条件/统计前提 + 核心定量主句 + 括号图表索引 + 审慎推演从句`。
2. **默认客观去人称视角**：优先使用`本研究`、`本章节`、`结果如下`或无主句；仅当用户明确要求“SCI 期刊集群译写体”或沿用其已有草稿人称时，适度使用第一人称复数`我们`，且**绝对禁止中英混杂直译腔**（如`社区组装`、`治疗组`、`显着`、`令人惊讶`、`图 X-X` 无括号裸引）。
3. **图表引用以句末括号为主、句首引导为辅**：句末括号`（图 X.X）`（1,053 次/29 篇）与`（表 X.X）`（327 次/28 篇）是绝对主力，搭配`如图 X.X 所示`（417 次/26 篇）、`如表 X.X 所示`（192 次/27 篇）、`见表 X.X`（116 次/27 篇）；尽量避免`由图 X 可知/可见`（仅 8 次/3 篇）。
4. **统计与单位全篇唯一口径**：均值用`均值 ± SD`（5,732 次/28 篇），偏态分布用`中位数（IQR）`（181 次/19 篇）；显著性 `p`（895 次/20 篇）或 `P`（356 次/10 篇）全篇择一统一；固相浓度须注明`干重`或 `dw`（145 次/20 篇）。
5. **严禁空洞“AI 味”套话与越界断言**：
   - 34 篇博论 **0 次命中**的禁用词：`奠定了坚实基础`、`开辟了新思路`、`提供了有力支撑`、`显而易见`、`显著态势`、`毋庸置疑`、`画上句号`、`综上所述，本研究不仅`、`赋能`、`重要抓手`、`与已有研究一致`（应改用`与之前的研究结果一致`或具名`与 [某学者] 研究相符`）。
   - 严守**统计关联 ≠ 因果机制**、**预测结构（Level 2/3）≠ 标品确证（Level 1）**、**16S 功能预测 ≠ 真实转录表达**三条红线。
6. **事实零臆造原则**：仅使用用户提供的数值、化合物名、软件版本、参数和文献；若关键方法学参数或数据缺失，必须用 `[待补：具体参数]` 标出，绝不编造。

---

## 二、按需加载参考模块路由（Progressive Disclosure）

**执行规则**：开始起草、润色或审校前，**仅按当前任务与章节主题读取对应的 2–3 个参考文件**，不要一次性加载全部文档。

| 任务类型 / 涉及章节 | 必读通用规范 | 必读专题或范例库 |
| :--- | :--- | :--- |
| **去 AI 味、全篇定调、格式/统计核查** | [00_core_stylometrics_and_anti_ai.md](./references/00_core_stylometrics_and_anti_ai.md) | — |
| **摘要、绪论/文献综述、结论与创新点** | [01_abstract_intro_conclusion.md](./references/01_abstract_intro_conclusion.md) | [exemplars_abstract_conclusion.md](./examples/exemplars_abstract_conclusion.md) |
| **材料与方法（通用框架与 QA/QC）** | [02_materials_and_methods.md](./references/02_materials_and_methods.md) | [exemplars_methods.md](./examples/exemplars_methods.md) |
| **结果与讨论、本章小结（通用范式）** | [03_results_and_discussion.md](./references/03_results_and_discussion.md) | [exemplars_results_discussion.md](./examples/exemplars_results_discussion.md) |
| **专题：LC–HRMS/MS 非靶/可疑筛查、谱库与分子网络** | — | [04_topic_nontarget_hrms.md](./references/04_topic_nontarget_hrms.md) |
| **专题：土壤塑料添加剂赋存、空间格局与环境驱动** | — | [05_topic_soil_additives_spatial.md](./references/05_topic_soil_additives_spatial.md) |
| **专题：机器学习半定量（logIE/RF）、QSAR 与 SHAP** | — | [06_topic_machine_learning.md](./references/06_topic_machine_learning.md) |
| **专题：生态风险评估（RQ/SSD）与 ToxPi 优先排序** | — | [07_topic_ecological_risk_prioritization.md](./references/07_topic_ecological_risk_prioritization.md) |
| **专题：土壤微生物群落与宏基因组 C/N/P/S 生态效应** | — | [08_topic_soil_microbiome_metagenome.md](./references/08_topic_soil_microbiome_metagenome.md) |

---

## 三、三大工作模式执行流程

### 模式 A：基于数据 / 大纲起草
1. **识别章节与专题**：确认待写章节属于“摘要/绪论/方法/结果与讨论/结论”哪一类，以及涉及哪几个专题，按上表加载对应 `references/` 与 `examples/`。
2. **搭建骨架与数据映射**：先核对输入数据（检出率、均值±SD/中位数 IQR、检验统计量、`p`/`q` 值、模型指标），确保正文只提炼规律、极值、数量级与排序链，明细入表。
3. **成文与交叉衔接**：使用对应专题的动词搭配、句式骨架与审慎限定词撰写正文，明确前后章数据传递与置信度/半定量口径边界；缺失的仪器或质控参数以 `[待补：...]` 标注。
4. **自检收尾**：按第四节清单复核后输出正文（及配套图注或章节小结，若需要）。

### 模式 B：中文初稿润色 / 英文 SCI 译稿本地化
1. **诊断病灶**：优先读取 `00_core_stylometrics_and_anti_ai.md` 与对应章节模块，扫描以下典型问题：
   - **AI 味套话**（空泛价值升华、高频“不仅如此/总而言之/值得注意的是”）；
   - **英文直译腔**（“我们的结果表明”泛滥、被动句硬译、裸露`图 3-6B`、`被探究`、误译术语）；
   - **碎片短句**（大量 <20 字孤立短句，未用括号引图与条件从句整合）；
   - **逻辑与口径越界**（相关写成因果、Level 3 写成确证、缺少空白/回收率/模型范围限定）。
2. **忠实改写**：在不改变任何实验事实、数值和引用关系的前提下，将句长向 35–75 字中长句融合，替换为地道学术动词与分级 hedging 表达。
3. **对照说明**：输出润色后定稿，并简要列出主要修改点（如删改了哪些 AI 词、修复了哪些因果越界或英译腔）。

### 模式 C：学术语言风格与口径审校
1. 读取 `00_core_stylometrics_and_anti_ai.md` 及对应专题模块。
2. 逐段输出问题清单（含原文定位、问题类型、违背的博士论文实证规范、直接可用的修改建议句），重点排查：
   - 禁用/限用 AI 词汇；
   - 统计量格式一致性（`p` vs `P`、区间连字符 `-`/`~`、干重 `dw` 标注）；
   - 材料与方法可复现要素缺口；
   - 结论与讨论中的相关/因果边界、样本代表性与模型适用域声明。

---

## 四、输出前强制核查清单

- [ ] **零 AI 黑名单词汇**：全文无 `奠定了坚实基础`、`开辟了新思路`、`提供了有力支撑`、`显而易见`、`显著态势`、`毋庸置疑`、`画上句号`、`赋能`、`重要抓手`、`与已有研究一致`。
- [ ] **句法节奏达标**：以 30–75 字复合长句为主干，短句仅作转折或总领点睛；无密集排比口号句。
- [ ] **图表与统计格式统一**：`（图 X.X）` / `如图 X.X 所示` 搭配自然；全篇 `p`/`P` 大小写唯一；缩略语首次出现已展开中文全称。
- [ ] **审慎边界清晰**：相关性/RDA/SEM/SHAP 未越界写成绝对实验因果；非靶向 `Level 1–3` 与半定量误差界限交代清楚；16S 功能预测与宏基因组潜力未混淆为真实转录表达。
- [ ] **数值 100% 忠实输入**：所有数字、化合物、软件版本与样本量均源自用户输入，无脑补或擅改。
