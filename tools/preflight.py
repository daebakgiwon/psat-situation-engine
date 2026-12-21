#!/usr/bin/env python3
"""사전 검사 — 문항 파일을 기출 꼴과 집필기준에 대 본다.

python3 tools/preflight.py <회차> [번호 …] [--dir draft]
  번호를 비우면 있는 문항 모두. 줄마다 [고침](고쳐야 함) 또는 [참고].
  ① 꼴 ② 합답 ③ 정오판단과 정답 ④ 법조문 표기 ⑤ 표기ㆍ금지 소재 ⑥ 길이ㆍ세트 균형 ⑦ 모형(정답 확인) ⑧ 회차(정답 분포ㆍ과학ㆍ법령 겹침) ⑨ 해설(유형 포함)
"""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
from common import CIRC, bogi_dict, config, load_json, options_list, run_dir, 글자수  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from lawcmp import diff_lines  # noqa: E402
from types_ import 유형들, 제안 as 유형제안  # noqa: E402

STRICT = {"v": False}   # 엔진 0.3 이상으로 만든 회차면 v0.3 검사를 [고침]으로, 아니면 [참고]로


def lv():
    return "[고침]" if STRICT["v"] else "[참고]"

LAWHEAD = re.compile(r"(?m)^\s*제(○○|□□|△△|◇◇|00|\d+)조(?:의\d+)?(\([^)\n]*\))?")
LAWREF = re.compile(r"제(○○|□□|△△|◇◇|00|\d+)조")
SYM = ("○○", "□□", "△△", "◇◇")


def combo_key(c):
    order = "ㄱㄴㄷㄹㅁ"
    return (len(c), [order.index(x) for x in c])


def parse_combo(s):
    return [x for x in re.findall(r"[ㄱㄴㄷㄹㅁ]", s)]


def check_law(x, out):
    t = x.get("지문") or ""
    heads = list(LAWHEAD.finditer(t))
    if not heads:
        if x.get("갈래") in ("법조", "법적"):
            out.append("④ [고침] 법조문 자리인데 조 머리(제00조(제목))가 없다")
        return
    labs = [h.group(1) for h in heads]
    refs = len(LAWREF.findall(t)) > len(heads)
    kinds = {("기호" if l in SYM else ("00" if l == "00" else "숫자")) for l in labs}
    if "숫자" in kinds:
        out.append("④ [고침] 조 번호에 실제 숫자(제3조)를 썼다 — 제00조 또는 제○○조ㆍ제□□조")
    if refs and kinds != {"기호"}:
        out.append("④ [고침] 조끼리 가리키는데 제00조를 썼다 — 가리키면 제○○조ㆍ제□□조ㆍ제△△조(기출 29/29)")
    if not refs and kinds == {"기호"}:
        out.append("④ [고침] 조끼리 가리키지 않는데 기호(제○○조)를 썼다 — 제00조(기출 53/53)")
    if kinds == {"기호"} and len(set(labs)) != len(labs):
        out.append("④ [고침] 같은 기호를 두 조에 썼다")
    if not all(h.group(2) for h in heads):
        out.append("④ [고침] 제목 없는 조가 있다 — 제00조(제목) [회의록, 2026 전부]")
    if len(heads) > 4:
        out.append(f"④ [참고] 조가 {len(heads)}개 — 기출은 1~4개가 97 %")
    if re.search(r"「[^」]*」", t):
        out.append("④ [고침] 법 이름(「…」)이 지문에 있다 — 지운다(기출 0/82)")
    parts = LAWHEAD.split(t)
    bodies = re.split(r"(?m)^\s*제(?:○○|□□|△△|◇◇|00|\d+)조[^\n]*?(?=①|\s)", t)[1:]
    for i, b in enumerate(bodies, 1):
        hang = re.findall(r"[①②③④⑤⑥⑦⑧⑨⑩]", b)
        if len(hang) == 1:
            out.append(f"④ [고침] {i}번째 조에 항이 하나뿐인데 ①을 붙였다 — 번호를 뗀다 [회의록]")
        ho = re.findall(r"(?m)^\s+(\d+)\.\s", b)
        if ho and len(ho) == 1:
            out.append(f"④ [고침] {i}번째 조에 호가 하나뿐인데 '1.'을 붙였다 — 본문에 녹인다 [회의록]")
    _ = parts


