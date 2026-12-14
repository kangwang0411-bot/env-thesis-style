import csv
import os
import re
from pathlib import Path
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "manifests" / "catalog.csv"
EXTRACTED = ROOT / "extracted"

CJK = r"\u4e00-\u9fff"
CJK_PUNCT = r"，。；：！？、“”‘’（）《》【】—"


def clean_page_text(raw: str) -> str:
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.splitlines()
    cleaned_lines = []
    for i, line in enumerate(lines):
        s = line.strip()
        if not s:
            continue
        # Drop pure page numbers or Roman numerals at top/bottom
        if (i < 2 or i >= len(lines) - 2) and re.fullmatch(r"[-—–\s]*([0-9]{1,4}|[IVXLCDMivxlcdm]{1,6})[-—–\s]*", s):
            continue
        # Drop typical repetitive dissertation running headers
        if i < 2 and len(s) <= 40 and re.search(r"(博士学位论文|学位论文|中国知网|第\s*[一二三四五六七八0-9]+\s*章)", s) and not re.search(r"[。；，]", s):
            # Only drop if it looks like a running header (no sentence punctuation)
            if "博士学位论文" in s or "学位论文" in s or "中国知网" in s:
                continue
        # Collapse spurious horizontal whitespace between CJK characters/punctuation
        s = re.sub(rf"(?<=[{CJK}{CJK_PUNCT}])[ \t]+(?=[{CJK}{CJK_PUNCT}])", "", s)
        # Collapse multiple spaces
        s = re.sub(r"[ \t]{2,}", " ", s)
        cleaned_lines.append(s)
    return "\n".join(cleaned_lines)


def merge_wrapped_lines(text: str) -> str:
    """Join soft-wrapped lines inside paragraphs while keeping headings and bullets."""
    lines = text.splitlines()
    out = []
    buf = ""
    heading_re = re.compile(
        r"^(=== PAGE |第[一二三四五六七八九十0-9]+章|\d+\.\d+(\.\d+)?\s+|摘要|Abstract|目录|参考文献|致谢|创新点|结论)"
    )
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if heading_re.match(s):
            if buf:
                out.append(buf)
                buf = ""
            out.append(s)
            continue
        if not buf:
            buf = s
        else:
            # If previous line ended with sentence punctuation, start new paragraph
            if buf[-1] in "。！？；：.!?" or len(buf) > 400:
                out.append(buf)
                buf = s
            else:
                # Join without space if CJK, else with space
                if re.match(rf"[{CJK}{CJK_PUNCT}]", s[0]) and re.match(rf"[{CJK}{CJK_PUNCT}]", buf[-1]):
                    buf += s
                else:
                    buf += " " + s
    if buf:
        out.append(buf)
    return "\n".join(out)


