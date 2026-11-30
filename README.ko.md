[English](README.md) | **한국어**

---

# Robotics Research Skills 🤖📊

로보틱스 연구, 신경망 모델 시각화, 실험 결과 분석을 위한 **Agent Skills** 모음입니다.<br>
**OpenAI Codex**, **Claude Code**, **Google Antigravity**, **Gemini CLI** 등 표준 Agent Skills 규격을 따르는 AI 코딩 에이전트 도구에서 활용할 수 있습니다.

---

## 📦 포함된 스킬 (Skills Included)

### 1. `network-architecture-svg`

* **설명**: 신경망 모델 소스 코드(PyTorch 등)나 모델 명세서를 분석하여 실제 입출력 차원(Shape), 연산 블록, Q/K/V 경로를 유지하는 정밀한 **편집 가능 SVG 구조도**를 생성합니다.

<a href="assets/examples/cnn-attention-classifier.svg"><img src="assets/examples/cnn-attention-classifier.png" alt="검은 Arimo 라벨과 옅은 텐서·모듈 채움, 실제 차원 및 CNN encoder·공간 Attention·분류 head의 소그림 라벨을 사용한 논문형 구조도" width="900"></a>

**CNN–Attention 분류 모델.** [학습되지 않은 예제 PyTorch 모델](skills/network-architecture-svg/scripts/cnn_attention_classifier.py)의 RGB 입력 → CNN encoder → 64차원의 공간 토큰 64개 → 4-head Self-Attention → 평균 풀링·MLP → 10개 클래스 logits 흐름입니다. 텐서 표현은 도식적 축약이며 배치 `B`는 생략했습니다. 이미지를 클릭하면 편집 가능한 SVG를 볼 수 있습니다.

[원문 Figure 비교](skills/network-architecture-svg/references/paper-figures.md)에 ViT·DETR·MAE·ResNet·CLIP·ACT·Diffusion Policy의 실제 그림과 적용 방법을 정리했습니다. [디자인 가이드](skills/network-architecture-svg/references/design-reference.md)는 CNN 부피·다중 해상도·시간 모델·Actor-Critic 분기의 제작 방법을 보완합니다. [그림 생성 코드](skills/network-architecture-svg/scripts/draw_cnn_attention_example.py)로 전체도를 재현할 수 있으며, [예제 구조 안내](skills/network-architecture-svg/references/cnn-attention-example.md)에 실제 차원과 실행 명령을 제공합니다.

* **주요 기능**:
  * CNN 특징 부피(C×H×W), Attention 경로, 다중 해상도, Actor-Critic 분기에 맞춘 디자인 가이드
  * 검은 라벨·외곽선, 옅은 모듈 채움, 축약된 텐서 열과 실제 차원을 사용하는 간결한 논문형 전체도
  * SVG 렌더링, 텍스트 겹침, XML 유효성 자동 검증 스크립트(`check_svg.py`) 내장
  * 결과 다이어그램을 언제든 재현할 수 있는 Python 소스 코드 동시 생성
* **호출 예시**:
  > "`$network-architecture-svg`로 `cnn_attention_classifier.py`를 편집 가능한 SVG로 그려 줘. 실제 논문 Figure를 참고해서 CNN encoder·공간 Attention·분류 head를 900px 폭에서 읽히는 간결한 논문형 전체도 한 장으로 만들어 줘. 실제 텐서 차원을 유지하고 caption은 그림 밖에 둬."

---

### 2. `result-graphs`

* **설명**: 로보틱스 강화학습, 제어 알고리즘 등의 실험 수치, 성공률 비교, 학습 곡선(Learning Curve)을 정제된 논문/보고서용 톤앤매너로 시각화합니다.

| 입력 성공률 표 | 비교 그래프 |
| :---: | :---: |
| <a href="assets/examples/rl-success-rate-input.png"><img src="assets/examples/rl-success-rate-input.png" alt="Task A부터 Task F까지 seed 0과 seed 1의 성공률을 담은 예시 입력표" width="300"></a> | <a href="assets/examples/rl-success-rate-chart.svg"><img src="assets/examples/rl-success-rate-chart.png" alt="동일한 성공률을 seed 0의 회색 막대와 seed 1의 청색 막대로 비교하고 두 seed 모두 성공률이 가장 높은 Task C를 배경 박스로 강조한 그래프" width="500"></a> |

Task A~F의 예시 데이터를 `seed 0`·`seed 1`별 묶음 막대그래프로 변환한 결과입니다. chart-style-handoff의 회색·청색 막대, 큰 남색 제목, 25% 간격 격자를 적용했습니다. 두 seed 모두 성공률이 가장 높은 Task C(92.7%·90.5%)를 옅은 배경 박스와 `최고 성공률` 라벨로 강조했습니다. 각주를 생략해 비워진 하단 공간으로 그래프 영역을 넓혔습니다. 여섯 범주의 수치가 겹치지 않도록 이 예제의 수치 라벨만 22 pt로 지정했습니다. 그래프를 클릭하면 편집 가능한 SVG를 볼 수 있고, [입력 JSON](skills/result-graphs/assets/success_rate_example.json)으로 같은 수치를 재현할 수 있습니다.

