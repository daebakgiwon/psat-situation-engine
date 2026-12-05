#!/usr/bin/env python3
"""집필 패킷 — 자리마다 runs/<회차>/packets/NN.md (기출 원문이 들어 있어 커밋하지 않는다).

python3 engine/packet.py 5S1          # 소재 전: 자리 명세 + 닻 원문 + 다른 짜임
python3 engine/packet.py 5S1          # 소재.json 과 컨펌.json 이 있으면 소재도 넣는다(소재.json 만 있으면 멈춘다)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import gichul, load_json, render_item, run_dir, set_text_of  # noqa: E402

GUIDE = {
    "법조": "집필기준 4절 + 법조문.md 전부(조문형 — 말장난 오답 여섯 가지)",
    "법적": "집필기준 4절 + 법조문.md 전부(상황형 — 甲ㆍ乙 사례ㆍ<상황>)",
    "법글": "법조문.md 3절 '법글' + 집필기준 4절 텍스트",
    "텍스트": "집필기준 4절 '텍스트' — 정답이 그냥 나오는 수준",
    "셈": "집필기준 4절 '셈' — 초등 수준 미지수ㆍ부등식, 150자 안팎",
    "규칙": "집필기준 4절 '규칙'",
    "선정": "집필기준 4절 '선정' — 겉속판ㆍGIS",
    "퀴즈": "집필기준 4절 '퀴즈' — 모형의 모든해()로 유일성",
    "세앞": "집필기준 4절 '세트' — 앞은 일치",
    "세뒤": "집필기준 4절 '세트' — 뒤는 짧은 <상황> 적용",
}


def block(x, title):
    return [f"### {title} — {x['문항 ID']} (갈래 {x['갈래']}, 정답 {x['정답']})", "", "```",
            render_item(x, num=x["번호"], set_text=set_text_of(x)).rstrip(), "```", ""]


def main():
    name = sys.argv[1]
    run = run_dir(name)
    plan = load_json(run / "plan.json")
    G = gichul()
    topics = load_json(run / "소재.json") if (run / "소재.json").exists() else None
    if topics is not None and not (run / "컨펌.json").exists():
        raise SystemExit("소재.json 은 있는데 컨펌.json 이 없다 — python3 engine/confirm.py 로 설계안을 보이고 컨펌을 받는다")
    (run / "packets").mkdir(exist_ok=True)
    for s in plan["자리"]:
        n = s["번호"]
        x = G[s["닻"]]
        L = [f"# {plan['시험']} — {n}번 집필 패킷 ({plan['트랙']})", "",
             "## 자리 명세", "",
             "| 항목 | 값 |", "|---|---|",
             f"| 갈래 | {s['갈래']} ({s['구분']} 자리) — {s['요약']} |",
             f"| 발문(닻) | {s['발문']} |",
             f"| 응답 형식 | {s['응답 형식']} |",
             f"| 배점ㆍ등급 | {s['배점']}점 · {s['등급']} (체감 목표 {s['체감목표'][0]}~{s['체감목표'][1]}) |",
             f"| 정답 번호 | **{s['정답']}** (바꾸지 않는다) |",
             f"| 지문 길이 | {s['길이']['목표'][0]}~{s['길이']['목표'][1]}자 (닻 {s['길이']['닻']}자) |"]
        if s["길이"].get("세트지문_목표"):
            L.append(f"| 세트 지문 길이 | {s['길이']['세트지문_목표'][0]}~{s['길이']['세트지문_목표'][1]}자 (닻 {s['길이']['세트지문_닻']}자) |")
        if s.get("세트"):
            L.append(f"| 세트 | {s['세트'][0]}ㆍ{s['세트'][1]}번이 한 지문 |")
        L.append(f"| 읽을 기준 | {GUIDE.get(s['갈래'], '집필기준')} |")
        if s.get("자리지시"):
            L.append(f"| 자리 지시 | {s['자리지시']} |")
        L += ["", "닻에서 가져오는 것: 발문ㆍ응답 형식ㆍ길이ㆍ걸음 수ㆍ함정의 종류ㆍ난도. 가져오지 않는 것: 소재ㆍ수치ㆍ풀이 열쇠ㆍ문장.", ""]
        if topics and str(n) in topics:
            t = topics[str(n)]
            L += ["## 소재 (컨펌됨)", ""] + [f"- {k}: {v}" for k, v in t.items()] + [""]
        L += ["## 닻", ""] + block(x, "닻")
        if s.get("세트") and n == s["세트"][1]:
            pass
        for i, oid in enumerate(s.get("둘째닻") or []):
            if oid in G:
                L += block(G[oid], f"다른 짜임 {i + 1}")
        L += ["## 내는 곳", "",
              f"- 문항: `runs/{name}/draft/{n:02d}.json` (집필기준 7절 꼴)",
              f"- 모형: `runs/{name}/모형/{n:02d}.py`" + (" (이 자리는 필수)" if s["갈래"] in ("셈", "규칙", "선정", "퀴즈", "세뒤") or s["응답 형식"].startswith("합답") else " (합답이면 필수)"),
              f"- 검사: `python3 tools/preflight.py {name} {n}`", ""]
        (run / "packets" / f"{n:02d}.md").write_text("\n".join(L), encoding="utf-8")
    print(f"{run}/packets — {len(plan['자리'])}자리" + (" (소재 넣음)" if topics else " (소재 전)"))


if __name__ == "__main__":
    main()
