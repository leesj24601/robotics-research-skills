# CNN–Attention 이미지 분류 예제

`scripts/draw_cnn_attention_example.py`는 일반적인 이미지 분류 모델을 표현하는 공개용 예제다. 표준 라이브러리만으로 논문형 전체도(1800×430) 한 장을 만든다. 대응하는 `scripts/cnn_attention_classifier.py`는 학습되지 않은 PyTorch 예제 모델이며 실제 연구 모델이나 평가 결과를 포함하지 않는다. [실제 논문 Figure 비교](paper-figures.md)에 ViT·DETR·MAE·ResNet·CLIP·ACT·Diffusion Policy의 원문 그림과 적용 방법을 정리했고, 다른 구조의 표현 선택은 [디자인 레퍼런스와 제작 방법](design-reference.md)을 참고한다.

## 생성과 시각 검증

SVG 생성기는 표준 라이브러리만 사용한다. 브라우저 렌더링·PNG 미리보기 검증에는 Playwright와 실행 가능한 Chromium이 필요하다. 이미 구성된 환경이 있으면 사용한다. 부족한 항목이나 실행 오류가 확인되면 에이전트는 필요한 설치·복구 방법만 안내하고 중단한다. 아래 설치 명령은 사용자가 직접 실행하는 예시이며 에이전트가 설치·가상환경 생성을 수행하지 않는다.

