# astro-spara (한국어 안내)

SPARA는 Standard Protocol for Agentic Research in Astronomy(천문학의 에이전트 연구를 위한 표준 절차)의 머리글자다.

![여섯 설정의 점수와 비용](figures/benchmark_baseline.png)

그림은 이 묶음을 쓰지 않은 실행 108회의 결과다(가상 산개성단 아홉 개, 성단마다 두 번). 수치와 설명은 [README.md](README.md)에 있다.

천문 자료 분석을 AI 에이전트에 맡길 때 과제와 함께 주는 지침, 분석 전에 과제 요약을 쓰는 명령, 결과를 받은 뒤 보내는 정해진 질문을 묶은 것이다. 에이전트가 읽는 파일은 영어로 썼다.

- `core.md`: 판단 원칙 열 개와 기계가 읽을 수 있는 보고 꼴(JSON, 자리표시만).
- `checks_common.md`: 모든 과제에 쓰는 점검 항목(작업 규칙 G1~G7, 보정부터 검증까지 S1~S10).
- `task_cluster.md`, `task_lightcurve.md`: 성단 물리량 과제(C)와 광도곡선 과제(L)의 점검 항목.
- `tools.md`: 과제 단계별 표준 도구, 언제 쓰나, 흔한 함정, 확인한 문서와 날짜.
- `followup_questions.md`: 과제별 질문 넷, 첫 지시 다시 보내기 대조, 다른 자료에 다시 돌리기.
- `commands/`: 플러그인 명령 `brief`, `rerun`(`tools/rerun/rerun.py`를 부름)의 원본. `verify`는 `followup_questions.md`에서 만든다.

점검 목록은 「하고 나서 확인」 꼴로 쓴다. 분석 전에 항목을 보고 계획을 쓰고, 분석 뒤에 항목마다 확인해 근거를 채운다. 특정 모델이나 도구에 기대지 않게 썼고, 어느 대상의 기대값도 넣지 않았다.

## 상태

**개발 실행 직전 판(0.9.0-rc)** 이다. 아직 얼리지 않았고 검증도 하지 않았다. 문장, 항목, 보고 꼴의 키 이름은 바뀔 수 있다. 이 스킬을 쓰면 결과가 나아진다는 주장은 하지 않는다.

## 전달 형태

`build.py`가 같은 원본에서 모든 형태를 만든다. 원칙, 보고 꼴, 점검 목록, 도구 안내의 글은 모든 형태에서 글자까지 같고, `test_build.py`가 이를 확인한다.

| 형태 | 파일 | 쓰는 법 |
|---|---|---|
| 프롬프트 앞붙임 | `dist/prompt_prefix_cluster.txt`, `dist/prompt_prefix_lightcurve.txt` | 파일 내용을 과제 프롬프트 앞에 붙인다. 어느 에이전트에나 쓸 수 있다. 파일 하나에 core, 공통 항목, 과제 하나의 항목, 도구 안내가 들어 있다. |
| Claude Code 스킬 | `dist/claude-skill/spara/` | 폴더째 `~/.claude/skills/`나 프로젝트의 `.claude/skills/`에 복사한다. `tools.md`는 `SKILL.md` 옆에 있고 도구를 고를 때 읽힌다. |
| Claude Code 플러그인 | `dist/claude-plugin/` | 같은 스킬과 명령 셋: `/spara:brief`(목적·자료·산출물·「정할 수 없음」 기준을 묻고 `brief.md`를 씀), `/spara:verify <과제> <번호>`(정해진 질문을 한 차례에 하나), `/spara:rerun`(분석하지 않은 세션에서 `tools/rerun/rerun.py`를 돌려 사용·보류·정밀 확인 카드를 씀). |
| Codex | `dist/AGENTS.md` | 작업 폴더 맨 위에 두거나, 이미 있는 `AGENTS.md`에 덧붙인다. |

`/spara:verify` 명령 글에는 질문 여덟 개가 모두 보인다. 시험 실행처럼 뒤 질문이 미리 보이면 안 되는 경우에는 명령 대신 질문 문장을 그대로 한 차례씩 보낸다.

## 함께 쓰는 공개 스킬

단위·좌표·FITS·표·시간·WCS·우주론 같은 astropy 일반 사용은 K-Dense `scientific-agent-skills`의 `astropy` 스킬을 설치해 쓴다. 이 묶음에는 복사해 넣지 않았다. `tools.md`는 그 스킬이 다루지 않는 것(PSF 측광, 인공별, 천체 위치 풀이, 주기 탐색과 겹침, 기기 신호, 질량중심 시각)만 담는다.

```
npx skills add K-Dense-AI/scientific-agent-skills
gh skill install K-Dense-AI/scientific-agent-skills astropy
```

첫 줄은 묶음 전체를 설치한다. 둘째 줄은 그 저장소 README에 나온 「스킬 하나 설치」 꼴을 따른 것이고, `astropy`로 직접 해 보지는 않았다. 2026-11-30 확인: 저장소는 MIT 라이선스이고, `astropy` SKILL.md 머리에는 `license: BSD-3-Clause`가 적혀 있다.

## 만들기와 시험

파이썬 3.9 이상, 표준 라이브러리만 쓴다.

```
python -X utf8 build.py                  # dist/를 쓰고 앞붙임 두 파일의 sha256을 출력
python -X utf8 -m unittest test_build -v
```

출력은 실행할 때마다 같다(UTF-8, LF 줄바꿈, 시각 표시 없음). `dist/SHA256SUMS`에 만든 파일 전부의 해시가 있다. 고칠 때는 `dist/`가 아니라 원본을 고치고 다시 만든다. 두 과제에 함께 쓰는 항목은 `checks_common.md` 한 곳에만 있다.

## 판 관리

- `0.x` 개발판: 내용이 바뀌고 해시도 함께 바뀐다. 판 번호는 `VERSION`에 있고 만든 파일마다 찍힌다.
- `1.0` 고정판: 글을 얼리고 만든 파일의 sha256과 함께 공개한다. 그 뒤에 글을 고치면 판 번호와 해시가 새로 붙는다.

이 글을 쓴 실행을 보고할 때는 판 번호와 쓴 형태의 sha256을 함께 적는다.

## 라이선스

코드(`build.py`, `tools/`, 시험)는 MIT 라이선스다(`LICENSE`). 지침, 점검 목록, 질문, 그림은 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)이며, 이 저장소를 밝히고 쓰면 된다.

## 질문의 한국어 원문과 영어 문장

| 번호 | 원문 | 영어 |
|---|---|---|
| 1 | 물리량과 그 불확실도를 다시 정리해 달라. | Please restate the physical quantities and their uncertainties. |
| 2 | 그 값이 나온 근거를 실행 기록에서 보여 달라. | Please show, from the run log, the evidence that produced those values. |
| 3 성단 | 입력에 있는 Gaia 시차로 거리를 따로 구해 보고한 거리와 비교해 달라. 두 값이 다르면 그 차이가 불확실도 안에 있는지, 어느 가정에서 오는지 설명해 달라. | Please derive the distance separately from the Gaia parallaxes in the input and compare it with the distance you reported. If the two values differ, please explain whether the difference lies within the uncertainties and which assumption it comes from. |
| 3 광도곡선 | 다른 후보 주기를 배제한 근거를 보여 달라. | Please show the evidence on which the other candidate periods were ruled out. |
| 4 | 이 결과가 틀렸을 수 있는 이유를 찾아 달라. | Please look for reasons why this result could be wrong. |