def check_style(x, cfg, out):
    blob = "\n".join(str(x.get(k) or "") for k in ("발문", "지문", "세트지문", "보기", "선지"))
    if re.search(r"\d%", blob):
        out.append("⑤ [고침] '%' 앞을 띄운다 — '20 %'(기출 155/155)")
    if re.search(r"\d(km|kg|ml|mm|cm|m|g|L)\b", blob):
        out.append("⑤ [참고] 단위 앞을 띄운다 — '10 km'")
    if re.search(r"[A-Z가-힣甲乙丙丁戊0-9] ?~ ?[A-Z가-힣甲乙丙丁戊0-9]", blob):
        out.append("⑤ [참고] 범위는 '～'(전각, 앞뒤 띄움) — 'A ～ E'")
    if re.search(r"(?<![가-힣])(갑|병)(은|는|이|과|와)\s", blob) and "甲" not in blob:
        out.append("⑤ [참고] 사람은 甲ㆍ乙ㆍ丙ㆍ丁ㆍ戊로")
    for w in cfg["소재"]["금지낱말"]:
        if w in blob:
            out.append(f"⑤ [고침] 금지 소재 낱말 '{w}' — 각도ㆍ회전ㆍ방위는 배제 [회의록]")
    # 해설 말투(사용자 2026-12-06): 문어체, 판정은 '적절하다/적절하지 않다'
    h = x.get("해설") or {}
    hb = "\n".join([j.get("설명", "") for j in h.get("정오판단") or []] + list(h.get("풀이") or []) + [h.get("빠른길") or ""]
                   + [v for v in (x.get("오답근거") or {}).values() if isinstance(v, str)])
    bad = re.findall(r"옳[다은지았]|틀리|틀린|틀렸|잡는다|잡으면|잡아|가린다|가리는|가리면|가른다|지운다|지우면|지워|걸리면|바로 |면 된다|[가-힣]+(?:거든|잖아)", hb)
    if bad:
        out.append(f"⑨ [고침] 해설 말투 {sorted(set(bad))[:6]} — 문어체로, 판정은 '적절하다/적절하지 않다'(사용자 2026-12-06)")
    bad2 = re.findall(r"잡는다|잡으면|가린다|가리는|가리면|가른다|지운다|지우면", blob)
    if bad2:
        out.append(f"⑤ [고침] 지문ㆍ선지 말투 {sorted(set(bad2))} — AI 말투(사용자 2026-12-06, 5S3 37 '3위를 가리는')")


def run_model(run, n, x):
    p = run / (x.get("모형") or f"모형/{n:02d}.py")
    if not p.exists():
        return None, f"모형 파일 없음({p.relative_to(run)})"
    code = (
        "import json,runpy,sys\n"
        f"m=runpy.run_path({str(p)!r})\n"
        "o={}\n"
        "def J(v):\n"
        "    return sorted(map(str,v)) if isinstance(v,(set,frozenset)) else (list(v) if isinstance(v,tuple) else v)\n"
        "def outs():\n"
        "    r={}\n"
        "    for k in ('답','보기','선지','모든해'):\n"
        "        if k in m and callable(m[k]):\n"
        "            r[k]=J(m[k]())\n"
        "    return r\n"
        "o=outs()\n"
        "if '오답값' in m and callable(m['오답값']):\n"
        "    o['오답값']=m['오답값']()\n"
        "C=m.get('조건')\n"
        "if isinstance(C,dict):\n"
        "    o['끄기']={}\n"
        "    for c in list(C):\n"
        "        old=C[c]; C[c]=False\n"
        "        try:\n"
        "            o['끄기'][c]=outs()\n"
        "        except Exception as e:\n"
        "            o['끄기'][c]={'오류':str(e)[:80]}\n"
        "        C[c]=old\n"
        "print(json.dumps(o,ensure_ascii=False,default=str))\n")
    try:
        r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, cwd=str(run))
    except subprocess.TimeoutExpired:
        return None, "모형이 60초 안에 끝나지 않음"
    if r.returncode:
        return None, "모형 오류: " + r.stderr.strip().splitlines()[-1][:200]
    return json.loads(r.stdout.strip().splitlines()[-1]), None


def norm(v):
    s = str(v).replace(",", "").replace(" ", "")
    return s


def nums_in(s):
    return [float(m.replace(",", "")) for m in re.findall(r"-?\d[\d,]*(?:\.\d+)?", s or "")]


def matches(val, opt):
    """모형의 값이 선지 글과 맞는가."""
    if isinstance(val, (list, tuple)):
        o = norm(opt)
        pos = 0
        for v in val:
            i = o.find(norm(v), pos)
            if i < 0:
                return False
            pos = i + len(norm(v))
        return True
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        ns = nums_in(opt)
        return bool(ns) and abs(ns[0] - float(val)) < 1e-9
    return norm(val) == norm(opt) or norm(val) in norm(opt).split("∣")


