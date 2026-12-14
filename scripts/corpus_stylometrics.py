import csv
import json
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "manifests" / "catalog.csv"
EXTRACTED = ROOT / "extracted"
NOTES = ROOT / "notes"
NOTES.mkdir(parents=True, exist_ok=True)


def extract_body_text(full_text: str) -> str:
    """Keep Chinese body chapters (roughly from 第1章/第一章 to before 参考文献/致谢)."""
    pages = re.split(r"=== PAGE \d+ ===\n", full_text)
    pages = [p for p in pages if p.strip()]
    n = len(pages)
    start = 0
    for i in range(min(45, n)):
        if re.search(r"(^|\n)\s*第\s*[1一]\s*章\s*(绪论|引言|综述|概论)", pages[i][:300]):
            start = i
            break
    if start == 0:
        start = min(10, n // 8)
    end = n
    for i in range(max(start + 5, int(n * 0.55)), n):
        first = "\n".join(pages[i].splitlines()[:5]).replace(" ", "")
        if first.startswith("参考文献") or re.search(r"(^|\n)参考文献(\n|$)", first):
            end = i
            break
    if end <= start + 5:
        end = int(n * 0.90)
    return "\n".join(pages[start:end])


def main():
    with open(CATALOG, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    sent_lengths = []
    thesis_sent_medians = []
    total_body_chars = 0

    fig_patterns = {
        "如图X所示": r"如图\s*\d+[-–.]\d+[a-zA-Z]?\s*所示",
        "（图X）": r"[（(]图\s*\d+[-–.]\d+[a-zA-Z]?(?:[、,，]\s*(?:图\s*)?\d+[-–.]\d+[a-zA-Z]?)*[）)]",
        "由图X可知/可见": r"由图\s*\d+[-–.]\d+[a-zA-Z]?\s*(?:可知|可见|可以看出)",
        "图X展示了/表明/显示": r"图\s*\d+[-–.]\d+[a-zA-Z]?\s*(?:展示了|显示|表明|揭示了|呈现|给出了)",
        "见图X": r"(?:见|详见|参见)\s*图\s*\d+[-–.]\d+",
        "如表X所示": r"如表\s*\d+[-–.]\d+\s*所示",
        "（表X）": r"[（(]表\s*\d+[-–.]\d+[）)]",
        "表X列出/汇总/给出了": r"表\s*\d+[-–.]\d+\s*(?:列出了|列出|汇总了|总结了|给出了|展示了|显示)",
        "见表X": r"(?:见|详见|参见)\s*表\s*\d+[-–.]\d+",
    }

    authentic_phrases = [
        "赋存特征", "环境行为", "环境归趋", "生态风险", "优先排序", "风险商",
        "迁移转化", "降解产物", "转化产物", "非靶向筛查", "疑似筛查", "置信度",
        "特征碎片", "分子网络", "校准曲线", "检出限", "回收率", "平行样", "空白对照",
        "呈显著正相关", "呈显著负相关", "显著高于", "显著低于", "无显著差异",
        "方差分解", "贡献率", "主导因素", "驱动因素", "群落结构", "共现网络",
        "可能归因于", "推测", "提示", "进一步表明", "一定程度上", "总体而言",
        "综上所述", "由此可见", "与已有研究一致", "相比之下", "归因于",
        "可解释性", "特征重要性", "交叉验证", "超参数", "过拟合",
    ]

    ai_isms = [
        "值得注意的是", "不仅如此", "总而言之", "毋庸置疑", "显而易见",
        "画上句号", "提供了有力支撑", "奠定了坚实基础", "开辟了新思路",
        "深入剖析", "深刻揭示", "显著态势", "重要抓手", "赋能",
        "综上所述，本研究不仅", "双刃剑", "至关重要", "不可或缺",
        "扮演着重要角色", "具有重要意义", "迫在眉睫", "不容忽视",
    ]

    stat_patterns = {
        "大写P值 (P < / P =)": r"\bP\s*[<>=≤≥]\s*0\.\d+",
        "小写p值 (p < / p =)": r"(?<![A-Za-z0-9])p\s*[<>=≤≥]\s*0\.\d+",
        "均值±标准差 (±)": r"\d+\.?\d*\s*±\s*\d+\.?\d*",
        "决定系数 (R2 / R²)": r"R[²2]\s*[=＝>≥]\s*0\.\d+",
        "相关系数 (r / ρ)": r"(?<![A-Za-z])[rρ]\s*[=＝]\s*[-−]?0\.\d+",
        "干重表述 (干重 / dw)": r"(?:干重|dw|d\.w\.)",
        "四分位/中位数 (中位数 / IQR)": r"(?:中位数|中位值|四分位|IQR)",
        "单位 μg/kg 或 ng/g": r"(?:μg/kg|µg/kg|ng/g|μg·kg|ng·g)",
    }

    fig_counts = {k: {"hits": 0, "theses": 0} for k in fig_patterns}
    auth_counts = {k: {"hits": 0, "theses": 0} for k in authentic_phrases}
    ai_counts = {k: {"hits": 0, "theses": 0} for k in ai_isms}
    stat_counts = {k: {"hits": 0, "theses": 0} for k in stat_patterns}

    per_thesis = []
    for row in rows:
        full_path = EXTRACTED / row["topic_folder"] / f"{row['id']}_{row['author']}_full.txt"
        full_txt = full_path.read_text(encoding="utf-8")
        body = extract_body_text(full_txt)
        total_body_chars += len(body)

        # Sentence segmentation by CJK sentence-ending punctuation
        raw_sents = re.split(r"[。！？；]", body)
        lens = []
        for s in raw_sents:
            # Count CJK + word tokens roughly as character length of clean prose
            s_clean = re.sub(r"\s+", "", s)
            if 8 <= len(s_clean) <= 250 and len(re.findall(r"[\u4e00-\u9fff]", s_clean)) >= 5:
                lens.append(len(s_clean))
        sent_lengths.extend(lens)
        med = statistics.median(lens) if lens else 0
        thesis_sent_medians.append(med)

        for k, pat in fig_patterns.items():
            hits = len(re.findall(pat, body))
            fig_counts[k]["hits"] += hits
            if hits > 0:
                fig_counts[k]["theses"] += 1

        for k in authentic_phrases:
            hits = body.count(k)
            auth_counts[k]["hits"] += hits
            if hits > 0:
                auth_counts[k]["theses"] += 1

        for k in ai_isms:
            hits = body.count(k)
            ai_counts[k]["hits"] += hits
            if hits > 0:
                ai_counts[k]["theses"] += 1

        for k, pat in stat_patterns.items():
            hits = len(re.findall(pat, body))
            stat_counts[k]["hits"] += hits
            if hits > 0:
                stat_counts[k]["theses"] += 1

        per_thesis.append({
            "id": row["id"],
            "author": row["author"],
            "institution": row["institution"],
            "body_chars": len(body),
            "sentence_count": len(lens),
            "median_sentence_len": round(med, 1),
        })

    sent_lengths.sort()
    n_sents = len(sent_lengths)
    q1 = sent_lengths[int(n_sents * 0.25)]
    med_all = sent_lengths[int(n_sents * 0.50)]
    q3 = sent_lengths[int(n_sents * 0.75)]
    mean_all = round(statistics.mean(sent_lengths), 1)
    short_pct = round(sum(1 for x in sent_lengths if x < 25) / n_sents * 100, 1)
    mid_pct = round(sum(1 for x in sent_lengths if 25 <= x <= 60) / n_sents * 100, 1)
    long_pct = round(sum(1 for x in sent_lengths if x > 60) / n_sents * 100, 1)

    summary = {
        "theses_count": len(rows),
        "total_body_chars": total_body_chars,
        "total_sentences": n_sents,
        "sentence_length": {
            "mean": mean_all,
            "median": med_all,
            "q1": q1,
            "q3": q3,
            "short_lt25_pct": short_pct,
            "mid_25_60_pct": mid_pct,
            "long_gt60_pct": long_pct,
        },
        "figure_table_citations": fig_counts,
        "authentic_phrases": auth_counts,
        "ai_isms": ai_counts,
        "statistical_patterns": stat_counts,
        "per_thesis": per_thesis,
    }
    (NOTES / "corpus_stylometrics.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # Render clean Markdown report
    md = [
        "# 34 篇环境科学与工程博士论文语料库定量计量风格报告",
        "",
        f"- **语料规模**：{len(rows)} 篇中文博士学位论文（2021–2026）",
        f"- **正文总字符数（不含目录/参考文献/致谢）**：{total_body_chars:,} 字",
        f"- **有效分析句数**：{n_sents:,} 句",
        "",
        "## 一、句长分布与节奏特征",
        f"- **平均句长**：{mean_all} 字 | **中位句长**：{med_all} 字（IQR：{q1}–{q3} 字）",
        f"- **句长结构**：短句（<25字）占 **{short_pct}%**，中长句（25–60字）占 **{mid_pct}%**，超长句（>60字）占 **{long_pct}%**",
        "",
        "## 二、图表引用句式实证频次（34 篇正文统计）",
        "| 引用模式 | 总命中次数 | 出现论文数（/34） |",
        "| :--- | :---: | :---: |",
    ]
    for k, v in sorted(fig_counts.items(), key=lambda x: -x[1]["hits"]):
        md.append(f"| {k} | {v['hits']} | {v['theses']} |")

    md += [
        "",
        "## 三、高频地道学术表达 vs. 常见大模型“AI 味”词汇对比",
        "### 3.1 地道博士论文高频表达",
        "| 表达 | 总命中次数 | 出现论文数（/34） |",
        "| :--- | :---: | :---: |",
    ]
    for k, v in sorted(auth_counts.items(), key=lambda x: (-x[1]["theses"], -x[1]["hits"])):
        md.append(f"| `{k}` | {v['hits']} | {v['theses']} |")

    md += [
        "",
        "### 3.2 大模型常见“AI 味”表达在真实博士论文中的出现情况",
        "| 表达 | 总命中次数 | 出现论文数（/34） |",
        "| :--- | :---: | :---: |",
    ]
    for k, v in sorted(ai_counts.items(), key=lambda x: (-x[1]["hits"], x[0])):
        md.append(f"| `{k}` | {v['hits']} | {v['theses']} |")

    md += [
        "",
        "## 四、统计量、显著性与单位格式偏好",
        "| 格式特征 | 总命中次数 | 出现论文数（/34） |",
        "| :--- | :---: | :---: |",
    ]
    for k, v in sorted(stat_counts.items(), key=lambda x: -x[1]["hits"]):
        md.append(f"| {k} | {v['hits']} | {v['theses']} |")

    (NOTES / "corpus_stylometrics.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Stylometrics DONE: {n_sents} sentences, median={med_all}, IQR={q1}-{q3}")


if __name__ == "__main__":
    main()
