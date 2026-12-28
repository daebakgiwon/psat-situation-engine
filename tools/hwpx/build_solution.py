"""해설지 hwpx 조판 (v0.6, 2026-12-28)

양식: 심화 03회 2차 마감 해설지 hwpx(첫 구역 정답표, 둘째 구역 빠른 정답ㆍ총평ㆍ문항별 해설).
문항마다: 제목(소재) → 정답ㆍ난이도ㆍ유형 표 → 출제자의 논평 표 → (법ㆍ텍스트) 정오 판단 → 풀이 / (퀴즈ㆍ계산ㆍ선정) 풀이ㆍ표 → 정오 판단.
난이도 별은 블라인드 체감 난도(1~5)를 반올림하고 배점에 맞춰 3.5점은 4개 이상, 1.5점은 2개 이하.

python3 tools/hwpx/build_solution.py 5S4 --template <03회 해설지.hwpx> -o out.hwpx --round 7
"""
import argparse
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_json, run_dir  # noqa: E402
from types_ import 유형 as 유형of  # noqa: E402
from build_paper import esc, tops, nid  # noqa: E402

NB = "<hp:nbSpace/>"
FW = "<hp:fwSpace/>"
CIRC = "①②③④⑤"
SOLVE_FIRST = ("퀴즈", "규칙", "셈", "선정", "세뒤")


def txt(t):
    t = esc(t)
    return re.sub(r"(?<=\S) {2,}", FW + FW, t)


def subst_texts(xml, new):
    """xml 속 <hp:t>…</hp:t> 를 차례대로 new 의 글자로 바꾼다(None 이면 그대로)."""
    it = iter(new)

    def rep(m):
        v = next(it, None)
        return m.group(0) if v is None else f"<hp:t>{esc(v)}</hp:t>"
    return re.sub(r"<hp:t>[^<]*</hp:t>", rep, xml)


def p(pp, st, cp, inner, pb=0, cb=0, pid="2147483648"):
    return (f'<hp:p id="{pid}" paraPrIDRef="{pp}" styleIDRef="{st}" pageBreak="{pb}" columnBreak="{cb}" merged="0">'
            f'<hp:run charPrIDRef="{cp}"><hp:t>{inner}</hp:t></hp:run></hp:p>')


def head(label):
    return p(6, 8, 8, f"{FW}{label}{FW}")


def judge(mark, sentence, verdict, basis, desc):
    a = (f'<hp:p id="2147483648" paraPrIDRef="{13 if mark[0] in "ㄱㄴㄷㄹㅁ" else 12}" styleIDRef="{19 if mark[0] in "ㄱㄴㄷㄹㅁ" else 18}" '
         f'pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="19"><hp:t>{esc(mark)}{NB}{txt(sentence)} </hp:t></hp:run>'
         f'<hp:run charPrIDRef="20"><hp:t>({verdict})</hp:t></hp:run></hp:p>')
    b = p(14, 20, 21, txt(f"↳ {basis} — {desc}" if basis else f"↳ {desc}"))
    return a + b


def walk(t):
    return p(15, 21, 21, txt(t))


def md_rows(md):
    rows = []
    for ln in (md or "").split("\n"):
        ln = ln.strip()
        if not ln.startswith("|") or re.fullmatch(r"\|[\s:|-]+\|", ln):
            continue
        rows.append([c.strip() for c in ln.strip("|").split("|")])
    return rows


def width(t):
    return sum(0.55 if ord(c) < 128 else 1.0 for c in t)


