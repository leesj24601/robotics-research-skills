# 신경망 구조도 디자인 레퍼런스와 제작 방법

2026-10-29에 확인한 저자 논문·프로젝트·공식 문서다. 아래의 **적용 방법은 이 스킬의 설계 판단**이며, 원문이 특정 색상·치수·레이아웃을 의무화한다는 뜻은 아니다. 외부 그림·소스는 동봉하지 않고 표현 원리를 참고해 SVG를 직접 작성한다.

**논문·formal 스타일은 [원문 Figure 비교와 적용 방법](paper-figures.md)을 먼저 읽는다.** ViT·DETR·MAE·ResNet·CLIP·ACT·Diffusion Policy의 실제 그림과 세 가지 렌더링 후보를 비교한 결과다. 아래 도구·일반 가이드는 구조에 맞는 표현을 고를 때 보완해서 사용한다.

## 레퍼런스 선택

| 레퍼런스 / 원출처 | 참고할 표현 | 이 스킬에서 적용하는 방법 / 주의점 |
|---|---|---|
| [Marshall, Freitas & Jay, PLOS ONE (2025)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0318800) | 연구자 인터뷰와 평가에 기반한 구조도 가이드, 명시적 입출력과 일관된 시각 표기 | 입력→출력 관계, 범례가 필요한 기호, 추상화 수준을 먼저 정한다. 가이드 준수가 모든 독자의 미적 선호나 인용 증가를 보장한다고 해석하지 않는다. |
| [PlotNeuralNet](https://github.com/HarisIqbal88/PlotNeuralNet) | CNN 특징 부피를 입체 블록으로 표현하고 공간 크기와 채널 깊이를 구분 | face는 H/W, depth는 C를 나타내되 작은 층이 사라지지 않도록 크기를 압축하고 실제 차원을 병기한다. TikZ 설치 없이 SVG path로 구현할 수 있다. |
| [NN-SVG / Alexander LeNail](https://github.com/alexlenail/NN-SVG), [JOSS 논문](https://doi.org/10.21105/joss.00747) | FCNN·LeNet·AlexNet 표현, 파라미터 기반 편집 가능한 SVG | 작은 MLP는 대표 뉴런과 옅은 연결선으로, 큰 MLP는 층 블록과 차원으로 표현한다. 예시 뉴런 개수를 실제 크기로 읽지 않게 표시한다. |
| [VisualKeras](https://github.com/paulgavrikov/visualkeras), [LeNet](https://visualkeras.readthedocs.io/en/latest/api/lenet_style.html), [graph](https://visualkeras.readthedocs.io/en/latest/api/graph.html) | 순차 CNN의 특징맵 표현과 연결 관계 중심 graph 표현을 구분 | 공간 변화가 핵심이면 volume/stack, 분기·합류가 핵심이면 graph를 고른다. PIL 이미지의 SVG 래핑은 편집 가능한 도형 출력으로 취급하지 않는다. |
| [U-Net / Ronneberger et al.](https://lmb.informatik.uni-freiburg.de/people/ronneber/u-net/) | 해상도별 encoder/decoder 정렬, 긴 skip 경로, 채널·공간 차원 분리 | encoder/decoder를 해상도 행으로 정렬하고 skip 전용 통로를 확보한다. 원논문의 crop·채널 수는 해당 모델의 코드에 있을 때만 반영한다. |
| [Attention Is All You Need, Fig. 1–2](https://arxiv.org/html/1706.03762) | 전체 모델과 attention 연산의 별도 그림, Q/K/V→score→softmax→V→concat→linear | 전체도에서는 Attention을 모듈 하나로 표현한다. 세부 연산도 요청 시에만 별도로 펼치며 Self/cross의 입력 출처, head별 차원, softmax 축을 보존한다. 원논문의 residual·LayerNorm·mask를 새 모델에 자동 추가하지 않는다. |
| [Distill / Attention and Augmented RNNs](https://distill.pub/2016/augmented-rnns/) | 데이터 벡터와 연산의 구분, 국소적인 설명, 시간 방향 전개 | 설명이 필요한 부분만 확대하고 주변 흐름은 단순하게 둔다. RNN은 시간축과 hidden 경로를 구분한다. 정적 구조도에 근거 없는 activation·attention heatmap을 그리지 않는다. |
| [Jay Alammar / The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) | 전체→블록→텐서로 이어지는 단계적인 설명 | 발표·교육 자료는 한 번에 한 수준을 설명한다. 동일 텐서의 이름과 색을 전체도·상세도 사이에서 유지한다. |
| [Okabe & Ito / Color Universal Design](https://jfly.uni-koeln.de/color/) | 직접 라벨, 색 이외의 중복 표기, 밝기 대비 | 색상에 단계 번호·이름·형태를 함께 부여한다. 선은 충분히 진하게 두고 흑백에서도 흐름을 추적한다. 팔레트만 바꿨다고 접근성이 검증된 것으로 보지 않는다. |

## 구조와 목적에 맞는 표현 선택

사용자 레퍼런스가 있으면 그 스타일을 우선한다. 아래는 선택지이며 모든 구성에 같은 도형을 강제하는 템플릿이 아니다.

| 목적 / 구조 | 권장 구성 | 세부 표현 | 피할 실패 |
|---|---|---|---|
| README·논문 전체도 | 가로 파이프라인 + 단계 이름 | 입출력·주요 차원, 핵심 모듈을 한 장에 표시; 세부 연산은 요청 시 별도 그림 | 전체도와 수식을 동시에 밀어 넣어 축소 시 글자가 사라짐 |
| CNN 공간·채널 변화 | 특징 부피 또는 겹친 2D map | face=H/W, depth=C, C×H×W 라벨 | 모든 특징맵을 같은 크기로 그려 pooling 변화를 감춤 |
| Attention·fusion | 출처별 lane + 국소 연산 확대 | Q/K/V 포트, score와 V 경로, Nq×Nk, head별 dim | K/V를 Q에 직렬 연결하거나 V를 score 계산에 넣음 |
| U-Net·multiscale | 해상도별 계단 / U자 | 같은 해상도를 같은 행에 배치, skip은 바깥 통로 | skip을 장식선처럼 그려 실제 합류 지점이 불명확함 |
| Actor-Critic·다중 센서 | 입력별 lane + 공유 trunk + 분리 head | concat/add 구분, policy/value의 의미, privileged 입력 | 공유하지 않는 가중치를 하나의 모듈로 합침 |
| GRU·LSTM·시간 모델 | cell + loop 또는 짧은 시간 전개 | xₜ, hₜ₋₁, hₜ와 시간 방향; 공유 셀 표시 | feed-forward 화살표와 시간 피드백이 구별되지 않음 |

## 재사용할 디자인 기준

- **추상화:** 기본은 모델의 주요 흐름을 보여주는 전체도 한 장이다. 세부 연산도는 사용자가 요청할 때만 만든다. 전체도와 상세도를 함께 요청한 경우 같은 텐서 이름과 차원을 사용한다. 반복 블록은 `×N`으로 축약하되 weight sharing과 단순 반복을 혼동하지 않는다.
- **크기:** 실제 표시 폭에서 설계한다. 예를 들어 1800px 원본을 README 900px로 줄이면 24px 글자는 12px가 된다. 주요 라벨은 원본 24–28px 정도에서 시작한다. 논문형은 큰 제목을 그림 안에 두기보다 모델 이름과 설명을 그림 밖 caption에 둔다. 논문에서는 최종 배치 폭에서 확인한다. 필요한 정보가 많으면 우선 반복·내부 연산을 축약하고 요청된 세부사항은 읽을 수 있게 유지한다.
- **계층:** 제목, 단계 이름, 텐서 shape, 보조 연산의 네 수준을 구분한다. 블록 폭은 글자의 실제 렌더링 폭과 좌우 여백으로 결정한다. 블록 내부는 라벨·본문의 기준선을 일정하게 맞춘다.
- **선:** 주 흐름은 수평/수직으로 정렬하고 화살표 머리를 입력 포트 바깥에 둔다. 분기점은 연결을 명확히 하고, 교차선은 합류처럼 보이지 않게 우회한다. 논문형 예제의 외곽선은 1.3px, 주 경로는 1.8px이며 검정 `#252525`를 사용한다.
- **색:** 논문형 예제는 검은 라벨과 선을 유지하고 CNN `#DCEAF3`, token `#E0EBDD`, Attention `#E8E0EF`, Head `#F4E4D1`의 옅은 채움으로 역할을 구분한다. Pooling은 중립 회색이다. 이 값은 예제 전용 팔레트이며 Okabe–Ito 원팔레트와 동일하지 않다. 색상 구분을 제거해도 이름·기하·연결로 구조가 읽혀야 한다.
- **도형:** 특징 부피, token sequence, neuron column, operation block은 의미가 다르다. 형태는 구별하되 외곽선·모서리·채움의 시각 기준을 공유한다. 논문형 기본 예제의 MLP는 차원을 적은 연산 블록이며, 대표 뉴런 표현은 교육·뉴런 연결 설명에 적합할 때 선택한다. 출력 벡터는 괄호와 원소 셀로 표시할 수 있다. 경계 박스는 반복·공유·하위 시스템처럼 의미가 있는 경우에 쓴다. 장식용 카드·긴 범례가 구조를 가리지 않도록 한다.
- **증거:** 실제 값이 없으면 heatmap·확률 막대·activation처럼 보이는 가짜 수치를 만들지 않는다. 입력은 모식도로 표시하고, 특징 부피와 대표 뉴런의 크기는 도식적 축약임을 명시한다.
- **편집:** `text`, `rect`, `path`, `circle`과 의미 있는 `g`를 사용한다. 글자를 path로 변환하거나 PNG를 SVG에 통째로 삽입하지 않는다. 접근성용 `title`/`desc`와 `viewBox`를 둔다.

## 도구를 고르는 방법

| 방법 | 적합한 작업 | 제약 / 이 스킬의 사용 방식 |
|---|---|---|
| Python 표준 라이브러리 → SVG | 논문·README용 맞춤 배치, 정확한 shape·라벨, 재현 가능한 산출물 | 기본 제작 경로. 자동 추출기가 아니므로 모델 구조를 먼저 확인한다. |
| NN-SVG | 규칙적인 FCNN·LeNet 스타일을 빠르게 탐색 | 웹 편집기 또는 디자인 참고. 복잡한 attention·분기 구조는 별도 배치가 필요하다. |
| PlotNeuralNet / TikZ | LaTeX 문서와 통합된 CNN 부피 그림 | TeX 환경이 필요한 별도 선택지. 기본 SVG 제작에 설치하지 않는다. |
| VisualKeras | Keras 모델의 layered/graph 구성을 탐색 | 구조 확인·배치 참고. 출력이 래스터라면 벡터 도형을 별도 작성한다. |
| Inkscape 등 SVG 편집기 | 최종 원고의 수동 편집 | 편집 이후 Python 소스에도 변경을 반영하거나 편집본임을 분명히 한다. |

## 현재 공개 예제에 반영한 것

- `draw_cnn_attention_example.py --view overview`: **1800×430** 논문형 전체도. CNN은 공간 face와 채널 depth가 다른 특징 부피, 토큰은 대표 vector 열과 생략점, MLP는 차원이 적힌 연산 블록으로 표현한다. logits는 괄호 안의 10차원 벡터다. Arimo 라벨·검은 외곽선·옅은 채움과 하단 (a)/(b)/(c) 라벨을 사용한다.
- 전체도는 29개 라벨로 주요 흐름을 보여주며 README에 이 한 장만 게시한다. 큰 제목·단계 배너·장문 footer는 그림 안에 넣지 않는다. 설치용 스킬 폴더에는 재생성 소스가 있고 README용 PNG·SVG는 저장소 `assets/examples/`에 둔다.
- 세부 연산도를 요청받을 때만 `--view attention` 옵션으로 **1800×840** 상세도를 별도 생성할 수 있다. 같은 입력에서 독립적으로 Q/K/V를 투영하고 head를 분리한다. Q/K score, key 축 softmax, V 가중합, 네 head의 concat과 output projection을 전개한다.

## 검수

1. 모델 근거와 그림을 대조한다. 공간 shape와 token 축을 구분하고, 분기·합류·출력 의미가 보존됐는지 본다.
2. `check_svg.py`로 XML·브라우저 렌더링·텍스트 겹침·캔버스 이탈을 검사한다. 자동 검사는 선의 글자 관통, 도형 내부 넘침, 잘못 연결된 화살표를 모두 판별하지 못한다.
3. PNG를 직접 보고 실제 게시 폭(예: 900px)에서도 확인한다. 핵심 흐름과 차원이 읽히고, 화살표가 어느 모듈로 들어가는지 분명해야 한다.
4. 필요한 경우 흑백 미리보기에서도 이름·번호·형태만으로 경로를 추적한다. 측정하지 않은 activation 색이나 예측 분포로 오해될 장식이 없는지 확인한다.
