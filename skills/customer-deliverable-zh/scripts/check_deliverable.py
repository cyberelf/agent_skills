#!/usr/bin/env python3
"""检查交给客户的 pptx / docx：称呼、承诺、进展、内部信息、用词和文件本身的问题。

只用标准库。词语检查只负责提示位置，是否要改由人判断。

用法：
  python3 check_deliverable.py 方案.pptx 方案.docx [--type 方案] [--terms 词表.txt] [--titles]

词表每行一条：  词语（可用正则） => 说明
有“必须处理”的问题时退出码为 1，否则为 0。
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

MUST, LOOK = "必须处理", "逐条判断"

# 名称: (级别, 适用的材料类型, 说明, 正则)
RULES = {
    "称呼": (MUST, "方案 介绍 进展 接口 申报", "不写成信，改用“按照要求”“按照实际情况”或模块名称",
           r"贵方|贵司|贵公司|我方|我司|咱们"),
    "进展和排期": (LOOK, "方案 介绍 接口", "客户材料不写状态、排期和工作量",
              r"(?<![“\"])(?:已实现|已完成|已支持|已验证|已量产|已具备)|规划中|待实现|未实现|开发中|预研|排期|里程碑|"
              r"工作量|工作包|人月|人天|[一二三]期(?!间)|T\s*[+＋]\s*\d+"),
    "指标和承诺": (LOOK, "方案 介绍", "目标值会被当成承诺；举例用的数值可以保留",
              r"[≥≤⩾⩽]\s*\d+(?:\.\d+)?\s*%?|(?:不低于|不少于|不超过|不大于|不高于|至少)\s*\d+|\d+(?:\.\d+)?\s*%|P9\d|"
              r"召回率|误报率|漏报率|准确率|拦截率|覆盖率|连续运行|\d+\s*(?:项|个|条)(?:指标|用例|场景|样本)|验收指标"),
    "绝对说法": (LOOK, "方案 介绍 进展 接口 申报", "没有依据时不写绝对的效果",
             r"杜绝|绝对(?!路径|时间|值)|零误报|零漏报|万无一失|完全避免|彻底解决|百分之百|所有攻击|任何攻击"),
    "内部信息": (LOOK, "方案 介绍 进展 接口 申报", "不写地址、路径、仓库、内部版本和问题单",
             r"localhost|\b\d{1,3}(?:\.\d{1,3}){3}\b|/Users/|/Volumes/|/home/|[A-Z]:\\|(?:github|gitee|gitlab)\.com|"
             r"v\d+(?:alpha|beta)\d*|\bTODO\b|\bFIXME\b|(?i:\bissue\s*#?\d+)|\bPR\s*#?\d+|内部版|内部跟踪|代码分支|代码仓"),
    "演示说法": (LOOK, "方案 介绍 进展", "对客户说产品和场景，不说 demo",
             r"(?i:\bdemo\b)|演示版|演示环境|演示场景"),
    "难懂或空泛的词": (LOOK, "方案 介绍 进展 接口 申报", "换成常见、具体的说法",
                r"口径|兜底|抓手|赋能|颗粒度|组合拳|全方位|多层次|一站式|值得注意的是|综上所述|不难发现|众所周知"),
}


def text_of(node, tag):
    return "".join(t.text or "" for t in node.iter(tag))


def slide_order(z):
    pres = ET.fromstring(z.read("ppt/presentation.xml"))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))}
    for s in pres.iter(P + "sldId"):
        t = rels[s.get(R + "id")]
        yield t.lstrip("/") if t.startswith("/") else "ppt/" + t


def read_pptx(z, issues):
    names = set(z.namelist())
    lines, titles, noted = [], [], []
    for i, name in enumerate(slide_order(z), 1):
        root = ET.fromstring(z.read(name))
        if root.get("show") in ("0", "false"):
            issues.append((MUST, "隐藏页", f"第 {i} 页", "发送前删除隐藏页"))
        title = ""
        for sp in root.iter(P + "sp"):
            ph = sp.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
            if ph is not None and ph.get("type") in ("title", "ctrTitle"):
                title = text_of(sp, A + "t").strip()
        titles.append((i, title))
        for p in root.iter(A + "p"):
            t = text_of(p, A + "t").strip()
            if t:
                lines.append((f"第 {i} 页", t))
        rel = name.replace("slides/", "slides/_rels/") + ".rels"
        for r in ET.fromstring(z.read(rel)) if rel in names else ():
            kind, target = r.get("Type", ""), r.get("Target", "").split("/")[-1]
            if kind.endswith("/notesSlide"):
                n = ET.fromstring(z.read("ppt/notesSlides/" + target))
                for sp in n.iter(P + "sp"):
                    ph = sp.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
                    if ph is not None and ph.get("type") == "body" and text_of(sp, A + "t").strip():
                        t = text_of(sp, A + "t").strip()
                        noted.append(str(i))
                        lines.append((f"第 {i} 页备注", t))
            elif "comment" in kind.lower():
                issues.append((MUST, "批注", f"第 {i} 页", "发送前删除批注"))
    if noted:
        issues.append((LOOK, "备注", f"第 {'、'.join(noted)} 页", "有演讲备注，确认内容可以给客户看，否则删除"))
    # 版式和母版里的页脚、单位名
    for name in sorted(names):
        if re.match(r"ppt/slide(Layout|Master)s/[^/]+\.xml$", name):
            for p in ET.fromstring(z.read(name)).iter(A + "p"):
                t = text_of(p, A + "t").strip()
                if t:
                    lines.append(("版式 " + name.split("/")[-1], t))
    theme = "ppt/theme/theme1.xml"
    if theme in names:
        for kind in ("majorFont", "minorFont"):
            f = next(ET.fromstring(z.read(theme)).iter(A + kind), None)
            ea = f.find(A + "ea") if f is not None else None
            if ea is None or not ea.get("typeface"):
                issues.append((LOOK, "主题字体", kind, "没有设置中文字体，换电脑后字体可能变化"))
    return lines, titles


def read_docx(z, issues):
    lines = []
    for name in z.namelist():
        if not re.match(r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml$", name):
            continue
        root = ET.fromstring(z.read(name))
        where, k = ("正文" if name == "word/document.xml" else name.split("/")[-1]), 0
        for p in root.iter(W + "p"):
            t = text_of(p, W + "t").strip()
            if t:
                k += 1
                lines.append((f"{where}第 {k} 段", t))
        tracked = sum(1 for tag in ("ins", "del", "moveFrom", "moveTo") for _ in root.iter(W + tag))
        if tracked:
            issues.append((MUST, "修订", where, f"有 {tracked} 处未处理的修订"))
    if "word/comments.xml" in z.namelist():
        n = sum(1 for _ in ET.fromstring(z.read("word/comments.xml")).iter(W + "comment"))
        if n:
            issues.append((MUST, "批注", "全文", f"有 {n} 条批注"))
    return lines, []


def props(z):
    out = {}
    for part in ("docProps/core.xml", "docProps/app.xml"):
        if part in z.namelist():
            for e in ET.fromstring(z.read(part)):
                k = e.tag.split("}")[-1]
                if k in ("title", "subject", "creator", "lastModifiedBy", "Company", "Manager", "description", "keywords"):
                    out[k] = (e.text or "").strip()
    return out


# 生成工具留下的默认属性
DEFAULTS = re.compile(r"(?i)pptxgenjs|python-docx|python-pptx|openpyxl|docx\.js|un-named|libreoffice|exporter|generated by|^presentation$|^powerpoint |^(?:user|admin|administrator|root)$")


def load_terms(path):
    terms = []
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if line and not line.startswith("#"):
                word, _, note = line.partition("=>")
                terms.append((re.compile(word.strip()), note.strip()))
    return terms


def excerpt(t, spans, n=16, width=90):
    """把一段里命中的词都标出来，重叠的合并，过长时截断。"""
    merged = []
    for x, y in sorted(spans):
        if merged and x <= merged[-1][1]:
            merged[-1][1] = max(y, merged[-1][1])
        else:
            merged.append([x, y])
    start, out = max(0, merged[0][0] - n), []
    end = min(len(t), max(merged[0][1], min(merged[-1][1], start + width)) + n)
    pos = start
    for x, y in merged:
        if x >= end:
            break
        out += [t[pos:x], "【", t[x:y], "】"]
        pos = y
    return ("…" if start else "") + "".join(out) + t[pos:end] + ("…" if end < len(t) else "")


def check(path, kind, terms, show_titles):
    issues = []
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if re.search(r"[^\x20-\x7e]", n):
                issues.append((MUST, "包内文件名", n, "含非英文字符，Windows 上可能读不到"))
        if any(n.endswith("/") for n in z.namelist()):
            issues.append((LOOK, "包内目录项", "压缩包", "有的在线协作环境打不开，用 zip -d 删除 '*/'"))
        lines, titles = (read_pptx if path.lower().endswith(".pptx") else read_docx)(z, issues)
        meta = props(z)
    for k, v in meta.items():
        if DEFAULTS.search(v):
            issues.append((MUST, "文件属性", k, f"留有工具或系统的默认值“{v}”"))
    hits = {}
    for where, t in lines:
        for name, (level, kinds, note, rx) in RULES.items():
            if kind in kinds.split():
                spans = [m.span() for m in re.finditer(rx, t)]
                if spans:
                    hits.setdefault((level, name, note), {}).setdefault((where, excerpt(t, spans)), None)
        for rx, note in terms:
            spans = [m.span() for m in rx.finditer(t)]
            if spans:
                hits.setdefault((MUST, "项目词表", "以项目约定为准"), {}).setdefault((where, excerpt(t, spans) + "  → " + note), None)
    print(f"\n===== {path}")
    print("文件属性：" + ("；".join(f"{k}={v or '（空）'}" for k, v in meta.items()) or "无"))
    must = 0
    for level in (MUST, LOOK):
        rows = [f"  [{n}] {w}：{d}" for l, n, w, d in issues if l == level]
        for (l, n, note), found in hits.items():
            if l == level:
                rows.append(f"  [{n}] {len(found)} 处。{note}")
                rows += [f"      {w}：{x}" for w, x in found]
        must += len(rows) if level == MUST else 0
        print(f"{level}：" + ("没有发现" if not rows else ""))
        print("\n".join(rows)) if rows else None
    if titles and show_titles:
        print("页面标题（核对“章节标题 - 当页标题”是否统一）：")
        for i, t in titles:
            print(f"  {i:>2}  {t or '（没有标题占位符）'}")
    return must


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--type", default="方案", choices=["方案", "介绍", "进展", "接口", "申报"], help="材料类型，决定检查哪些词")
    ap.add_argument("--terms", help="项目词表")
    ap.add_argument("--titles", action="store_true", help="列出 PPT 每页标题")
    a = ap.parse_args()
    terms = load_terms(a.terms) if a.terms else []
    bad = [f for f in a.files if not f.lower().endswith((".pptx", ".docx"))]
    if bad:
        sys.exit("只支持 pptx 和 docx：" + "、".join(bad))
    total = sum(check(f, a.type, terms, a.titles) for f in a.files)
    print("\n词语检查只提示位置，仍要逐页看图、通读全文。")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
