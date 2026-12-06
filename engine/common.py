"""공통 — 경로, 트랙(5급ㆍ7급) 설정, 기출 읽기, 문항 파일 읽고 쓰기, 문항을 글로 펴기.

기출은 저장소에 넣지 않는다. refs/xlsx/gichul.xlsx(프로젝트 파일 PSAT_상황판단_기출통합데이터.xlsx)를
tools/make_refs.py 가 refs/기출.jsonl 로 펴 두고, 모든 도구는 그것을 읽는다.
"""
import json
import re

ENGINE_VERSION = "0.3"
from pathlib import Path

ENG = Path(__file__).resolve().parent
ROOT = ENG.parent
REFS = ROOT / "refs"
RUNS = ROOT / "runs"
CIRC = "①②③④⑤"
TRACKS = ("5급", "7급")


def 글자수(s):
    """기출 데이터의 '지문 글자수'와 같은 셈: 공백ㆍ줄바꿈을 뺀 글자 수."""
    return len(re.sub(r"\s", "", s or ""))


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save_json(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def config(track):
    if track not in TRACKS:
        raise SystemExit(f"트랙은 {TRACKS} 가운데 하나: {track}")
    return load_json(ENG / "config" / f"{track}.json")


# ---------- 기출 ----------
_G = None


def gichul():
    """{문항 ID: 줄} — refs/기출.jsonl(make_refs.py 가 만든 것). 줄마다 '갈래'가 붙어 있다."""
    global _G
    if _G is None:
        p = REFS / "기출.jsonl"
        if not p.exists():
            raise SystemExit("refs/기출.jsonl 이 없다 — START.md 1절: python3 tools/make_refs.py refs/xlsx/gichul.xlsx")
        _G = {}
        with open(p, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                _G[r["문항 ID"]] = r
    return _G


def gid(year, code, n):
    return f"{year}-{code}-{int(n):02d}"


def track_items(track, years=None):
    """그 트랙의 기출(엔진 구분이 같은 것)."""
    out = [r for r in gichul().values() if r["엔진 구분"] == track]
    if years:
        out = [r for r in out if r["학년도"] in years]
    return out


def anchor_of(cfg, year, n):
    """그 해 그 번호의 기출 ID — 트랙의 주 시험 코드(5급 SJ5, 7급 SJ7)."""
    return gid(year, cfg["시험코드"], n)


# ---------- 문항 파일 ----------
def item_path(run, n, sub="draft"):
    return Path(run) / sub / f"{int(n):02d}.json"


def load_item(run, n, sub="draft"):
    p = item_path(run, n, sub)
    return load_json(p) if p.exists() else None


def run_dir(name):
    return RUNS / name


def load_plan(name):
    return load_json(run_dir(name) / "plan.json")


# ---------- 펴기 ----------
def options_list(sel):
    """'① …\\n② …' → ['…', …] (다섯)."""
    if isinstance(sel, list):
        return sel
    parts = re.split(r"(?m)^\s*([①②③④⑤])\s*", sel or "")
    out = {}
    for i in range(1, len(parts) - 1, 2):
        out[parts[i]] = parts[i + 1].strip()
    return [out.get(c, "") for c in CIRC]


def bogi_dict(bogi):
    """'ㄱ. …\\nㄴ. …' → {'ㄱ': '…'}"""
    if isinstance(bogi, dict):
        return bogi
    out = {}
    for m in re.finditer(r"(?m)^\s*([ㄱㄴㄷㄹㅁ])\.\s*(.*?)(?=^\s*[ㄱㄴㄷㄹㅁ]\.|\Z)", bogi or "", re.S):
        out[m.group(1)] = m.group(2).strip()
    return out


def render_item(x, num=None, set_text=None, show_answer=False):
    """문항(우리 초안 또는 기출 줄)을 풀이자가 읽을 글로."""
    n = num if num is not None else x.get("번호")
    lines = []
    if set_text:
        lines += [set_text.strip(), ""]
    lines.append(f"{n}. {x['발문']}")
    if (x.get("지문") or "").strip():
        lines += ["", x["지문"].strip()]
    if x.get("보기"):
        b = x["보기"]
        if isinstance(b, dict):
            b = "\n".join(f"{k}. {v}" for k, v in b.items())
        lines += ["", "<보 기>", b.strip()]
    lines += [""]
    sel = x["선지"]
    if isinstance(sel, list):
        sel = "\n".join(f"{CIRC[i]} {s}" for i, s in enumerate(sel))
    head = (x.get("선지 머리") or "").strip()
    if head:
        first = sel.strip().splitlines()[0] if sel.strip() else ""
        if re.sub(r"\s", "", first) == re.sub(r"\s", "", head):      # 기출 데이터는 선지 글에 머리가 이미 들어 있다(v0.3)
            sel = sel.strip().split("\n", 1)[1] if "\n" in sel.strip() else ""
        lines.append(f"   {head}")
    lines.append(sel.strip())
    if show_answer:
        lines += ["", f"정답: {x['정답']}"]
    return "\n".join(lines) + "\n"


def set_text_of(row, single=False):
    """기출 세트 문항이면 세트 지문. single=True면 한 문항만 내므로 [문 ~] 범위를 뺀다(v0.3)."""
    if row.get("세트 지문"):
        rng = "" if single else f" [문 {row['세트 범위']}]"
        return f"※ 다음 글을 읽고 물음에 답하시오.{rng}\n\n{row['세트 지문']}"
    return None