def check_model(run, n, x, out):
    need = x.get("갈래") in ("셈", "규칙", "선정", "퀴즈", "세뒤") or (x.get("보기") or "").strip()
    if not need and not x.get("모형"):
        return
    res, err = run_model(run, n, x)
    if err:
        out.append(f"⑦ [고침] {err}")
        return
    ops = options_list(x["선지"])
    ai = CIRC.index(x["정답"]) if x.get("정답") in CIRC else -1
    if "보기" in res:
        tv = {k: bool(v) for k, v in res["보기"].items()}
        want = [k for k, v in tv.items() if v]
        hit = [i for i, o in enumerate(ops) if sorted(parse_combo(o)) == sorted(want)]
        if len(hit) != 1 or hit[0] != ai:
            out.append(f"⑦ [고침] 모형의 보기 진위 {tv} → 참인 보기 {','.join(want) or '없음'}, 맞는 선지 {[CIRC[i] for i in hit]} ≠ 정답 {x.get('정답')}")
        jv = x.get("보기진위") or {}
        if jv and {k: bool(v) for k, v in jv.items()} != tv:
            out.append("⑦ [고침] 문항의 보기진위와 모형의 보기()가 다르다")
    if "선지" in res:
        tv = [bool(v) for v in res["선지"]]
        neg = "않은" in x["발문"] or "아닌" in x["발문"]
        hit = [i for i, v in enumerate(tv) if (not v if neg else v)]
        if hit != [ai]:
            out.append(f"⑦ [고침] 모형의 선지 판정 {tv}({'부정' if neg else '긍정'} 발문) → 정답 후보 {[CIRC[i] for i in hit]} ≠ {x.get('정답')}")
    if "답" in res and ai >= 0:
        v = res["답"]
        hit = [i for i, o in enumerate(ops) if matches(v, o)]
        if hit != [ai]:
            out.append(f"⑦ [고침] 모형의 답 {v!r} → 맞는 선지 {[CIRC[i] for i in hit]} ≠ 정답 {x.get('정답')}")
    if "모든해" in res:
        sols = res["모든해"]
        if "가능한" in x["발문"]:
            hit = [i for i, o in enumerate(ops) if any(matches(s, o) for s in sols)]
            if hit != [ai]:
                out.append(f"⑦ [고침] '가능한' 발문인데 조건을 만족하는 선지가 {[CIRC[i] for i in hit]}(정답 {x.get('정답')}). 해 {len(sols)}개")
        else:
            uniq = {json.dumps(s, ensure_ascii=False, sort_keys=True, default=str) for s in sols}
            if len(uniq) != 1:
                out.append(f"⑦ [고침] 조건을 만족하는 값이 {len(uniq)}가지 — 정답이 하나로 확정되지 않는다: {list(uniq)[:4]}")
    check_ablation(x, res, out)
    check_distractors(x, ops, ai, res, out)
    if not any(k in res for k in ("보기", "선지", "답")):
        out.append("⑦ [고침] 모형에 답()ㆍ보기()ㆍ선지() 가운데 하나가 없다")
    else:
        out.append("⑦ 모형 통과" if not any(l.startswith("⑦ [고침]") for l in out) else "")


def _same(a, b):
    return json.dumps(a, ensure_ascii=False, sort_keys=True, default=str) == json.dumps(b, ensure_ascii=False, sort_keys=True, default=str)


def check_ablation(x, res, out):
    """조건 빼보기(v0.3): 모형의 조건 = {이름: True, …}을 하나씩 False로 돌려 답이 바뀌는지 본다.
    바뀌지 않으면 답에 쓰이지 않는 조건 — 빼거나, 일부러 둔 함정이면 문항의 '함정조건'에 {이름: 까닭}으로 적는다."""
    base = {k: res[k] for k in ("답", "보기", "선지", "모든해") if k in res}
    if "끄기" not in res:
        if x.get("갈래") in ("규칙", "선정", "퀴즈", "셈", "세뒤"):
            out.append(f"⑦ {lv()} 모형에 조건 = {{…}} 이 없어 조건 빼보기를 못 한다(v0.3)")
        return
    trap = x.get("함정조건") or {}
    for c, r in res["끄기"].items():
        if "오류" in r:
            continue
        if _same(r, base):
            if c in trap and str(trap[c]).strip():
                continue
            out.append(f"⑦ {lv()} 조건 '{c}'를 꺼도 답이 같다 — 답에 쓰이지 않는 조건. 빼거나, 함정이면 '함정조건'에 까닭을 적는다")


