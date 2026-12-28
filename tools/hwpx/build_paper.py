"""문제지 hwpx 조판 (v0.6, 2026-12-28)

양식: 심화 03회 2차 마감 문제지 hwpx(팀 양식, 기출 2026 5급 상황판단과 같은 꼴 — 글 상자, <상황>ㆍ<보기> 제목 상자,
조ㆍ항ㆍ호 내어쓰기, 선지 한 줄씩). 양식의 문단ㆍ글자 모양 ID를 그대로 쓰고 본문 문단만 새로 만든다.
기출과 03회 양식이 다를 때는 기출을 따른다(사용자 2026-12-28): 법조문도 보통 글자(장평ㆍ자간 손대지 않음).

python3 tools/hwpx/build_paper.py 5S4 --template <03회 문제지.hwpx> -o out.hwpx [--title "해안 PSAT 5급 상황판단 07회"]
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine.common import load_json, run_dir  # noqa: E402

FW = "<hp:fwSpace/>"
TID = [1900001000]


def tops(s):
    out, depth, start = [], 0, None
    for m in re.finditer(r"<hp:p [^>]*?(/?)>|</hp:p>", s):
        if m.group(0).startswith("</"):
            depth -= 1
            if depth == 0:
                out.append((start, m.end()))
        elif m.group(1) != "/":
            if depth == 0:
                start = m.start()
            depth += 1
    return out


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline(t):
    """글자 → hp:t 안쪽. 앞머리 공백은 그대로, 본문 속 두 칸 띄움(기호 뒤)은 전각 공백 둘."""
    lead = len(t) - len(t.lstrip(" "))
    body = esc(t[lead:])
    body = re.sub(r"(?<=\S) {2,}", FW + FW, body)
    body = re.sub(r"⟦(.+?)⟧", lambda m: inline_box(m.group(1)), body)
    return " " * lead + body


def para(pp, cp, inner, cb=0):
    run = f'<hp:run charPrIDRef="{cp}"><hp:t>{inner}</hp:t></hp:run>' if inner is not None else f'<hp:run charPrIDRef="{cp}"/>'
    return f'<hp:p id="2147483648" paraPrIDRef="{pp}" styleIDRef="0" pageBreak="0" columnBreak="{cb}" merged="0">{run}</hp:p>'


def colbreak():
    return para(10, 10, None, 1)


def blank():
    return para(10, 10, None, 0)


def nid():
    TID[0] += 1
    return str(TID[0])


# ---------- 글 상자 속 문단 ----------
LAW = re.compile(r"^제\S{1,4}조(\(|의\d)")
HANG = re.compile(r"^[①②③④⑤⑥⑦⑧⑨⑩]")
HO = re.compile(r"^\s?\d{1,2}\.\s")
MOK = re.compile(r"^\s?[가나다라마바사아자차카타파하]\.\s")
BOGI = re.compile(r"^[ㄱㄴㄷㄹㅁㅂ]\.\s")


def kind(line):
    t = line.strip()
    if LAW.match(t) or HANG.match(t):
        return "law"
    if HO.match(line):
        return "ho"
    if MOK.match(line):
        return "mok"
    if BOGI.match(t):
        return "bogi"
    if t.startswith("○"):
        return "bullet"
    if re.match(r"^[-−–－]\s", t):
        return "dash"
    if t.startswith("※"):
        return "note"
    if re.fullmatch(r"<[^<>]{1,30}>", t) or re.fullmatch(r"\([가-하]\)\s?\S.{0,30}", t) and len(t) < 30:
        return "caption"
    return "text"


PP = {  # (처음, 가운데, 끝, 하나뿐)
    "text": (24, 15, 25, 31), "law": (46, 6, 47, 6), "bullet": (18, 18, 33, 18), "bogi": (26, 11, 27, 26),
    "ho": (13, 13, 13, 13), "dash": (13, 13, 13, 13), "mok": (14, 14, 14, 14), "note": (20, 20, 39, 39), "caption": (37, 37, 37, 37),
}


def width(t):
    return sum(0.55 if ord(c) < 128 else 1.0 for c in t)


def table_xml(rows, total=29326):
    """rows: 칸 글자 목록의 목록. '←' 왼쪽 칸에 합침, '〃' 위 칸에 합침."""
    R, C = len(rows), max(len(r) for r in rows)
    rows = [r + [""] * (C - len(r)) for r in rows]
    own = {}  # (r,c) -> (r0,c0)
    span = {}
    for r in range(R):
        for c in range(C):
            v = rows[r][c].strip()
            if v == "←" and c > 0:
                o = own[(r, c - 1)]
                own[(r, c)] = o
                span[o][1] = max(span[o][1], c - o[1] + 1)
            elif v == "〃" and r > 0 and span[own[(r - 1, c)]][1] == 1:
                o = own[(r - 1, c)]
                own[(r, c)] = o
                span[o][0] = max(span[o][0], r - o[0] + 1)
            else:
                own[(r, c)] = (r, c)
                span[(r, c)] = [1, 1]
    need = [2.5] * C
    for (r, c), (rs, cs) in span.items():
        if cs == 1:
            for part in rows[r][c].split("<br>"):
                need[c] = max(need[c], min(width(part.strip()), 14) + 1.6)
    tot = sum(need)
    ws = [int(total * n / tot) for n in need]
    ws[-1] += total - sum(ws)
    trs = []
    for r in range(R):
        tcs = []
        for c in range(C):
            if own[(r, c)] != (r, c):
                continue
            rs, cs = span[(r, c)]
            lines = rows[r][c].strip().split("<br>")
            ps = "".join(para(16, 10, inline(x.strip())) if x.strip() else para(16, 10, None) for x in lines)
            tcs.append(
                '<hp:tc name="" header="0" hasMargin="1" protect="0" editable="0" dirty="0" borderFillIDRef="2">'
                '<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" linkListNextIDRef="0" '
                f'textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">{ps}</hp:subList>'
                f'<hp:cellAddr colAddr="{c}" rowAddr="{r}"/><hp:cellSpan colSpan="{cs}" rowSpan="{rs}"/>'
                f'<hp:cellSz width="{sum(ws[c:c + cs])}" height="{1000 * rs}"/><hp:cellMargin left="141" right="141" top="141" bottom="141"/></hp:tc>')
        trs.append("<hp:tr>" + "".join(tcs) + "</hp:tr>")
    return (f'<hp:tbl id="{nid()}" zOrder="0" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" '
            f'pageBreak="CELL" repeatHeader="1" rowCnt="{R}" colCnt="{C}" cellSpacing="0" borderFillIDRef="2" noAdjust="0">'
            f'<hp:sz width="{total}" widthRelTo="ABSOLUTE" height="{1000 * R}" heightRelTo="ABSOLUTE" protect="0"/>'
            '<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="PARA" '
            'vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/><hp:outMargin left="141" right="141" top="141" bottom="141"/>'
            '<hp:inMargin left="0" right="0" top="0" bottom="0"/>' + "".join(trs) + "</hp:tbl>")


def body_paras(lines, cp_text=10):
    """상자 속 줄 → 문단 XML. 표 블록은 ('table', caption, rows)."""
    els = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r"\[표(?::(.*?))?\s*(\d+)x(\d+)\]", ln.strip())
        if m:
            cap = (m.group(1) or "").strip()
            rows = []
            i += 1
            while i < len(lines) and lines[i].strip() != "[/표]":
                t = lines[i].strip()
                if t.startswith("|"):
                    rows.append([x for x in t.strip("|").split("|")])
                i += 1
            els.append(("table", cap, rows))
            i += 1
            continue
        if ln.strip():
            els.append((kind(ln), ln, None))
        i += 1
    out = []
    flow = [k for k, _, _ in els]
    for j, (k, ln, rows) in enumerate(els):
        if k == "table":
            if ln:
                out.append(para(19, 10, inline(ln)))
            out.append(f'<hp:p id="2147483648" paraPrIDRef="8" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0">'
                       f'<hp:run charPrIDRef="10">{table_xml(rows)}<hp:t/></hp:run></hp:p>')
            continue
        same_prev = j > 0 and flow[j - 1] == k
        same_next = j + 1 < len(els) and flow[j + 1] == k
        if k == "caption" and j + 1 < len(els) and flow[j + 1] == "table":
            pp = 19
        elif k == "law":
            first = j == 0
            last = j == len(els) - 1 or flow[j + 1] not in ("law", "ho", "mok")
            pp = 46 if first and not last else 47 if last and not first else 6
        else:
            a, b, c, d = PP[k]
            pp = d if not same_prev and not same_next else a if not same_prev else c if not same_next else b
            if k == "text" and j == 0 and same_next is False and len(els) > 1:
                pp = 24
            if k == "text" and j == len(els) - 1 and same_prev is False and len(els) > 1:
                pp = 25
        cp = 17 if k == "note" else cp_text
        out.append(para(pp, cp, inline(ln.rstrip())))
    return "".join(out)


def fold_inline(text):
    """상자 안의 작은 상자(빈칸 '(가)')는 앞뒤 줄과 이어 한 문단으로 — ⟦(가)⟧ 표지."""
    lines = (text or "").split("\n")
    out, depth, i = [], 0, 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("[상자") and depth >= 1 and i + 2 < len(lines) and lines[i + 2].strip() == "[/상자]":
            mark = lines[i + 1].strip()
            nxt = lines[i + 3] if i + 3 < len(lines) else ""
            prev = out.pop() if out else ""
            out.append(f"{prev.rstrip()} ⟦{mark}⟧ {nxt.lstrip()}".rstrip())
            i += 4
            continue
        if ln.strip().startswith("[상자"):
            depth += 1
        elif ln.strip() == "[/상자]":
            depth -= 1
        out.append(ln)
        i += 1
    return "\n".join(out)


def inline_box(mark):
    return (f'</hp:t><hp:tbl id="{nid()}" zOrder="0" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" '
            'dropcapstyle="None" pageBreak="CELL" repeatHeader="1" rowCnt="1" colCnt="1" cellSpacing="0" borderFillIDRef="2" noAdjust="0">'
            '<hp:sz width="3600" widthRelTo="ABSOLUTE" height="1400" heightRelTo="ABSOLUTE" protect="0"/>'
            '<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="PARA" '
            'vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/><hp:outMargin left="141" right="141" top="0" bottom="0"/>'
            '<hp:inMargin left="0" right="0" top="0" bottom="0"/><hp:tr>'
            '<hp:tc name="" header="0" hasMargin="1" protect="0" editable="0" dirty="0" borderFillIDRef="2">'
            '<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" linkListNextIDRef="0" '
            f'textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">{para(16, 10, esc(mark))}</hp:subList>'
            '<hp:cellAddr colAddr="0" rowAddr="0"/><hp:cellSpan colSpan="1" rowSpan="1"/><hp:cellSz width="3600" height="1400"/>'
            '<hp:cellMargin left="141" right="141" top="0" bottom="0"/></hp:tc></hp:tr></hp:tbl><hp:t>')


def split_boxes(text):
    """'[상자]…[/상자]', '[상자:<상황>]…[/상자]' → [(title|None, [줄])]."""
    boxes, cur, title = [], None, None
    for ln in fold_inline(text).split("\n"):
        m = re.match(r"\s*\[상자(?::\s*<(.+?)>)?\]\s*$", ln)
        if m:
            cur, title = [], m.group(1)
            continue
        if ln.strip() == "[/상자]":
            boxes.append((title, cur))
            cur = None
            continue
        if cur is None:
            if ln.strip().startswith("※"):
                boxes.append(("※", [ln.strip()]))   # 상자 밖 주석 — 기출처럼 상자 아래 작은 글자 한 줄
            elif ln.strip():
                boxes.append((None, [ln]))     # 상자 밖 글 — 상자에 넣는다
            continue
        cur.append(ln)
    # 상자 밖 낱줄이 이어지면 하나로
    merged = []
    for b in boxes:
        if merged and b[0] is None and merged[-1][0] is None and getattr(merged[-1], "loose", False):
            merged[-1][1].extend(b[1])
        else:
            merged.append(b)
    return merged


class Tpl:
    def __init__(self, path):
        z = zipfile.ZipFile(path)
        self.files = {n: z.read(n) for n in z.namelist()}
        self.order = z.namelist()
        s = self.files["Contents/section0.xml"].decode("utf-8")
        T = tops(s)
        self.head = s[:T[0][0]]
        self.setup = s[T[0][0]:T[0][1]]
        self.tail = s[T[-1][1]:]
        ps = [s[a:b] for a, b in T]
        self.box1 = next(p for p in ps if 'rowCnt="1" colCnt="1"' in p and "<hp:subList" in p and "&lt;" not in p[:2000] and p.count("<hp:tbl ") == 1)
        self.box3 = next(p for p in ps if "&lt;보  기&gt;" in p and p.count("<hp:tbl ") == 1)

    def box_plain(self, inner):
        p = self.box1
        a = p.index("<hp:subList")
        a = p.index(">", a) + 1
        b = p.index("</hp:subList>")
        p = p[:a] + inner + p[b:]
        return re.sub(r'(<hp:tbl id=")\d+', lambda m: m.group(1) + nid(), p, count=1)

    def box_titled(self, title, inner):
        p = self.box3
        t = title if len(title) != 2 else f"{title[0]}  {title[1]}"
        p = p.replace("&lt;보  기&gt;", esc(f"<{t}>"), 1)
        a = p.index('<hp:cellAddr colAddr="0" rowAddr="2"/>')
        sub = p.rindex("<hp:subList", 0, a)
        sub = p.index(">", sub) + 1
        end = p.rindex("</hp:subList>", 0, a)
        p = p[:sub] + inner + p[end:]
        return re.sub(r'(<hp:tbl id=")\d+', lambda m: m.group(1) + nid(), p, count=1)


def top_box(xml_tbl_para):
    return xml_tbl_para


def stem(n, text, pts):
    if n < 10:
        num = f'<hp:tab width="598" leader="0" type="2"/>{n}.<hp:tab width="560" leader="0" type="1"/>'
    else:
        num = f'{n}.<hp:tab width="550" leader="0" type="1"/>'
    pt = f"{pts:g}"
    return (f'<hp:p id="2147483648" paraPrIDRef="5" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0">'
            f'<hp:run charPrIDRef="12"><hp:t>{num}</hp:t></hp:run><hp:run charPrIDRef="10"><hp:t>{inline(text)} [{pt}점]</hp:t></hp:run></hp:p>')


def option(line):
    m = re.match(r"\s*([①②③④⑤])\s*(.*)", line)
    mark, rest = m.group(1), m.group(2)
    return (f'<hp:p id="2147483648" paraPrIDRef="7" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="10"><hp:t>'
            f'<hp:tab width="1510" leader="0" type="2"/><hp:tab width="560" leader="0" type="1"/>{mark}<hp:tab width="546" leader="0" type="1"/>{inline(rest)}</hp:t></hp:run></hp:p>')


def set_head(a, b):
    return (f'<hp:p id="2147483648" paraPrIDRef="5" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="12"><hp:t>'
            f'[{a}{FW}～{FW}{b}]{FW}{FW}다음 글을 읽고 물음에 답하시오.</hp:t></hp:run></hp:p>')


def boxes_xml(tpl, text):
    out = []
    for title, lines in split_boxes(text):
        if title == "※":
            t = re.sub(r"^※\s*", "", lines[0])
            out.append('<hp:p id="2147483648" paraPrIDRef="7" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="17"><hp:t>'
                       f'<hp:tab width="1510" leader="0" type="2"/><hp:tab width="560" leader="0" type="1"/>※<hp:tab width="546" leader="0" type="1"/>{inline(t)}</hp:t></hp:run></hp:p>')
            continue
        inner = body_paras(lines)
        out.append(tpl.box_titled(title, inner) if title else tpl.box_plain(inner))
    return out


def build(run, tpl_path, out_path, title=None, items=None):
    tpl = Tpl(tpl_path)
    plan = load_json(run / "plan.json")
    slots = {s["번호"]: s for s in plan["자리"]}
    body = []
    nums = sorted(slots)
    for idx, n in enumerate(nums):
        x = items[n] if items else load_json(run / "draft" / f"{n:02d}.json")
        s = slots[n]
        st = s.get("세트")
        if st and n == st[0] and x.get("세트지문"):
            body.append(set_head(st[0], st[-1]))
            body += boxes_xml(tpl, x["세트지문"])
            body.append(colbreak())
        body.append(stem(n, x["발문"], s["배점"]))
        body += boxes_xml(tpl, x.get("지문"))
        if (x.get("보기") or "").strip():
            body.append(tpl.box_titled("보기", body_paras(x["보기"].split("\n"))))
        body += [option(l) for l in x["선지"].split("\n") if l.strip()]
        if idx < len(nums) - 1:
            body.append(colbreak())
    setup = tpl.setup
    if title:
        setup = re.sub(r"해안 PSAT 5급 상황판단 \d+회", esc(title), setup)
    sec = tpl.head + setup + "".join(body) + tpl.tail
    files = dict(tpl.files)
    files["Contents/section0.xml"] = sec.encode("utf-8")
    files["Preview/PrvText.txt"] = (title or "").encode("utf-8")
    hpf = files["Contents/content.hpf"].decode("utf-8")
    hpf = re.sub(r'(<opf:meta name="creator" content="text">)[^<]*', r"\1해안", hpf)
    hpf = re.sub(r'(<opf:meta name="lastsaveby" content="text">)[^<]*', r"\1해안", hpf)
    files["Contents/content.hpf"] = hpf.encode("utf-8")
    with zipfile.ZipFile(out_path, "w") as z:
        for n in tpl.order:
            z.writestr(zipfile.ZipInfo(n), files[n], compress_type=zipfile.ZIP_STORED if n == "mimetype" else zipfile.ZIP_DEFLATED)
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--template", required=True)
    ap.add_argument("-o", required=True)
    ap.add_argument("--title")
    a = ap.parse_args()
    print(build(run_dir(a.run), a.template, a.o, a.title))


if __name__ == "__main__":
    main()