def sol_table(md, total=24300):
    rows = md_rows(md)
    if not rows:
        return ""
    C = max(len(r) for r in rows)
    rows = [r + [""] * (C - len(r)) for r in rows]
    need = [max(2.5, max(min(width(r[c]), 16) for r in rows) + 1.6) for c in range(C)]
    ws = [int(total * n / sum(need)) for n in need]
    ws[-1] += total - sum(ws)
    trs = []
    for r, row in enumerate(rows):
        tcs = []
        for c, v in enumerate(row):
            tcs.append(
                '<hp:tc name="" header="0" hasMargin="0" protect="0" editable="0" dirty="0" borderFillIDRef="21">'
                '<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" linkListNextIDRef="0" '
                'textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">'
                f'<hp:p id="2147483648" paraPrIDRef="9" styleIDRef="22" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="22"><hp:t>{txt(v)}</hp:t></hp:run></hp:p>'
                f'</hp:subList><hp:cellAddr colAddr="{c}" rowAddr="{r}"/><hp:cellSpan colSpan="1" rowSpan="1"/>'
                f'<hp:cellSz width="{ws[c]}" height="1000"/><hp:cellMargin left="510" right="510" top="141" bottom="141"/></hp:tc>')
        trs.append("<hp:tr>" + "".join(tcs) + "</hp:tr>")
    R = len(rows)
    tbl = (f'<hp:tbl id="{nid()}" zOrder="0" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" '
           f'pageBreak="CELL" repeatHeader="1" rowCnt="{R}" colCnt="{C}" cellSpacing="0" borderFillIDRef="21" noAdjust="0">'
           f'<hp:sz width="{total}" widthRelTo="ABSOLUTE" height="{1000 * R}" heightRelTo="ABSOLUTE" protect="0"/>'
           '<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="PARA" '
           'vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/><hp:outMargin left="0" right="0" top="0" bottom="850"/>'
           '<hp:inMargin left="510" right="510" top="141" bottom="141"/>' + "".join(trs) + "</hp:tbl>")
    return (f'<hp:p id="2147483648" paraPrIDRef="15" styleIDRef="21" pageBreak="0" columnBreak="0" merged="0">'
            f'<hp:run charPrIDRef="21">{tbl}<hp:t/></hp:run></hp:p>')


def stars(n, slot, blind):
    d = blind.get(n)
    k = int(d + 0.5) if d is not None else {"하": 2, "중": 3, "상": 4}[slot["등급"]]
    if slot["배점"] >= 3.5:
        k = max(k, 4)
    elif slot["배점"] <= 1.5:
        k = min(k, 2)
    else:
        k = min(max(k, 2), 4)
    return "★" * k + "☆" * (5 - k)


def option_lines(x):
    out = {}
    for ln in (x.get("선지") or "").split("\n"):
        m = re.match(r"\s*([①②③④⑤])\s*(.*)", ln)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def bogi_lines(x):
    out = {}
    for ln in (x.get("보기") or "").split("\n"):
        m = re.match(r"\s*([ㄱㄴㄷㄹㅁ])\.\s*(.*)", ln)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def judgments(x):
    h = x.get("해설") or {}
    js = h.get("정오판단") or []
    if not js:
        return ""
    bo, op = bogi_lines(x), option_lines(x)
    out = []
    use_bogi = bool(bo) and len(js) == len(bo)
    keys = list(bo) if use_bogi else list(CIRC)
    for i, j in enumerate(js):
        k = j.get("보기") or j.get("선지") or (keys[i] if i < len(keys) else "")
        k = k.strip()
        if k in bo:
            mark, sent = f"{k}.", bo[k]
        elif k in op:
            mark, sent = k, op[k]
        else:
            mark, sent = k or "·", ""
        out.append(judge(mark, sent, j.get("판정", ""), j.get("근거위치", ""), j.get("설명", "")))
    return head("정오 판단") + "".join(out)


def solution_body(x, slot):
    h = x.get("해설") or {}
    walks = "".join(walk(t) for t in (h.get("풀이") or []) if t.strip())
    if h.get("빠른길"):
        walks += walk("빠른 길: " + h["빠른길"])
    tbl = sol_table(h.get("표"))
    sol = (head("풀이") + tbl + walks) if (tbl or walks) else ""
    jud = judgments(x)
    return (sol + jud) if slot["갈래"] in SOLVE_FIRST else (jud + sol)


class Tpl:
    def __init__(self, path):
        z = zipfile.ZipFile(path)
        self.files = {n: z.read(n) for n in z.namelist()}
        self.order = z.namelist()
        s1 = self.files["Contents/section1.xml"].decode("utf-8")
        T = tops(s1)
        P = [s1[a:b] for a, b in T]
        self.s1_head, self.s1_tail = s1[:T[0][0]], s1[T[-1][1]:]
        self.setup = P[0]
        self.ans_head, self.ans_grid, self.sum_head = P[1], P[2], P[3]
        self.gap = P[3 - 0] if False else None
        i_title = next(i for i, q in enumerate(P) if 'styleIDRef="10"' in q[:200])
        self.info = P[i_title + 1]
        self.comment = P[i_title + 2]
        self.s0 = self.files["Contents/section0.xml"].decode("utf-8")