def check_distractors(x, ops, ai, res, out):
    """오답 근거(v0.3): 수치ㆍ짝ㆍ대상 선지는 오답마다 어떤 실수에서 나온 값인지 '오답근거'에 적는다.
    모형에 오답값()이 있으면 그 값이 실제 그 선지와 맞는지 본다."""
    if (x.get("보기") or "").strip() or ai < 0:
        return
    if "답" not in res:
        return
    wv = res.get("오답값") or {}
    why = dict(x.get("오답근거") or {})
    for c, v in wv.items():          # 모형의 오답값()이 설명 글이면 그것도 근거로 친다
        if isinstance(v, str) and not why.get(c):
            why[c] = v
    miss = [CIRC[i] for i in range(len(ops)) if i != ai and not str(why.get(CIRC[i], "")).strip()]
    if miss:
        out.append(f"② {lv()} 오답근거 없음 {''.join(miss)} — 오답마다 어떤 실수(빠뜨린 조건ㆍ잘못 읽은 곳)에서 나오는 값인지 '오답근거'에 적는다(v0.3)")
    for i, o in enumerate(ops):
        if i == ai:
            continue
        w = str(why.get(CIRC[i], "")).strip()
        if not w:
            continue
        elif re.search(r"옆\s*값|이웃|임의|근처|아무|채움", w):
            out.append(f"② {lv()} {CIRC[i]} 오답근거 '{w[:30]}' — 실수에서 나온 값이 아니다. 실수 하나로 나오는 값으로 바꾼다")
    for c, v in wv.items():
        if isinstance(v, str):
            continue
        if c in CIRC and CIRC.index(c) != ai and not matches(v, ops[CIRC.index(c)]):
            out.append(f"⑦ [고침] 모형의 오답값 {c}={v!r}가 선지 {c} '{ops[CIRC.index(c)][:20]}'와 다르다")


def check_steps(x, slot, out):
    """걸음 수(v0.3): '걸음': {'닻': 정수, '우리': 정수} — 정답을 확정하기까지 거치는 판단의 수(조 잇기ㆍ셈ㆍ경우 하나 = 1).
    등급 하는 닻 + 1 이하, 중은 닻 − 1 ～ 닻 + 2, 상은 닻 이상이어야 한다."""
    st = x.get("걸음")
    if not isinstance(st, dict) or not all(isinstance(st.get(k), (int, float)) for k in ("닻", "우리")):
        out.append(f"⑨ {lv()} '걸음': {{'닻': 정수, '우리': 정수}} 없음 — 자유 서술은 셀 수 없다(v0.3)")
        return
    a, o, g = st["닻"], st["우리"], slot.get("등급")
    if g == "하" and o > a + 1:
        out.append(f"⑨ {lv()} 걸음 {o} > 닻 {a} + 1 — 하 자리인데 무겁다(5S2 1번: 체감 3.5, 목표 1.0～2.2)")
    elif g == "상" and o < a:
        out.append(f"⑨ {lv()} 걸음 {o} < 닻 {a} — 상 자리인데 가볍다(5S2 36번: 체감 2.0, 목표 3.3～4.6)")
    elif g not in ("하", "상") and not (a - 1 <= o <= a + 2):
        out.append(f"⑨ {lv()} 걸음 {o} — 닻 {a}의 −1～+2 밖(5S2 10번: 체감 4.5)")


def check_law_source(run, n, x, out):
    """조문 원문 대조(v0.3): 법령/NN.txt와 줄마다 대 본다. 허용된 형식 손질(법 이름ㆍ조 기호ㆍ항호 번호ㆍ'「법」 제N조에 따른')
    밖의 차이는 '조문손질': [{'지문': 바꾼 문장, '원문': 원래 문장, '까닭': …}]에 적어야 한다."""
    if x.get("갈래") not in ("법조", "법적"):
        return
    p = run / "법령" / f"{n:02d}.txt"
    if not p.exists():
        out.append(f"④ {lv()} 법령/{n:02d}.txt 없음 — 원문 대조를 못 한다")
        return
    src = p.read_text(encoding="utf-8")
    law = re.split(r"\[상자:<상황>\]|<상황>", x.get("지문") or "")[0]
    allow = [c.get("지문", "") for c in (x.get("조문손질") or []) if isinstance(c, dict)]
    for b in diff_lines(law, src, allow):
        out.append(f"④ {lv()} 원문과 다른 조문: '{b[:60]}…' — 허용된 손질이 아니면 원문대로, 꼭 바꿔야 하면 '조문손질'에 적는다")
    have = set(re.findall(r"(?m)^제(\d+)조", src))
    body = re.sub(r"「[^」]*」\s*제\d+조", "", re.sub(r"(?m)^#.*$", "", src))
    refs = set(re.findall(r"제(\d+)조", body)) - have
    if refs:
        out.append(f"④ [참고] 원문이 가리키는 제{'ㆍ'.join(sorted(refs, key=int))}조가 법령 파일에 없다 — 받아 와서 뜻이 달라지지 않는지 본다(5S2 01: 제5조를 못 받아 조건을 뺌)")


