# 새 세션에서 시작하기 — PSAT 상황판단 출제 엔진 (5급ㆍ7급)

엔진 설명과 운영 순서는 `README.md`, 쓰는 기준은 `engine/지시/집필기준.md`ㆍ`engine/지시/법조문.md`다. 지금은 **v0.1(2026-12-05)** 이다. 언어논리 엔진(`daebakgiwon/psat-verbal-engine`)의 짜임(자리표 → 소재 기획 → 설계안 컨펌 → 패킷 → 집필 → 사전 검사 → 블라인드 → 고침 → 산출물)을 따르고, 상황판단에 맞게 갈래ㆍ검사ㆍ모형(정답 확인 코드)을 새로 짰다. **기준은 2026 기출이다.**

## 1. 받기와 준비 (한 번)

```bash
git clone https://github.com/daebakgiwon/psat-situation-engine.git
cd psat-situation-engine
pip install --break-system-packages -r requirements.txt
```

기출은 저장소에 넣지 않는다. 프로젝트 'PSAT 상황판단'의 파일 `상황판단_기출통합/PSAT_상황판단_기출통합데이터.xlsx`(v4, 31회분 1,084문항)를 받아 `refs/xlsx/gichul.xlsx`로 두고 참고 파일을 만든다.

```bash
mkdir -p refs/xlsx && cp <받은 파일> refs/xlsx/gichul.xlsx
python3 tools/make_refs.py refs/xlsx/gichul.xlsx     # refs/기출.jsonl(문항+갈래), 기출_원문_전체.txt, 갈래.json
python3 tools/calibrate.py                           # 사전 검사 규칙이 기출을 얼마나 거는지(도구가 도는지 확인)
```

## 2. 한 회차 뽑기 — README '한 회차 돌리기'

```bash
python3 engine/plan.py 5S1 --track 5급 --exam "PSAT 상황판단 심화 모의 1회"     # 7급은 --track 7급
```

## 3. 지킬 것

- 이 저장소에 기출 원문(`refs/xlsx/`, `refs/기출*`)과 패킷(`runs/*/packets`), 블라인드 묶음(`runs/*/audit`)을 커밋하지 않는다(`.gitignore`).
- 사전 검사에 규칙을 더하거나 고칠 때는 `python3 tools/calibrate.py`로 기출에 먼저 돌리고, 기출이 자주 걸리는 규칙은 [고침]으로 넣지 않는다.
- 설계안(번호별 갈래ㆍ소재)은 사용자 컨펌을 받은 뒤에만 집필로 간다(`engine/confirm.py`).
