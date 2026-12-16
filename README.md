# 발표 슬라이드 — 이 옷, 얼마일까요?

7장 / **180초**. 웹 슬라이드(세로 스크롤)로 제출한다.

## 파일
| 파일 | 역할 |
|---|---|
| `index.html` | 슬라이드 7장 |
| `styles.css` | `DESIGN.md` → "발표 슬라이드 — 다크 에디토리얼" 토큰 |
| `figures/` | 발표 전용으로 다시 그린 차트 |
| `images/` | 실험 자극 이미지 A/B |
| `tools/` | 차트 생성 스크립트 |
| `deploy.sh` | GitHub Pages 배포 |

## 발표 전용 차트를 따로 만든 이유

`02_content/figures/` 의 그림은 **분석용**이라 한 장에 여러 패널이 들어 있다.
26~30초 안에 읽혀야 하는 발표에서는 작아서 보이지 않는다.
그래서 슬라이드에서 말하려는 **한 가지만** 크게 그린 버전을 따로 만들었다.

```bash
.venv/bin/python 03_deck/slides/tools/make_slide_figures_rq1.py   # 티셔츠 18.12배
.venv/bin/python 03_deck/slides/tools/make_slide_figures_ci.py    # 신뢰구간
```

**수치는 노트북 결과와 일치한다.**
- `rq1` 차트: `data/clean/market_clean.parquet` 에서 노트북과 같은 방식으로 재계산
- `ci` 차트: `_key_numbers/04_experiment.json` 의 값을 **그대로 읽어 쓴다**
  (부트스트랩을 다시 돌리면 난수 소비 순서가 달라 노트북과 미세하게 어긋난다)

## 구성

전체 구성·발화 스크립트·버린 수치와 그 이유는 **`../README.md`** 참조.

## 배포

```bash
./deploy.sh
```

## 리허설 체크리스트
- [ ] 실제 소요 시간 측정 → `04_feedback/` 에 기록 (180초 초과 시 4번을 20초로)
- [ ] 프로젝터에서 `--deck-ink-muted`(#9a9a9e) 캡션이 보이는가
- [ ] 차트 흰 카드가 화면에서 너무 밝지 않은가
- [ ] 폰에서 세로로 읽히는가 (동료 37명이 각자 기기로 본다)