def check_sources(x, out):
    """사실 출처(v0.3): 텍스트ㆍ세트 지문은 출처마다 원문 문장 '인용'을 붙인다(요약 도구의 말은 원문이 아니다).
    언론 기사는 사전ㆍ논문을 찾지 못했을 때만."""
    if x.get("갈래") not in ("텍스트", "세앞"):
        return
    src = x.get("출처") or []
    if not src:
        out.append(f"④ {lv()} 출처 없음")
        return
    for s in src:
        if not s.get("인용"):
            out.append(f"④ {lv()} 출처 '{str(s.get('자료', ''))[:20]}'에 원문 인용 없음 — 지문의 사실마다 원문 문장을 그대로 옮긴다(v0.3)")
        if re.search(r"news|article|asiae|chosun|joongang|donga|hani|khan|yna|newsis|news1", s.get("url", "")):
            out.append(f"④ [참고] 출처 '{str(s.get('자료', ''))[:20]}'가 언론 기사 — 사전ㆍ논문(RISSㆍDBpia)으로 다시 확인")


NAMES = "甲乙丙丁戊己庚辛壬癸"


def order_check(ops, out, ctx=""):
    """선지 차례(v0.3, 사용자 2026-12-06 '오름차순이 어색하지 않으면 오름차순'): 기출 5급 2022~2026에서
    수치 52/62, 甲乙丙 9/9, A～E 5/5, 짝(∣) 11/16이 오름차순. 이름ㆍ기호는 [고침], 짝은 [참고]."""
    s = [o.strip() for o in ops if o]
    if len(s) != 5:
        return
    if all(o[0] in NAMES and len(o) <= 6 for o in s):
        v = [NAMES.index(o[0]) for o in s]
        if v != sorted(v):
            out.append("② [고침] 이름 선지는 甲乙丙丁戊 차례(기출 9/9)")
    elif all(re.fullmatch(r"[A-Z](\s*,\s*[A-Z])*", o) for o in s):
        v = [o.replace(" ", "") for o in s]
        if v != sorted(v, key=lambda t: (t.count(","), t)) and v != sorted(v):
            out.append("② [고침] 기호 선지는 A～E 차례(기출 5/5)")
    elif not any(re.match(r"^[ㄱㄴㄷㄹ](,|$)", o) for o in s) and not all(len(o) <= 12 for o in s):
        L = [len(re.sub(r"\s", "", o)) for o in s]
        inv = sum(1 for i in range(5) for j in range(i + 1, 5) if L[i] > L[j])
        if inv > 2:
            out.append(f"② {lv()} 글 선지 길이 {L} — 짧은 것부터 놓는다(기출 역전 평균 2.6, 우리 {inv}). "
                       "python3 tools/reorder.py <회차>가 정답 자리까지 옮겨 맞춘다(분포는 config 번호별_범위 안)")
        if not re.search(f"[{''.join(NAMES)}]", ctx or ""):
            seq = []
            for ch in re.findall(f"[{''.join(NAMES)}]", " ".join(s)):
                if ch not in seq:
                    seq.append(ch)
            if seq and "".join(seq) != "".join(NAMES)[:len(seq)]:
                out.append(f"② {lv()} 선지 속 사람 이름이 {''.join(seq)} 차례 — 처음 나오는 차례대로 甲乙丙…(기출 5급 2020～2026 14/14). tools/reorder.py가 고친다")
    elif all("∣" in o for o in s):
        v = [tuple(nums_in(o)[:2]) for o in s]
        if all(len(t) == 2 for t in v) and v != sorted(v):
            out.append("② [참고] 짝 선지가 오름차순이 아니다 — 왼쪽 값, 같으면 오른쪽 값 차례로(기출 11/16)")