Python이 없으면 [공식 설치 안내](https://www.python.org/downloads/)를 제공한다. 사용자가 새 환경을 마련할 때는 Python 3.10–3.12에서 아래 구성을 사용할 수 있다. Linux/macOS 예시:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "playwright==1.58.0"
python -m playwright install chromium
```

Windows에서는 [venv 사용 안내](https://docs.python.org/3/library/venv.html)에 맞춰 생성·활성화 명령을 안내한다. Ubuntu/Debian에서 `ensurepip`가 없다는 오류로 가상환경 생성이 실패하면 사용자에게 `sudo apt-get install python3-venv`를 안내한다. Playwright가 이미 있고 Chromium만 없으면 `python -m playwright install chromium`만 안내한다. Linux에서 브라우저 시스템 라이브러리가 부족하면 `python -m playwright install --with-deps chromium`을 사용자용 복구 명령으로 안내한다. 한글 라벨에 필요한 글꼴이 없으면 Ubuntu/Debian에서는 `sudo apt-get install fonts-noto-cjk`를 안내하고, 다른 환경에서는 [Noto Sans CJK 공식 다운로드 안내](https://github.com/notofonts/noto-cjk/tree/main/Sans)를 제공해 해당 운영체제에 글꼴을 등록하도록 안내한다.

```bash
python <skill-dir>/scripts/draw_cnn_attention_example.py --output <output-dir>/cnn_attention_classifier.svg
python <skill-dir>/scripts/check_svg.py <output-dir>/cnn_attention_classifier.svg --preview <output-dir>/cnn_attention_classifier.png
```

생성기는 기존 파일을 기본적으로 덮어쓰지 않는다. 의도적으로 재생성할 때만 `--overwrite`를 사용한다. 다른 모델을 그릴 때는 생성 소스와 스킬의 `assets/fonts/arimo/` 폴더 전체를 다음 구조로 함께 복사하고 배치·연결·차원을 수정한다. 글꼴의 `OFL.txt`와 출처 `source.json`도 보존한다. 생성기는 소스 옆의 `assets/fonts/arimo/`를 우선 사용하며, 스킬의 원래 `scripts/`에서 실행할 때는 상위 폴더의 동봉 글꼴을 사용한다.

```text
<output-dir>/
├── draw_cnn_attention_example.py
└── assets/fonts/arimo/
    ├── Arimo.ttf
    ├── OFL.txt
    └── source.json
```

복사한 코드도 `python <output-dir>/draw_cnn_attention_example.py --output <output-dir>/model.svg`로 실행한다. 이 스크립트는 고정된 예제 그림을 재생성하며 임의 모델을 자동 분석하는 도구는 아니다.

`check_svg.py`는 직접 `<text>`와 로컬 `<use href="#text-id">`/`xlink:href`로 참조한 `<text>`의 실제 표시 경계를 검사한다. 텍스트가 들어 있는 그룹·symbol·중첩 참조는 일반 `<text>`로 풀어야 한다. `<use>`·참조 `<text>`·그 하위 요소에 `visibility`가 `visible`이 아닌 상태가 있으면 상속을 잘못 판정하지 않도록 검사 불가 오류를 반환하므로, 이 경우에도 일반 `<text>`로 풀어 작성한다. 지원하지 않는 텍스트 참조나 외부·미해결·순환 참조가 있으면 종료 코드 2와 검사 불가 오류를 반환한다. 정의만 있고 사용하지 않은 텍스트는 검사하지 않는다. 종료 코드 1은 검출된 겹침·이탈, 0은 지원 범위 내 검사 통과다.

기본 `--view overview`는 CNN 특징 부피 → 64개 공간 토큰 → Self-Attention → 토큰 평균 → MLP와 logits를 한 줄로 보여준다. 세부 연산도를 명시적으로 요청한 경우에만 `--view attention` 옵션으로 Q/K/V의 독립 투영, head 분리, score·softmax·V 가중합과 출력 투영을 전개한 1800×840 상세도를 생성할 수 있다. 모델의 모든 Conv는 ReLU를 포함하며, 전체도에서 반복 연산을 축약한 부분의 정확한 정의는 아래 표를 따른다. 공개 README 그림은 두 언어 문서에서 함께 쓸 수 있도록 영어 라벨을 사용한다. 다른 작업의 언어는 사용자 요청을 따른다.

논문형 디자인은 CNN의 공간 축소와 채널 증가를 face 크기·깊이로 구분하고, 토큰은 대표 vector 열과 생략점으로 표현한다. MLP는 `64→32→10`의 연산 블록으로 축약한다. 검은 Arimo 라벨·외곽선과 옅은 모듈 채움, 하단 (a)/(b)/(c) 라벨을 사용한다. 그림 안 큰 제목·배너·장문 footer는 생략하고 모델 이름과 주의 사항은 그림 밖 caption에 둔다. 특징 부피와 그려진 토큰 열의 수는 도식적 축약이며 배치 `B`는 생략한다. logits는 괄호 안의 10개 원소 셀로 표현한 출력 벡터다. 셀의 동일한 채움은 실제 예측값이나 확률을 나타내지 않는다. 구조도에는 학습된 activation·attention 값을 표시하지 않는다. 실제 표시 폭 900px 및 흑백에서도 확인한다.

## 코드와 대응하는 구조

아래 차원에서 배치 `B`는 생략했다.

| 단계 | 연산 | 출력 차원 |
|---|---|---|
| 입력 | RGB 이미지 | `3×32×32` |
| CNN stage 1 | Conv `3→16`, ReLU, MaxPool `2×2` | `16×16×16` |
| CNN stage 2 | Conv `16→32`, ReLU, MaxPool `2×2` | `32×8×8` |
| CNN stage 3 | Conv `32→64`, ReLU | `64×8×8` |
| 공간 토큰 | `flatten(2).transpose(1, 2)` | `64 tokens × 64 dim` |
| Self-Attention | 4 heads, head당 16차원 | `64 tokens × 64 dim` |
| Mean Pooling | 토큰 축 평균 | `64` |
| 분류 MLP | Linear `64→32`, ReLU, Linear `32→10` | `10` logits |

세 Conv는 모두 kernel `3×3`, stride `1`, padding `1`을 사용한다. 첫 두 MaxPool은 stride `2`다. Attention의 Q/K/V 입력은 같은 토큰 텐서지만, 각 투영 가중치는 구분된다. head별 Attention score는 `64×64`이고, head 출력 `64×16` 네 개를 결합한 뒤 출력 투영으로 64차원을 유지한다. 자세한 연산 정의는 [PyTorch Conv2d](https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html)와 [MultiheadAttention](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html)을 참고한다.

모델에는 Attention residual, LayerNorm, 위치 임베딩, 마지막 Softmax가 없다. 그림에 임의로 추가하지 않는다. 입력 그림은 모식도이며 특징맵 장수와 중간층 뉴런 수는 시각적 축약이다. 실제 차원은 숫자로 표기한다.

## 모델 실행 검증 — 선택 사항

SVG 생성에는 PyTorch가 필요하지 않다. 예제 모델의 실행 검증을 요청받은 경우에만 PyTorch를 확인한다. 없거나 사용할 수 없으면 [PyTorch 공식 설치 안내](https://pytorch.org/get-started/locally/)에서 사용자 운영체제·CPU/GPU에 맞는 설치 방법을 안내하고 중단한다. 이 예제는 PyTorch 2.7.0에서 CPU로 검증했다.

```bash
python <skill-dir>/scripts/cnn_attention_classifier.py
python -m unittest discover -s <skill-dir>/scripts -p 'test_cnn_attention_classifier.py'
```

테스트는 배치 크기 1·2에서 CNN 단계, 토큰 shape, Q/K/V 입력 연결, head 수·크기와 클래스 logits를 확인한다. 학습 성능을 평가하는 테스트가 아니다.

예제 SVG에는 Arimo 글꼴과 라이선스가 포함되어 있어 별도 글꼴 설치 없이 브라우저에서 같은 글꼴로 볼 수 있다. 재생성 소스는 스킬에 동봉한 [Arimo 글꼴·라이선스](../assets/fonts/arimo/OFL.txt)를 사용한다.
