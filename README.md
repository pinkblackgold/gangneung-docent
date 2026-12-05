# 강릉 옛이야기 도슨트

어린이가 강릉 옛이야기를 질문하며 배우는 대화형 도슨트(문화 안내자) AI입니다.
질문하면 옛 기록에서 근거를 찾아 **쉬운 말로 답하고, 어디에 나오는지 출처를 함께 보여 줍니다.**
근거를 찾지 못하면 지어내지 않고 "자료에서 확인하지 못했어요"라고 답합니다.

강원 마이 AI 랩 프로젝트(강릉 거점, 강릉랩스) 과제로 개발했습니다.

| 웹 버전 (휴대폰) | 코랩 시연 화면 (Gradio) |
|---|---|
| <img src="docs/screenshot_web_mobile.png" width="260"> | <img src="docs/screenshot_colab.png" width="480"> |

## 바로 해 보기

- **코랩 노트북:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/pinkblackgold/gangneung-docent/blob/main/notebooks/yeonhwa_docent_demo.ipynb)
  런타임 유형을 T4 GPU로 바꾼 뒤 **모두 실행**을 누르면 마지막 셀에 시연 화면이 나와요.
- **웹 버전:** `app/web/index.html` 파일을 내려받아 브라우저로 열면 돼요. 인터넷 연결이나 설치가 필요 없어요.

## 첫 이야기: 무월랑과 연화부인

강릉 남대천의 연화부인이 금빛 잉어에게 편지를 맡겨 무월랑에게 마음을 전했다는 이야기입니다.
『고려사』, 허균의 〈별연사고적기〉, 『삼국사기』 등 옛 기록과, 팀이 어린이 눈높이로 다시 쓴 동화를 지식베이스로 만들었습니다. 자료 목록은 [knowledge-base/SOURCES.md](knowledge-base/SOURCES.md)에 있습니다.

## 어떻게 작동하나요

```
질문
 → ① 검색: TF-IDF(글자 조각 2~3개) + 코사인 유사도로 가까운 글 2개 찾기
 → ② 점수가 기준(0.18)보다 낮으면 보류
 → ③ 질문이 묻는 정보(나이·이름·가사·색·날짜)가 근거에 없으면 보류
 → ④ Qwen2.5(1.5B, 코랩 안에서 실행)가 근거만 보고 답 생성
 → ⑤ 인용 구절·숫자가 근거에 실제로 있는지 확인, 아니면 보류
 → 답 + 출처 표시
```

- 외부 AI API를 쓰지 않습니다. 모델은 코랩 안에서 직접 돌아갑니다.
- 모델 답이 형식에 맞지 않으면 검색된 요약 글로 답합니다.
- 웹 버전은 모델 없이 ①~③과 검색 요약 답변만 브라우저에서 실행합니다.

## 결과 (v1.0)

평가 질문 20개(근거 있는 15개 + 근거 없는 5개)에서 **판정조건 준수율 20/20 (95% 신뢰구간 하한 83.9%)**.
근거 있는 질문 15/15에 답하고, 근거 없는 질문 5/5를 보류했습니다.

- 숫자는 모두 [eval/results_v1.0.json](eval/results_v1.0.json)에서 가져왔고, 질문별 판정도 그 파일에 있습니다.
- 실험 과정과 한계: [docs/results.md](docs/results.md) · 모델 정보와 라이선스: [docs/model_card.md](docs/model_card.md) · 버전: [CHANGELOG.md](CHANGELOG.md)

## 결과 다시 만들기

```bash
pip install -r requirements.txt     # 시험한 버전으로 고정
python eval/run_eval.py             # → eval/results_v1.0.json (노트북 코드를 그대로 실행)
node tests/test_web.js              # 웹 버전 점검
```

답변 모델까지 돌리려면 `requirements-llm.txt`를 설치하거나 코랩 노트북을 쓰세요. 노트북은 시드 42로 고정되어 있고, 쓴 패키지 버전을 출력합니다.

## 폴더 구조

| 위치 | 내용 |
|---|---|
| `notebooks/yeonhwa_docent_demo.ipynb` | 최종 시연 노트북: 검색 실험, 답변 생성, 안전장치, 평가, Gradio 화면 |
| `notebooks/hit2_eval.ipynb` | 검색 성능(Hit@2) 평가 노트북 |
| `knowledge-base/processed/yeonhwa_kb_v2.json` | 지식베이스: 출처, 근거 문장(E), 요약 청크(C), 동화 장면(D) |
| `knowledge-base/SOURCES.md` | 자료 목록과 이용 원칙 |
| `prompts/system-prompt.md` | 도슨트 시스템 프롬프트와 판정 규칙 |
| `tests/yeonhwa_eval_v2.csv` | 평가 질문 20개와 기대 답·근거 |
| `eval/run_eval.py`, `eval/results_v1.0.json` | 평가 실행 스크립트와 결과 파일 (보고서 숫자의 근거) |
| `tests/test_web.js` | 웹 버전 자동 점검 (`node tests/test_web.js`) |
| `app/web/index.html` | 휴대폰용 웹 버전 (파일 하나로 작동) |
| `app/web/src/`, `app/web/build.py` | 웹 버전 원본 코드. 지식베이스가 바뀌면 `python app/web/build.py`로 다시 만들기 |
| `docs/` | 실험 결과, 모델 카드, 화면 캡처 |
| `requirements.txt`, `requirements-llm.txt` | 패키지 버전 (검색·평가용 / 답변 모델용) |
| `CHANGELOG.md` | 데이터·프롬프트·평가 결과의 버전 기록 |

## 지식베이스 구조

```
요약 청크 C01~C14 ─┐
동화 장면 D01~D04 ─┼─ 검색 대상
                   └→ 근거 문장 E01~E16 → 출처 SRC01~SRC06
```

답할 때는 요약 청크로 찾고, 출처는 그 청크에 연결된 근거 문장(E)의 원래 기록으로 보여 줍니다.

## 팀

- 이상수 (팀장): 요구사항·일정 관리, RAG 구현, 화면, 저장소 관리
- 심은미 (팀원): 자료 조사, 출처·이용 조건 확인, 어린이 문장 감수·테스트
- 멘토: 장원중 교수 (가톨릭관동대학교)

## 자료 이용 원칙

- 공개 자료만 쓰고, 자료마다 제공 기관·항목 번호·이용조건을 기록합니다([SOURCES.md](knowledge-base/SOURCES.md)). 권리가 확인되지 않은 현대 글은 싣지 않고 주소만 남깁니다.
- 옛 기록은 짧게 인용하고, 설명은 팀이 직접 쓴 문장으로 합니다.
- 확인된 사실과 이해를 돕기 위해 꾸민 이야기를 구분해 표시합니다.