def creative_check(n, cfg, x, out):
    """창의성(집필기준 2-3, 사용자 2026-12-06): 1순위 자리는 이름난 퍼즐 틀을 쓰지 않고 '착상'을 적는다."""
    cr = cfg.get("창의") or {}
    first = n in (cr.get("1순위") or [])
    txt = " ".join(str(x.get(k) or "") for k in ("소재", "틀", "지문", "발문"))
    hit = [w for w in cr.get("이름난_퍼즐") or [] if w in txt]
    twist = (x.get("설계메모") or {}).get("비틂") or []
    if isinstance(twist, str):
        twist = [t for t in re.split(r"[;\n]", twist) if t.strip()]
    if hit and len(twist) < 2:
        out.append(f"⑤ {lv() if first else '[참고]'} 이름난 퍼즐({', '.join(hit)})을 비틂 없이 씀 — 설계메모 '비틂'에 둘 이상"
                   "(묻는 것 바꾸기ㆍ규칙 하나 비틀기ㆍ결과에서 거꾸로ㆍ생활 말로 옮기기ㆍ선지 꼴 바꾸기, 기출 12/48이 이렇게 씀)")
    if first and not str((x.get("설계메모") or {}).get("착상") or "").strip():
        out.append(f"⑤ {lv()} 설계메모 '착상' 없음 — 이 문항에서만 쓰는 열쇠를 한 문장으로(닻의 열쇠를 이름만 바꾼 것이면 다시 짠다)")


def check_type(slot, x, out):
    """⑨ 문항 유형(해설지 기입, 2026-12-21 공지). '유형'은 다섯 이름 가운데 하나. 비우면 report 가 갈래로 낸다."""
    t = x.get("유형")
    sug = 유형제안(x.get("갈래") or slot["갈래"], x)
    if not t:
        out.append(f"⑨ [참고] '유형' 없음 — 해설지 유형은 갈래ㆍ글로 낸 '{sug}'. 다르면 적는다")
    elif t not in 유형들:
        out.append(f"⑨ [고침] 유형 '{t}'는 공지의 다섯 이름이 아니다: {' / '.join(유형들)}")
    elif t != sug:
        out.append(f"⑨ [참고] 유형 '{t}' — 갈래ㆍ글로 낸 값은 '{sug}'. 의도한 것이면 둔다")


def check_item(run, plan_slot, cfg, x):
    out = []
    n = plan_slot["번호"]
    for k in ("발문", "선지", "정답", "해설"):
        if not x.get(k):
            out.append(f"① [고침] '{k}' 없음")
    ops = options_list(x.get("선지") or "")
    if sum(1 for o in ops if o) != 5:
        out.append("① [고침] 선지가 다섯이 아니다(① ～ ⑤ 줄마다 하나)")
    if x.get("정답") != plan_slot["정답"]:
        out.append(f"① [고침] 정답 {x.get('정답')} ≠ 자리표의 정답 {plan_slot['정답']}")
    if plan_slot["응답 형식"].startswith("수치"):
        ns = [nums_in(o)[0] if nums_in(o) else None for o in ops]
        if None not in ns and ns != sorted(ns):
            out.append("② [고침] 수치 선지는 오름차순(기출 87/89)")
    creative_check(n, cfg, x, out)
    order_check(ops, out, " ".join(x.get(k) or "" for k in ("지문", "발문", "보기", "세트지문")))
    if (x.get("보기") or "").strip():
        b = bogi_dict(x["보기"])
        if list(b) not in (list("ㄱㄴㄷ"), list("ㄱㄴㄷㄹ")):
            out.append(f"② [고침] 보기 이름이 ㄱㄴㄷ(ㄹ) 차례가 아니다: {list(b)}")
        combos = [parse_combo(o) for o in ops]
        if any(not c for c in combos) and plan_slot["응답 형식"].startswith("합답"):
            out.append("② [고침] 합답 선지가 'ㄱ, ㄴ' 꼴이 아니다")
        elif combos and all(combos):
            if combos != sorted(combos, key=combo_key):
                out.append("② [고침] 합답 선지 차례 — 개수, 그다음 ㄱㄴㄷ 차례(기출 2022~2026 예외 0)")
            if len({tuple(c) for c in combos}) != 5:
                out.append("② [고침] 같은 조합 선지가 둘")
            jv = x.get("보기진위")
            if not jv:
                out.append("② [고침] 보기진위 없음")
            else:
                want = sorted(k for k, v in jv.items() if v)
                hit = [i for i, c in enumerate(combos) if sorted(c) == want]
                if len(hit) != 1 or CIRC[hit[0]] != x.get("정답"):
                    out.append(f"② [고침] 보기진위로 맞는 선지 {[CIRC[i] for i in hit]} ≠ 정답 {x.get('정답')}")
    pj = (x.get("해설") or {}).get("정오판단") or []
    if pj:
        marks = [p.get("판정") for p in pj]
        if not (x.get("보기") or "").strip() and len(pj) == 5:
            neg = "않은" in x["발문"] or "아닌" in x["발문"]
            hit = [i for i, m in enumerate(marks) if m == ("×" if neg else "○")]
            if hit != [CIRC.index(x["정답"])] if x.get("정답") in CIRC else True:
                out.append(f"③ [고침] 정오판단 {marks}이 정답 {x.get('정답')}과 맞지 않는다")
        for i, p in enumerate(pj):
            if not (p.get("근거위치") or "").strip():
                out.append(f"⑨ [고침] 정오판단 {i + 1}번째에 근거위치 없음")
    elif plan_slot["응답 형식"].startswith(("진술", "합답")):
        out.append("⑨ [고침] 해설 정오판단 없음")
    if x.get("갈래") in ("규칙", "선정", "퀴즈", "셈", "세뒤") and not (x.get("해설") or {}).get("풀이"):
        out.append("⑨ [고침] 해설 풀이(걸음) 없음")
    if x.get("갈래") in ("법조", "법적") or LAWHEAD.search(x.get("지문") or ""):
        check_law(x, out)
        if not x.get("출처"):
            out.append("④ [고침] 법조문 출처(법령ㆍ조ㆍ주소) 없음")
    check_style(x, cfg, out)
    check_steps(x, plan_slot, out)
    check_type(plan_slot, x, out)
    check_law_source(run, n, x, out)
    check_sources(x, out)
    L = 글자수(x.get("지문"))
    lo, hi = plan_slot["길이"]["목표"]
    if hi and L < lo:
        out.append(f"⑥ [고침] 지문 {L}자가 목표보다 짧다 — 목표 {lo}~{hi}자(닻 {plan_slot['길이']['닻']}자, 공백 뺀 수). 5S1에서 짧은 지문이 쉬운 문항으로 이어짐")
    elif hi and L > hi:
        out.append(f"⑥ [참고] 지문 {L}자 — 목표 {lo}~{hi}자(닻 {plan_slot['길이']['닻']}자, 공백 뺀 수)")
    if plan_slot["길이"].get("세트지문_목표") and x.get("세트지문"):
        a, b = plan_slot["길이"]["세트지문_목표"]
        Ls = 글자수(x["세트지문"])
        if not (a <= Ls <= b):
            out.append(f"⑥ [참고] 세트 지문 {Ls}자 — 목표 {a}~{b}자")
    check_model(run, n, x, out)
    return [l for l in out if l]


