# 그래프 JSON 입력

## 실행 환경 — 사용자용 설치 안내

필요 패키지는 `matplotlib`, `numpy`이며 GUI 없이 실행된다. 호환되는 기존 환경을 사용한다. 부족한 항목이나 호환 오류가 확인되면 에이전트는 필요한 설치·복구 방법만 안내하고 중단한다. 아래 명령은 사용자가 직접 실행하는 예시이며 에이전트가 설치·가상환경 생성을 수행하지 않는다.

Python이 없으면 [공식 설치 안내](https://www.python.org/downloads/)를 제공한다. Python 3.10–3.12에서 아래 버전을 사용할 수 있다. Linux/macOS 예시:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "numpy==1.26.4" "matplotlib==3.10.3"
python -c "import numpy, matplotlib; print(numpy.__version__, matplotlib.__version__)"
```

Windows에서는 [venv 사용 안내](https://docs.python.org/3/library/venv.html)에 맞춰 생성·활성화 명령을 안내한다. Ubuntu/Debian에서 `ensurepip`가 없으면 `sudo apt-get install python3-venv`를 사용자에게 안내한다. NumPy/Matplotlib 바이너리 호환 오류는 미설치와 구분하고, 시스템·사용자 패키지가 섞이지 않는 기존 환경 또는 별도 가상환경을 안내한다. ROS의 `PYTHONPATH`가 외부 패키지를 추가하면 해당 환경을 source하지 않은 새 터미널에서 실행하도록 안내한다.

`assets/fonts/noto-sans-kr/`의 Noto Sans KR Regular/Bold OTF를 파일 경로로 읽으므로 시스템 글꼴 설치는 필요 없다. 글꼴 이름은 `Noto Sans KR`이며 한글·영문과 KS X 1001 한자를 포함한다. 일본어·중국어 전용 문자는 없으므로 필요하면 `font`, `font_bold`로 다른 글꼴을 지정한다. 글꼴의 배포 조건은 [동봉 라이선스](../assets/fonts/noto-sans-kr/OFL.txt)를 따른다. 다른 글꼴을 요청하면 `font`, `font_bold`에 파일의 절대경로를 지정한다. SVG는 텍스트를 유지하므로 편집기에도 같은 글꼴이 있어야 배치가 유지된다. 설치 없이 보는 용도에는 PNG를 사용한다.

## 공개용 예제 실행

[가상 데이터 JSON](../assets/success_rate_example.json)은 README의 Task A–F와 seed 0·1 값을 그대로 보존한다. 실제 학습·평가 결과가 아니다. 두 seed 모두 성공률이 가장 높은 Task C를 `최고 성공률` 박스로 강조한다. 서로 다른 태스크의 수치 비교이며 알고리즘의 우월성이나 채택할 설정을 뜻하지 않는다. 어느 작업 디렉터리에서든 다음처럼 절대경로로 실행한다.

```bash
python3 <skill-dir>/scripts/plot_results.py <skill-dir>/assets/success_rate_example.json --output <output-dir>/success-rate
```

```json
{
  "kind": "bar",
  "title": "강화학습 태스크별 성공률",
  "x": ["Task A", "Task B", "Task C", "Task D", "Task E", "Task F"],
  "unit": "%",
  "decimals": 1,
  "show_footer": false,
  "series": [
    {"name": "seed 0", "values": [84.2, 68.5, 92.7, 76.4, 61.3, 87.6]},
    {"name": "seed 1", "values": [86.8, 72.1, 90.5, 80.2, 65.9, 89.4]}
  ],
  "source": "README 예시용 가상 데이터",
  "value_label_size": 22,
  "highlight": {
    "category": "Task C",
    "label": "최고 성공률",
    "reason": "Task C는 seed 0(92.7%)과 seed 1(90.5%)에서 모두 성공률이 가장 높음",
    "label_y": 112
  }
}
```

## 입력 규격

- 필수: `kind` (`bar`, `line`, `scatter`), `title`, `x`, `series` (`name`, `values`). 값은 표시 단위로 변환을 마친 숫자이며 모든 계열 길이는 x와 같아야 한다. 기본 작업은 두 계열 `bar`로 작성하고 사용자 요청 없이 다른 종류로 바꾸지 않는다.
- `bar`의 x는 고유한 범주명이며 입력 순서를 유지한다. `line`/`scatter`의 x는 유한한 숫자다. 요청받은 꺾은선은 중복 없이 x 오름차순으로 정렬한다. 서로 다른 step의 실행들은 의미를 확인한 후 정합하거나 별도 코드를 쓴다.
- `unit: "%"`는 0~100의 백분율 값이다. 0.7을 자동으로 70으로 바꾸지 않는다. 기본 y축은 0/25/50/75/100%다. 다른 단위에는 이 범위를 강제하지 않으며 음수도 허용한다. 막대 축은 항상 0을 포함한다.
- `values`의 `null`은 누락이다. 막대/산점도에서 생략하고 꺾은선에서 끊는다. 각주가 켜져 있으면 누락 개수를 표시한다. NaN/Infinity는 거부한다.
- 선택: `subtitle`, `xlabel`, `ylabel`, `unit` (접미사, 예: `%`, ` s`), `decimals` (기본 0), `rotation` (x 눈금 각도, 기본 0). 수치 라벨은 지정한 소수 자릿수로 반올림하며 입력 JSON의 원값은 보존한다.
- 선택: `source` (출처 문자열), `note`, `show_footer` (기본 `true`). `footer_1`, `footer_2`로 두 줄의 표시 문구를 직접 지정할 수 있다. 새 데이터의 출처·평가 조건을 기록한다. `show_footer: false`는 그림의 각주를 숨기고 비워진 하단 공간으로 그래프 영역을 확장하며 JSON의 출처는 보존한다. 각주를 표시하면 기존 공간과 배치를 유지한다.
- 선택: `figsize` (기본 `[20.48, 11.88]` inch), `dpi` (200), `font`, `font_bold`. 캔버스를 잘라내지 않으므로 기본 PNG는 정확히 4096×2376이다.
- 선택: `ylim`, `yticks`. 범위는 모든 원값과 막대의 0을 포함해야 한다. 단위를 바꿀 때도 축 변경을 명시한다.
- 선택: `show_values` (막대 기본 true, 꺾은선/산점도 기본 false), `value_label_size` (기본 25 pt). README의 여섯 범주는 라벨 충돌을 피하도록 22 pt를 명시했다. 기본값으로 라벨이 겹치면 스크립트가 오류로 중단한다. 수치를 지우지 말고 캔버스나 라벨 크기·배치를 조정한다.
- 선택: 각 series의 `display_values`. 원자료에 `70%`, `37.5%`, `72.41%`처럼 서로 다른 소수 자릿수가 있으면 같은 길이의 문자열 목록으로 보존한다. 표시 단위와 값이 `values`의 원값과 일치하는지 검증한다. 음수는 `-5`와 `−5` 모두 허용하며 입력한 표시 문자열을 유지한다. 미지정 시 `decimals`로 형식을 통일한다.
- 선택: 각 series의 `color`, `edgecolor`, `hatch`. 기본은 회색·청색 단색이며 반복되는 계열의 색을 고정할 때 지정한다. 세 계열 이상은 추가 색으로 구분한다.
- 선택: `highlight: {"category": "설정 D", "label": "대표 설정", "reason": "Recall ≥ 70%를 만족하는 조건 중 Precision 최대"}`. 해당 막대 범주의 묶음 뒤에 옅은 청색 박스와 짧은 문구를 표시한다. `category`는 x에 존재해야 한다. `reason`은 선택 근거를 JSON에 보존하는 선택 항목이며 그림에는 `label`만 표시한다. 근거를 그림에도 보이려면 `note`에 기록한다. `label_y` 생략 시 백분율은 데이터 좌표 98, 다른 단위는 축 높이의 98% 위치를 사용한다. `label_y`를 명시하면 단위와 관계없이 데이터 좌표로 해석한다. 높은 막대 위의 수치와 겹치면 축 위쪽 여백으로 이동한다. README 예제는 112를 사용하며, y축 범위와 데이터는 그대로 유지한다.
- 선택: `difference: {"from": "seed 0", "to": "seed 1", "unit": "%p"}`. 막대에서 `to − from` 차이를 표시하며 누락 범주는 건너뛴다. 일반 퍼센트와 퍼센트 포인트를 구분하고 추가 문구와 수치가 겹치는지 확인한다.

출력은 `<name>.png`, `<name>.svg`, `<name>.json`이다. JSON은 렌더링 입력 복사본이며 집계 이전 원자료를 대신하지 않는다. CSV/표에서 추출했다면 원본과 변환·집계 코드도 보존한다. 기존 출력은 갱신하므로 별도 결과를 보존하려면 다른 이름을 선택한다.

## 선택 요청을 highlight로 옮기기

단순 비교는 `highlight` 생략/`null`을 유지한다. 사용자가 대표 설정·추천·선택을 요청하면 에이전트가 기준과 원값으로 대상을 판단하고 `highlight`를 작성한다. “박스를 쳐 줘”라는 추가 요청은 필요 없다. 렌더러는 입력에 담긴 대상을 그리며 자체적으로 최고값이나 사용자 의도를 추측하지 않는다.

예를 들어 가상 조건 A–E의 Recall이 `[74, 75, 76, 75, 68]`, Precision이 `[46, 59, 72, 84, 89]`일 때:

| 요청 | 강조와 근거 |
|---|---|
| “설정별 두 지표를 비교해 줘” | 없음 |
| “Recall ≥ 70%를 유지하면서 Precision 최대인 대표 설정을 골라 줘” | D에 `대표 설정` 박스. A–D 중 Precision 84%가 최대이며 E는 Recall 제약을 충족하지 못함 |
| “E를 강조해 줘” | E에 `선택 조건` 박스. 사용자가 지정한 대상이며 최적이라고 부르지 않음 |
| “둘의 우선순위는 모르겠지만 최적 설정을 하나 추천해 줘” | 우선순위 확인 전에는 중립 비교. 임의의 가중합으로 D나 E를 고르지 않음 |

선택 뒤에도 전체 조건·계열을 같은 순서로 유지한다. 선택 근거를 `reason`에 보존하고, 그림의 `note` 또는 응답에 짧게 설명한다. `show_footer: false`를 요청받았다면 각주는 숨긴다. 강조 라벨은 짧게 유지하고, 높은 막대의 수치와 겹치는 경우 위치를 조정해 실제 PNG로 확인한다.

## 스타일과 검수

[style.json](style.json)이 좌표·색·글꼴·막대 폭의 단일 기준이다. 기존 JSON CLI를 유지하면서 제공된 `chart-style-handoff/render_chart.py`의 렌더링 배치를 재사용했다. 원본의 개인 실험 데이터·Notion 링크를 공개 예제에 복사하지 않는다. 이전 MQE 참고 이미지의 제작 원본을 추정해 주장하지 않는다.

각주를 숨기면 `footer_hidden.axes_bottom` (기본 0.12)까지 축을 아래로 넓히고 `footer_hidden.x_axis_label_y` (0.035)로 가로축 이름을 옮긴다. 좌표는 figure 정규화 단위이며 기존 축 상단과 4096×2376 캔버스는 유지한다. 각주가 있으면 `axes.rect`, `x_axis_label.xy`의 원래 배치를 사용한다. 축 이름·긴 눈금·강조 라벨의 겹침과 잘림은 두 배치 모두 실제 PNG로 확인한다.

handoff와 같은 데이터·표시 라벨·명시적 강조를 넣어 원래 렌더러와 현재 렌더러를 **동일 환경**에서 실행했을 때 PNG RGB 픽셀이 일치했다. 검증 환경은 Python 3.10.12 / Matplotlib 3.5.1 / NumPy 1.21.5 / Pillow 9.0.1이다. handoff의 전달 PNG는 다른 버전에서 생성됐으므로 글자 래스터 차이가 있었다. 새 데이터는 원본 PNG와 픽셀 비교하지 않는다.

자동 검사는 입력 수치·범위·범주 중복·표시 라벨 일치·수치 라벨 간 겹침을 확인한다. 제목·범례·각주 충돌과 캔버스 경계의 잘림은 PNG를 실제로 열어 확인한다. 기본 다섯 범주·두 계열보다 복잡한 데이터가 자동으로 해결된다고 가정하지 않는다. 오차막대·신뢰구간·다중 패널은 검증된 데이터만 사용해 전용 코드를 작성하고 `configure_font`, `style_axes`, `STYLE`을 재사용한다.