* **주요 기능**:
  * 회색(`#A6AFBC`)·청색(`#497FAD`) 그룹 막대와 남색 제목
  * 단순 비교는 강조 없이 표시하고, 선택·추천 요청에서는 기준에 따라 선택한 조건을 옅은 배경 박스로 자동 강조
  * Matplotlib 기반 4096 × 2376 PNG(200 dpi) 및 텍스트 편집 가능 SVG 출력, Noto Sans KR 글꼴·라이선스 동봉
  * 오차 막대, 신뢰 구간, 단위 및 수치 보존 지침 준수
* **호출 예시**:
  > "`$result-graphs`로 이 태스크·seed별 성공률 표를 묶음 막대그래프로 그려 줘. chart-style-handoff의 회색·청색 스타일로 막대 위에 성공률을 표시하고, 두 seed 모두 성공률이 가장 높은 태스크를 찾아 박스로 강조해 줘. 각주는 빼 줘."

---

### 3. `occupancy-place-segmentation`

* **설명**: ROS, Nav2, RTAB-Map 등에서 생성된 2D 점유 격자 지도(Occupancy Map, `.pgm`/`.png`)로부터 위상(Topology) 특징을 추출하여 방, 복도 등 의미론적 공간을 분할합니다.

| 입력 점유 지도 | 공간 분할 오버레이 |
| :---: | :---: |
| <img src="assets/examples/occupancy-map-input.png" alt="벽, 장애물, 자유 공간과 미지 영역이 표시된 원본 점유 지도" width="300"> | <img src="assets/examples/occupancy-map-overlay.png" alt="동일한 지도에서 다섯 공간을 서로 다른 색으로 표시한 분할 오버레이" width="300"> |

제공된 예시에서는 넓은 공유 공간, 상단의 긴 복도, 측면 공간을 다섯 가지 색으로 구분했습니다. 두 이미지의 크기가 같고 벽·장애물·미지 영역의 픽셀은 그대로 유지됩니다. 오버레이는 결과를 눈으로 확인하는 시각화이며, 스킬의 기본 산출물은 `place_id_mask`입니다.

* **주요 기능**:
  * 원본 점유 지도의 픽셀 해상도 및 기하학적 형상 100% 무손실 보존
  * 병목 지점, 문(Doorway), 복도 입구 등 위상학적 경계 기반 분할
  * 공간 식별 마스크(`place_id_mask`) 및 시각적 검토용 오버레이 산출물 생성
* **호출 예시**:
  > "`$occupancy-place-segmentation`으로 이 점유 지도를 의미 있는 공간별로 분할해 줘. 원본 픽셀 좌표를 유지하고, `place_id_mask`와 색상 오버레이를 만들어 줘."

---

## 🚀 설치 및 적용 방법 (Installation)

### 한 줄 설치 (권장)

Node.js **22.20 이상**이 설치돼 있으면 [skills CLI](https://github.com/vercel-labs/skills)로 이 저장소의 스킬을 설치합니다:

```bash
npx skills add leesj24601/robotics-research-skills
```

CLI가 세 스킬을 찾고 에이전트 탐지·선택을 처리합니다. 기본 설치 범위는 현재 프로젝트입니다. 필요한 경우 위 명령 뒤에 옵션을 붙입니다:

| 원하는 설치 방식 | 추가 옵션 |
|---|---|
| 현재 프로젝트 | 기본값; 범위 옵션 추가 없음 |
| 여러 프로젝트에서 사용하는 사용자 전역 | `-g` |
| Codex 지정 | `-a codex` |
| Claude Code 지정 | `-a claude-code` |
| 세 스킬 모두 설치 | `--skill '*'` |

설치 범위와 대상 에이전트 옵션은 함께 사용할 수 있습니다. 다른 에이전트와 추가 옵션은 [CLI 옵션 안내](https://github.com/vercel-labs/skills#options)를 참고합니다.

예시 프롬프트의 `$스킬이름`은 Codex 호출 방식입니다. Claude Code에서는 `/스킬이름`을 입력하거나 작업을 설명하면 에이전트가 스킬을 고릅니다.

CLI가 스킬 폴더와 동봉 리소스를 설치합니다. 실행에 필요한 도구·패키지가 없거나 사용할 수 없으면, 에이전트가 부족한 항목과 설치·복구 방법을 안내하고 멈춥니다. 사용자가 환경을 준비한 뒤 다시 요청하면 됩니다. 에이전트가 의존성을 자동 설치하지 않습니다. 자세한 설정은 스킬별 참고 문서([그래프](skills/result-graphs/references/chart-input.md) · [SVG](skills/network-architecture-svg/references/cnn-attention-example.md))에서 안내합니다.

---

## 📂 저장소 구조 (Repository Structure)

```text
robotics-research-skills/
├── README.md
├── README.ko.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── assets/
│   └── examples/
└── skills/
    ├── network-architecture-svg/
    │   ├── SKILL.md
    │   ├── agents/
    │   ├── scripts/
    │   ├── references/
    │   └── assets/
    ├── result-graphs/
    │   ├── SKILL.md
    │   ├── agents/
    │   ├── scripts/
    │   ├── references/
    │   └── assets/
    └── occupancy-place-segmentation/
        ├── SKILL.md
        └── agents/
```

---

## 📄 라이선스 (License)

이 프로젝트는 [MIT License](LICENSE)에 따라 자유롭게 수정 및 재배포가 가능합니다.