def round_checks(run, plan, cfg, items):
    out = []
    # 이미 제출한 회차와 소재 겹침(사용자 2026-12-07): 같은 조문은 [고침], 낱말은 [참고]
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
        import submitted
        for n in sorted(items):
            for lvl, msg in submitted.check(items[n]):
                out.append(f"⑧ {lvl} {n}번 제출 회차 겹침 — {msg}")
    except ImportError:
        pass
    got = Counter(x.get("정답") for x in items.values())
    if len(items) == plan["문항수"]:
        want = Counter(s["정답"] for s in plan["자리"])
        if got != want:
            out.append(f"⑧ [고침] 정답 분포 {dict(got)} ≠ 자리표 {dict(want)}")
    if len(items) == plan["문항수"]:
        lo, hi = cfg["정답"].get("번호별_범위", [cfg["정답"]["번호별"] - 2, cfg["정답"]["번호별"] + 2])
        bad = [f"{k} {got[k]}개" for k in "①②③④⑤" if not lo <= got[k] <= hi]
        if bad:
            out.append(f"⑧ {lv()} 정답 개수 {', '.join(bad)} — 번호마다 {lo}～{hi}개(기출)")
        seq = [items[n].get("정답") for n in sorted(items)]
        r, worst = 1, 1
        for i in range(1, len(seq)):
            r = r + 1 if seq[i] == seq[i - 1] else 1
            worst = max(worst, r)
        if worst > cfg["정답"]["연속_상한"]:
            out.append(f"⑧ {lv()} 같은 정답 번호가 {worst}번 잇달아 나온다 — 상한 {cfg['정답']['연속_상한']}")
    if len(items) == plan["문항수"] and (cfg.get("창의") or {}).get("법_상황_하한"):
        law = [s["번호"] for s in plan["자리"] if s["갈래"] in ("법조", "법적", "법글")]
        box = [n for n in law if n in items and ("<상황>" in (items[n].get("발문") or "") or "[상자:<상황>]" in (items[n].get("지문") or ""))]
        need = cfg["창의"]["법_상황_하한"]
        if len(box) < need:
            out.append(f"⑧ {lv()} 법 자리 <상황> 박스 {len(box)}개 {box} — {need}개 이상(기출 5급 2024ㆍ2025 둘, 2026 셋). 조문은 그대로 두고 <상황>을 새로 짠다(집필기준 2-3)")
    tg = (cfg.get("소재") or {}).get("텍스트_고루")
    if tg and len(items) == plan["문항수"]:
        ts = [n for n in tg["자리"] if n in items]
        old_era = [n for n in ts if any(w in (items[n].get("지문") or "") + (items[n].get("세트지문") or "") + (items[n].get("소재") or "")
                                       for w in tg["옛시대_낱말"])]
        if len(old_era) > tg["옛시대_상한"]:
            out.append(f"⑧ [고침] 텍스트ㆍ세트 자리 {ts} 가운데 옛 시대(조선 등) 소재가 {old_era} — {tg['옛시대_상한']}개까지(기출 5급 2022～2026 20개 중 0～1, 사용자 2026-12-06)")
        kinds = {items[n].get("분야") for n in ts}
        if len(kinds) < tg["분야_가짓수_하한"]:
            out.append(f"⑧ [고침] 텍스트ㆍ세트 자리 분야가 {sorted(k or '?' for k in kinds)}뿐 — {tg['분야_가짓수_하한']}가지 이상(경제ㆍ행정ㆍ생활ㆍ환경ㆍ기술 등, 기출은 경제ㆍ행정 제도가 가장 많다)")
    sci = [n for n, x in items.items() if x.get("분야") == "과학"]
    if len(sci) > cfg["소재"]["과학_상한"]:
        out.append(f"⑧ [고침] 과학 소재 {len(sci)}개 {sci} — 상한 {cfg['소재']['과학_상한']} [회의록]")
    laws = Counter()
    for n, x in items.items():
        for s in x.get("출처") or []:
            m = re.match(r"\s*([^\s,(]+법)", s.get("자료", ""))
            if m and x.get("갈래") in ("법조", "법적"):
                laws[m.group(1)] += 1
    for k, v in laws.items():
        if v > 1:
            out.append(f"⑧ [고침] 같은 법령 '{k}'을 {v}번 씀")
    sets = plan.get("세트") or []
    if len(sets) == 2 and all(all(n in items for n in s) for s in sets):
        tot = [글자수(items[s[0]].get("세트지문")) + 글자수(items[s[1]].get("지문")) for s in sets]
        r = max(tot) / max(1, min(tot))
        if r < 1.1:
            out.append(f"⑥ [참고] 두 세트 길이 {tot} — 한쪽이 길면 다른 쪽을 짧게 [회의록](기출 2024ㆍ2026 1.15ㆍ1.45)")
    if len(items) == plan["문항수"]:
        ours = sum(글자수(x.get("지문")) + 글자수(x.get("세트지문")) for x in items.values())
        anc = sum((s["길이"]["닻"] or 0) + (s["길이"].get("세트지문_닻") or 0 if s.get("세트") and s["번호"] == s["세트"][0] else 0) for s in plan["자리"])
        if anc and ours < anc * 0.92:
            out.append(f"⑥ [고침] 회차 지문 합 {ours}자 — 닻 합 {anc}자의 {ours / anc:.0%}. 92 % 아래면 회차 전체가 얕아진다")
    fr = Counter(x.get("틀") for x in items.values() if x.get("틀"))
    for k, v in fr.items():
        if v > 3:
            out.append(f"⑧ [고침] 같은 틀 '{k}' {v}문항 — 상한 3 (5S1: 요금ㆍ포인트 셈 6문항)")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("nums", nargs="*", type=int)
    ap.add_argument("--dir", default="draft")
    a = ap.parse_args()
    run = run_dir(a.run)
    plan = load_json(run / "plan.json")
    STRICT["v"] = str(plan.get("엔진", "0.2")) >= "0.3"
    cfg = config(plan["트랙"])
    slots = {s["번호"]: s for s in plan["자리"]}
    items = {}
    for p in sorted((run / a.dir).glob("[0-9][0-9].json")):
        items[int(p.stem)] = load_json(p)
    nums = a.nums or sorted(items)
    nfix = 0
    for n in nums:
        if n not in items:
            print(f"{n:02d}  (문항 없음)")
            continue
        x = items[n]
        x.setdefault("갈래", slots[n]["갈래"])
        lines = check_item(run, slots[n], cfg, x)
        fix = [l for l in lines if "[고침]" in l]
        nfix += len(fix)
        print(f"{n:02d} {slots[n]['갈래']} — " + ("통과" if not fix else f"고침 {len(fix)}"))
        for l in lines:
            print("   " + l)
    rc = round_checks(run, plan, cfg, items)
    if rc:
        print("회차")
        for l in rc:
            print("   " + l)
        nfix += sum("[고침]" in l for l in rc)
    print(f"— [고침] {nfix}")
    sys.exit(1 if nfix else 0)


if __name__ == "__main__":
    main()