def find_body_bounds(pages: list[str]) -> tuple[int, int]:
    """Return (body_start_idx, refs_start_idx) as 0-based page indices."""
    n = len(pages)
    toc_idx = -1
    for i in range(min(25, n)):
        head = pages[i][:300].replace(" ", "")
        if "目录" in head and ("第1章" in pages[i] or "第一章" in pages[i] or "摘要" in pages[i] or "1.1" in pages[i]):
            toc_idx = i
    body_start = max(0, toc_idx + 1) if toc_idx >= 0 else min(8, n // 10)
    for i in range(body_start, min(n, 40)):
        if re.search(r"(^|\n)\s*第\s*[1一]\s*章\s*(绪论|引言|综述|概论)", pages[i]):
            body_start = i
            break
    refs_start = n
    for i in range(n - 1, max(body_start, int(n * 0.55)), -1):
        head = pages[i][:400].replace(" ", "")
        if re.search(r"(^|\n)(参考文献|致谢|攻读.*期间|个人简历)", head):
            if "参考文献" in head:
                refs_start = i
                # keep scanning backwards slightly in case refs span multiple pages, find first ref page
            elif "致谢" in head and i < refs_start:
                refs_start = i
    # Refine first page of 参考文献
    for i in range(max(body_start, int(n * 0.55)), n):
        first_lines = "\n".join(pages[i].splitlines()[:5]).replace(" ", "")
        if re.search(r"(^|\n)参考文献(\n|$)", first_lines) or first_lines.startswith("参考文献"):
            refs_start = i
            break
    if refs_start <= body_start + 5:
        refs_start = int(n * 0.90)
    return body_start, refs_start


def extract_toc(pages: list[str]) -> str:
    toc_chunks = []
    in_toc = False
    for i in range(min(25, len(pages))):
        p = pages[i]
        compact = p[:120].replace(" ", "")
        if not in_toc and ("目录" in compact or "目次" in compact):
            in_toc = True
        if in_toc:
            toc_chunks.append(p)
            if len("\n".join(toc_chunks)) > 3200 or len(toc_chunks) >= 4:
                break
            # Stop if next page starts chapter 1 body prose
            if i + 1 < len(pages) and re.search(r"^第\s*[1一]\s*章\s*(绪论|引言)", pages[i + 1][:80].replace(" ", "")):
                if "1.1" not in pages[i + 1][:200] or "。" in pages[i + 1][:400]:
                    break
    txt = "\n".join(toc_chunks)
    return txt[:3500] if txt else "(未识别到独立目录页)"


def extract_zh_abstract(pages: list[str]) -> str:
    abs_chunks = []
    in_abs = False
    for i in range(min(20, len(pages))):
        p = pages[i]
        compact = p[:160].replace(" ", "")
        if not in_abs and re.search(r"(^|\n)摘\s*要", compact):
            in_abs = True
        if in_abs:
            # Stop before English Abstract
            if i > 0 and re.search(r"(^|\n)\s*Abstract\b", p[:120], re.I) and abs_chunks:
                break
            abs_chunks.append(p)
            if "关键词" in p or "关键字" in p or len("\n".join(abs_chunks)) > 3200:
                break
    txt = merge_wrapped_lines("\n".join(abs_chunks))
    if not txt:
        # fallback: pages 1-4
        txt = merge_wrapped_lines("\n".join(pages[1:4]))[:2500]
    return txt[:3500]


def collect_window(pages: list[str], center: int, back: int = 0, fwd: int = 2, max_chars: int = 2800) -> str:
    lo = max(0, center - back)
    hi = min(len(pages), center + fwd + 1)
    txt = merge_wrapped_lines("\n".join(pages[lo:hi]))
    return txt[:max_chars]


def build_slices(row: dict, pages: list[str]) -> str:
    n = len(pages)
    body_start, refs_start = find_body_bounds(pages)
    toc_txt = extract_toc(pages)
    abs_txt = extract_zh_abstract(pages)

    # 1. Intro (Ch 1): early pages + end of Ch 1 (gaps/objectives)
    ch2_idx = body_start + max(6, int((refs_start - body_start) * 0.16))
    for i in range(body_start + 2, min(refs_start, body_start + int(n * 0.35))):
        first = "\n".join(pages[i].splitlines()[:4]).replace(" ", "")
        if re.search(r"第\s*[2二]\s*章", first):
            ch2_idx = i
            break
    intro_head = collect_window(pages, body_start, back=0, fwd=2, max_chars=1800)
    intro_tail_idx = max(body_start + 1, ch2_idx - 3)
    intro_tail = collect_window(pages, intro_tail_idx, back=0, fwd=2, max_chars=2000)

    # 2. Materials & Methods blocks
    method_kw = re.compile(
        r"(材料与方法|实验方法|研究方法|样品采集|试剂与仪器|仪器与试剂|实验试剂|前处理|质谱条件|色谱条件|分析方法|模型构建|风险评估方法|生物信息学|宏基因组分析|测序与数据分析|质量控制|QA/QC)"
    )
    method_hits = []
    for i in range(ch2_idx, refs_start):
        head = "\n".join(pages[i].splitlines()[:10])
        if method_kw.search(head):
            if not method_hits or i - method_hits[-1] >= 6:
                method_hits.append(i)
    if not method_hits:
        span = max(1, refs_start - ch2_idx)
        method_hits = [ch2_idx + int(span * 0.05), ch2_idx + int(span * 0.40)]
    method_blocks = []
    for idx in method_hits[:3]:
        method_blocks.append(f"#### [源自第 {idx+1} 页起]\n" + collect_window(pages, idx, back=0, fwd=2, max_chars=2300))

    # 3. Results & Discussion blocks + Chapter Summaries
    rd_kw = re.compile(
        r"(结果与讨论|结果与分析|赋存特征|空间分布|影响因素|特征识别|预测性能|特征重要性|SHAP|生态风险|优先排序|优控清单|微生物群落|功能基因|养分循环|方差分解|本章小结)"
    )
    rd_hits = []
    summary_hits = []
    for i in range(ch2_idx, refs_start):
        head = "\n".join(pages[i].splitlines()[:12])
        if "本章小结" in pages[i][:600]:
            if not summary_hits or i - summary_hits[-1] >= 5:
                summary_hits.append(i)
        if rd_kw.search(head) and not method_kw.search(pages[i][:200]):
            if not rd_hits or i - rd_hits[-1] >= 8:
                rd_hits.append(i)
    if len(rd_hits) < 2:
        span = max(1, refs_start - ch2_idx)
        for frac in [0.18, 0.48, 0.72]:
            cand = ch2_idx + int(span * frac)
            if all(abs(cand - h) >= 5 for h in rd_hits):
                rd_hits.append(cand)
    rd_blocks = []
    for idx in rd_hits[:4]:
        rd_blocks.append(f"#### [源自第 {idx+1} 页起]\n" + collect_window(pages, idx, back=0, fwd=2, max_chars=2400))
    for idx in summary_hits[:2]:
        rd_blocks.append(f"#### [本章小结：第 {idx+1} 页]\n" + collect_window(pages, idx, back=0, fwd=1, max_chars=1500))

    # 4. Conclusion, Innovations & Outlook (before refs_start)
    concl_idx = max(ch2_idx, refs_start - 5)
    for i in range(max(ch2_idx, int(refs_start * 0.75)), refs_start):
        first = "\n".join(pages[i].splitlines()[:5]).replace(" ", "")
        if re.search(r"(第[四五六七八4-8]章.*(结论|总结)|全?文?总结与展望|结论与展望|主要结论|主要创新点)", first):
            concl_idx = i
            break
    concl_txt = merge_wrapped_lines("\n".join(pages[concl_idx:min(refs_start, concl_idx + 5)]))[:3500]

    parts = [
        f"# {row['id']} | {row['title']}",
        f"- **作者**：{row['author']} | **培养单位**：{row['institution']} | **年份**：{row['year']} | **总页数**：{n}",
        f"- **主题目录**：`{row['topic_folder']}` | **DOI**：`{row['doi']}`",
        f"- **关键词**：{row['keywords']}",
        "",
        "## 一、目录结构",
        toc_txt,
        "",
        "## 二、中文摘要",
        abs_txt,
        "",
        "## 三、绪论（背景切入、科学空白与研究内容）",
        "### 3.1 绪论开篇",
        intro_head,
        "",
        "### 3.2 科学空白与研究内容衔接",
        intro_tail,
        "",
        "## 四、材料与方法（典型章节切片）",
        "\n\n".join(method_blocks),
        "",
        "## 五、结果与讨论及本章小结（典型章节切片）",
        "\n\n".join(rd_blocks),
        "",
        "## 六、全文结论、主要创新点与研究展望",
        concl_txt,
        "",
    ]
    return "\n".join(parts)


def main():
    with open(CATALOG, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    stats = []
    for row in rows:
        pdf_path = ROOT / row["local_file"].replace("/", os.sep)
        out_dir = EXTRACTED / row["topic_folder"]
        out_dir.mkdir(parents=True, exist_ok=True)
        base_name = f"{row['id']}_{row['author']}"
        full_path = out_dir / f"{base_name}_full.txt"
        slice_path = out_dir / f"{base_name}_slices.md"

        doc = pypdfium2.PdfDocument(str(pdf_path)) if False else pdfium.PdfDocument(str(pdf_path))
        pages = []
        raw_pages_out = []
        for idx in range(len(doc)):
            tp = doc[idx].get_textpage()
            txt = clean_page_text(tp.get_text_range())
            tp.close()
            pages.append(txt)
            raw_pages_out.append(f"=== PAGE {idx+1} ===\n{txt}")
        doc.close()

        full_text = "\n\n".join(raw_pages_out)
        full_path.write_text(full_text, encoding="utf-8")

        slices_md = build_slices(row, pages)
        slice_path.write_text(slices_md, encoding="utf-8")
        stats.append((row["id"], row["author"], len(pages), len(full_text), len(slices_md)))
        print(f"OK {row['id']} {row['author']}: pages={len(pages)}, full_chars={len(full_text)}, slice_chars={len(slices_md)}")

    min_slice = min(s[4] for s in stats)
    print(f"\nDONE: {len(stats)}/34 extracted. Min slice chars = {min_slice}")


if __name__ == "__main__":
    main()
