**English** | [한국어](README.ko.md)

---

# Robotics Research Skills 🤖📊

A curated collection of **Agent Skills** tailored for robotics research, neural network architecture visualization, and experimental data plotting.<br>
Designed to work seamlessly with **OpenAI Codex**, **Claude Code**, **Google Antigravity**, **Gemini CLI**, and any AI coding assistant compliant with the open Agent Skills specification.

---

## 📦 Included Skills

### 1. `network-architecture-svg`

* **Description**: Analyzes neural network model source code (PyTorch, etc.) or architectural specifications to generate precise, **editable SVG diagrams** preserving verified tensor shapes, layer dimensions, and Q/K/V attention pathways.

<a href="assets/examples/cnn-attention-classifier.svg"><img src="assets/examples/cnn-attention-classifier.png" alt="Paper-style CNN–attention architecture with black Arimo labels, pale tensor and module fills, actual dimensions, and subfigure labels for the convolutional encoder, spatial attention, and classification head" width="900"></a>

**CNN–attention classifier.** A [small, untrained PyTorch model](skills/network-architecture-svg/scripts/cnn_attention_classifier.py) maps an RGB image through a convolutional encoder, 64 spatial tokens of dimension 64, four-head self-attention, and a mean-pooling/MLP head to ten class logits. Tensor drawings are schematic and batch `B` is omitted. Click the image for editable SVG.

The [paper figure study](skills/network-architecture-svg/references/paper-figures.md) compares original figures from ViT, DETR, MAE, ResNet, CLIP, ACT, and Diffusion Policy. The [design guide](skills/network-architecture-svg/references/design-reference.md) adds methods for CNN volumes, multiscale layouts, recurrent models, and Actor-Critic branches. The [drawing source](skills/network-architecture-svg/scripts/draw_cnn_attention_example.py) reproduces the overview; the [example guide](skills/network-architecture-svg/references/cnn-attention-example.md) explains the dimensions and commands.

* **Key Features**:
  * Structure-specific design guidance for CNN feature volumes ($C \times H \times W$), Attention pathways, multiscale networks, and Actor-Critic branches.
  * A compact paper-style overview: black labels and outlines, pale module fills, schematic tensor sequences, and actual dimensions.
  * Built-in browser-based visual verification script (`check_svg.py`) for automated XML validity, text overlap, and boundary checking.
  * Deterministic Python generator scripts are produced alongside each SVG to ensure full reproducibility.
* **Example Prompt**:
  > "Use `$network-architecture-svg` to draw `cnn_attention_classifier.py` as editable SVG. Use the original paper figures as references and show the CNN encoder, spatial attention, and classification head in one compact paper-style overview readable at 900 px. Preserve tensor shapes and place the caption outside the figure."

---

### 2. `result-graphs`

* **Description**: Visualizes robotics reinforcement learning metrics, control benchmarks, success rate comparisons, and learning curves in a publication-grade aesthetic.

| Input success-rate table | Comparison chart |
| :---: | :---: |
| <a href="assets/examples/rl-success-rate-input.png"><img src="assets/examples/rl-success-rate-input.png" alt="Example success-rate table for Task A through Task F with seed 0 and seed 1" width="300"></a> | <a href="assets/examples/rl-success-rate-chart.svg"><img src="assets/examples/rl-success-rate-chart.png" alt="Grouped bar chart of the same success rates, using gray for seed 0 and blue for seed 1, with a background box highlighting Task C as the highest success rate in both seeds" width="500"></a> |

This example converts sample success rates for Task A–F into a grouped bar chart comparing `seed 0` and `seed 1`. The chart-style-handoff design uses gray/blue bars, a large navy title, and 25% grid intervals. A subtle box and a “Highest success rate” label highlight Task C, which leads both seeds (92.7% and 90.5%). The plot expands into the unused footer area when footnotes are hidden. The six-category example uses 22 pt value labels to avoid overlap. Click the chart for editable SVG. [Input JSON](skills/result-graphs/assets/success_rate_example.json) reproduces the same sample values.