def build(run, tpl_path, out_path, rnd):
    tpl = Tpl(tpl_path)
    plan = load_json(run / "plan.json")
    slots = {s["번호"]: s for s in plan["자리"]}
    nums = sorted(slots)
    items = {n: load_json(run / "draft" / f"{n:02d}.json") for n in nums}
    blind = {}
    for f in sorted((run / "점검").glob("[bB]*.json")):
        for r in load_json(f):
            if isinstance(r, dict) and r.get("난도") is not None:
                blind[r["번호"]] = float(r["난도"])
    ans = {n: items[n]["정답"] for n in nums}
    # 첫 구역: 정답표(숫자)
    s0 = tpl.s0
    T0 = tops(s0)
    a, b = T0[0]
    cover = s0[a:b]
    new = [f"2027년도 시대인재PSAT 심화 전국 모의고사 {rnd}회", None, None, None, None, None, None, None]
    for k in range(1, 21):
        new += [str(k), str(CIRC.index(ans[k]) + 1), str(k + 20), str(CIRC.index(ans[k + 20]) + 1)]
    s0 = s0[:a] + subst_texts(cover, new) + s0[b:]
    # 둘째 구역
    setup = tpl.setup.replace("심화 전국 3회", f"심화 전국 {rnd}회")
    grid_new = [None] * 8
    for r in range(1, 11):
        for c in range(4):
            n = r + 10 * c
            grid_new += [str(n), ans[n]]
    body = [setup, tpl.ans_head, subst_texts(tpl.ans_grid, grid_new), tpl.sum_head]
    summary = (run / "총평.md").read_text(encoding="utf-8").strip().split("\n")
    body += [p(7, 9, 9, txt(t.strip())) for t in summary if t.strip()]
    for idx, n in enumerate(nums):
        x, s = items[n], slots[n]
        title = x.get("소재") or ""
        title = re.sub(r"\((세트 앞|세트 뒤)\)$", "", title).strip()
        first = idx % 2 == 0
        body.append(p(8, 10, 11, txt(title), pb=1 if idx == 0 else 0, cb=0 if idx == 0 else 1, pid="0"))   # 문항마다 새 단(03회는 쪽ㆍ단을 번갈아 — 넘치면 빈 단이 생겨 바꿈)
        typ = 유형of(s, x).replace("·", "ㆍ")
        body.append(subst_texts(tpl.info, [None, x["정답"], None, stars(n, s, blind), None, typ]))
        com = x.get("논평") or ""
        info = tpl.comment
        info = re.sub(r'(<hp:tbl id=")\d+', lambda m: m.group(1) + nid(), info, count=1)
        k = info.rindex("<hp:t>")
        e = info.index("</hp:t>", k)
        info = info[:k] + f"<hp:t>{txt(com)}" + info[e:]
        body.append(info)
        body.append(solution_body(x, s))
    s1 = tpl.s1_head + "".join(body) + tpl.s1_tail
    files = dict(tpl.files)
    files["Contents/section0.xml"] = s0.encode("utf-8")
    files["Contents/section1.xml"] = s1.encode("utf-8")
    files["Preview/PrvText.txt"] = f"심화 전국 {rnd}회 상황판단 해설".encode("utf-8")
    hpf = files["Contents/content.hpf"].decode("utf-8")
    hpf = re.sub(r'(<opf:meta name="creator" content="text">)[^<]*', r"\1해안", hpf)
    hpf = re.sub(r'(<opf:meta name="lastsaveby" content="text">)[^<]*', r"\1해안", hpf)
    files["Contents/content.hpf"] = hpf.encode("utf-8")
    with zipfile.ZipFile(out_path, "w") as z:
        for nme in tpl.order:
            z.writestr(zipfile.ZipInfo(nme), files[nme], compress_type=zipfile.ZIP_STORED if nme == "mimetype" else zipfile.ZIP_DEFLATED)
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--template", required=True)
    ap.add_argument("-o", required=True)
    ap.add_argument("--round", default="7")
    a = ap.parse_args()
    print(build(run_dir(a.run), a.template, a.o, a.round))


if __name__ == "__main__":
    main()