* **Key Features**:
  * Consistent gray (`#A6AFBC`) and blue (`#497FAD`) grouped bars with navy titles.
  * Neutral styling for simple comparisons; a subtle background box automatically marks the setting selected from the user's recommendation criteria.
  * Matplotlib-based 4096 × 2376 PNG (200 dpi) and editable SVG outputs, with bundled Noto Sans KR fonts and their license.
  * Strict numerical integrity guidelines (accurate units, explicit error bars/confidence intervals, non-destructive scaling).
* **Example Prompt**:
  > "Use `$result-graphs` to plot this task-by-seed success-rate table as grouped bars. Use the gray and blue chart-style-handoff design, show the percentages above the bars, identify and highlight the task with the highest success rate in both seeds, and omit footnotes."

---

### 3. `occupancy-place-segmentation`

* **Description**: Extracts topological features from 2D occupancy grid maps (`.pgm`/`.png`) produced by ROS, Nav2, RTAB-Map, etc., to segment traversable space into semantic rooms, corridors, and places.

| Input occupancy map | Place segmentation overlay |
| :---: | :---: |
| <img src="assets/examples/occupancy-map-input.png" alt="Original occupancy map with walls, obstacles, free space, and unknown space" width="300"> | <img src="assets/examples/occupancy-map-overlay.png" alt="The same map with five places shown in different colors" width="300"> |

This supplied example shows five places in different colors: a large shared area, a long upper corridor, and side regions. Both images retain the same dimensions; wall, obstacle, and unknown pixels remain unchanged. The overlay provides a visual review of the result; the skill's primary output is the `place_id_mask`.

* **Key Features**:
  * 100% pixel-exact, lossless preservation of original occupancy map geometry and obstacle boundaries.
  * Robust topology-based splitting driven by doorways, corridor mouths, bottlenecks, and dead-end branches.
  * Outputs authoritative spatial mask files (`place_id_mask`) and human-reviewable inspection overlays.
* **Example Prompt**:
  > "Use `$occupancy-place-segmentation` to segment this occupancy map into semantic places while preserving the original pixel coordinates. Generate a `place_id_mask` and a color overlay."

---

## 🚀 Installation & Setup

### Quick Install (Recommended)

With Node.js **22.20 or newer** available, install from this repository using the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add leesj24601/robotics-research-skills
```

The CLI discovers the three skills and handles agent detection and selection. The default scope is the current project. Add options to the command above when needed:

| Installation preference | Additional option |
|---|---|
| Current project | Default; no scope option needed |
| User-global, across projects | `-g` |
| Target Codex | `-a codex` |
| Target Claude Code | `-a claude-code` |
| Install all three skills | `--skill '*'` |

Scope and target-agent options can be combined. See the [CLI option reference](https://github.com/vercel-labs/skills#options) for other agents and options.

Example prompts use Codex's `$skill-name` mention. In Claude Code, type `/skill-name` or describe the task and let the agent pick the skill.

The CLI installs skill folders and their bundled resources. If a required runtime tool or package is missing or unusable, the agent explains what needs fixing, provides installation instructions, and stops. You prepare the environment and retry; the agent does not install dependencies automatically. Setup details: [charts](skills/result-graphs/references/chart-input.md) and [SVG diagrams](skills/network-architecture-svg/references/cnn-attention-example.md).

---

## 📂 Repository Structure

```text
robotics-research-skills/
├── README.md                          # English documentation (Primary)
├── README.ko.md                       # Korean documentation
├── LICENSE                            # MIT License
├── .gitignore                         # Git exclusion rules
├── requirements.txt                   # Pinned helper dependencies
├── assets/
│   └── examples/                      # README input/output examples
└── skills/
    ├── network-architecture-svg/      # Neural network SVG skill
    │   ├── SKILL.md
    │   ├── agents/
    │   ├── scripts/
    │   ├── references/
    │   └── assets/
    ├── result-graphs/                 # Experiment plotting skill
    │   ├── SKILL.md
    │   ├── agents/
    │   ├── scripts/
    │   ├── references/
    │   └── assets/
    └── occupancy-place-segmentation/  # 2D Grid map segmentation skill
        ├── SKILL.md
        └── agents/
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE) - see the LICENSE file for details.
