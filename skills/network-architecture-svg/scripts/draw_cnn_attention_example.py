"""Draw the verified example as an overview or a self-attention detail.

Standard library only; fixed architecture, not a model extractor. Geometry is
schematic. See cnn_attention_classifier.py and references/design-reference.md.
"""
import argparse
import base64
from html import escape
from pathlib import Path

INK, MUTED, LINE = "#172C3D", "#526575", "#CBD5DC"
TEAL, ORANGE = "#48766F", "#876A46"


class Figure:
    """Small SVG drawing vocabulary shared by the two views."""

    def __init__(self, height, title, description):
        source_dir = Path(__file__).resolve().parent
        font_dir = source_dir / "assets/fonts/arimo"
        if not font_dir.is_dir():
            font_dir = source_dir.parent / "assets/fonts/arimo"
        font_data = base64.b64encode((font_dir / "Arimo.ttf").read_bytes()).decode("ascii")
        font_license = escape("\n".join(line.rstrip() for line in (font_dir / "OFL.txt").read_text().splitlines()))
        self.parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1800"
            height="{height}" viewBox="0 0 1800 {height}" role="img"
            aria-labelledby="title desc">
            <title id="title">{escape(title)}</title>
            <desc id="desc">{escape(description)}</desc>
            <defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5"
              markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M0 1 L9 5 L0 9 Z" fill="context-stroke"/></marker>
            </defs><metadata id="arimo-license">{font_license}</metadata>
            <style>@font-face {{font-family:"Arimo";src:url("data:font/ttf;base64,{font_data}") format("truetype");font-weight:400;font-style:normal;}}
            text {{font-family:"Arimo",Arial,sans-serif;}}</style>
            <rect width="1800" height="{height}" fill="white"/>''']

    def text(self, x, y, label, size=24, color=INK, weight=400, anchor="middle"):
        self.parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                          f'font-weight="{weight}" text-anchor="{anchor}">{escape(label)}</text>')

    def rect(self, x, y, w, h, fill="white", stroke=LINE, radius=4, sw=1.6):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
                          f'rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def path(self, d, color=MUTED, width=2.2, arrow=True):
        marker = ' marker-end="url(#arrow)"' if arrow else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" '
                          f'stroke-width="{width}" stroke-linejoin="round"{marker}/>')

    def block(self, x, y, w, h, title, lines, color=TEAL, fill="#F1F6F4"):
        self.rect(x, y, w, h, fill, color, 4, 1.6)
        self.text(x + w / 2, y + 37, title, 26, color, 600)
        for i, label in enumerate(lines):
            self.text(x + w / 2, y + 74 + 32 * i, label)

    def tokens(self, x, y, cell=11, color=TEAL):
        # One tile per spatial position, not per feature dimension.
        for row in range(8):
            for col in range(8):
                self.rect(x + col * (cell + 3), y + row * (cell + 3), cell, cell,
                          "#DFEBE7" if row % 2 else "#B5CFC6", color, 0, .6)

    def header(self, title, subtitle, tag):
        self.text(1752, 88, tag, 20, MUTED, 500, "end")
        self.text(48, 94, title, 40, weight=600, anchor="start")
        self.text(48, 137, subtitle, 24, MUTED, anchor="start")

    def finish(self):
        return "\n".join(self.parts + ["</svg>"])


# Muted fills separate tensor/module types; text and outlines remain black.
PAPER_COLORS = ("#DCEAF3", "#E0EBDD", "#E8E0EF", "#F4E4D1")


def overview():
    f = Figure(430, "CNN–attention classifier architecture",
               "A 3×32×32 input passes through three convolutional stages, yielding "
               "16×16×16, 32×8×8 and 64×8×8 features. Flattening spatial axes "
               "produces 64 tokens of dimension 64. Four-head self-attention "
               "preserves 64×64 tokens. Token mean pooling and a 64→32→10 MLP "
               "produce ten class logits. Every convolution uses ReLU; the first "
               "two stages include max pooling. No residual, LayerNorm or final "
               "softmax is present. Tensor drawings are schematic; batch B omitted.")
    cnn_fill, token_fill, attn_fill, head_fill = PAPER_COLORS
    ink = "#252525"

    def label(x, y, value, size=27):
        f.text(x, y, value, size, ink)

    def edge(d):
        f.path(d, ink, 1.8)

    def volume(x, y, side, depth):
        f.parts.append('<g aria-label="schematic convolutional feature tensor">')
        f.path(f'M{x} {y} l{depth} {-depth} h{side} v{side} l{-depth} {depth} Z',
               ink, 1.3, False)
        f.parts.append(f'<path d="M{x} {y} l{depth} {-depth} h{side} l{-depth} {depth} Z" '
                       f'fill="{cnn_fill}" stroke="{ink}" stroke-width="1.3"/>')
        f.parts.append(f'<path d="M{x+side} {y} l{depth} {-depth} v{side} l{-depth} {depth} Z" '
                       f'fill="{cnn_fill}" stroke="{ink}" stroke-width="1.3"/>')
        f.rect(x, y, side, side, cnn_fill, ink, 0, 1.3)
        # Channel sheets convey depth without suggesting activation values.
        for fraction in (1/3, 2/3):
            offset = depth * fraction
            f.path(f'M{x+side+offset} {y-offset} v{side}', ink, .7, False)
        f.parts.append('</g>')

    # An input tensor symbol rather than a fabricated photographic sample.
    for i, fill in reversed(list(enumerate(("#E9DADA", "#E0EBDD", "#DCEAF3")))):
        f.rect(48 + 8*i, 151 - 8*i, 100, 100, fill, ink, 0, 1.3)
    label(104, 83, "Input image")
    label(104, 310, "3 × 32 × 32")
    edge("M178 201 H229")

    for x, side, depth, center, shape, operation in (
        (248, 108, 16, 310, "16 × 16 × 16", "ReLU, MaxPool"),
        (423, 77, 28, 476, "32 × 8 × 8", "ReLU, MaxPool"),
        (582, 77, 46, 644, "64 × 8 × 8", "ReLU"),
    ):
        volume(x, 201 - side/2, side, depth)
        label(center, 67, "Conv 3×3")
        label(center, 101, operation, 21 if "MaxPool" in operation else 23)
        label(center, 310, shape, 26)
    edge("M379 201 H408")
    edge("M536 201 H567")
    edge("M718 201 H784")
    label(750, 165, "Flatten", 21)

    # Representative token vectors with an ellipsis, not an attention heatmap.
    f.parts.append('<g aria-label="64 spatial token vectors, schematically abbreviated">')
    for x in (801, 817, 833, 873, 889, 905):
        f.rect(x, 151, 11, 100, token_fill, ink, 0, .9)
    label(858, 208, "⋯", 24)
    f.parts.append('</g>')
    label(858, 83, "Spatial tokens")
    label(858, 310, "64 × 64", 26)
    edge("M927 201 H958")
    f.rect(973, 144, 208, 114, attn_fill, ink, 2, 1.3)
    label(1077, 190, "Self-attention", 28)
    label(1077, 225, "4 heads", 25)
    label(1077, 310, "64 × 64", 26)
    edge("M1181 201 H1216")

    f.rect(1231, 144, 137, 114, "#EEEEEE", ink, 2, 1.3)
    label(1299, 190, "Mean pool", 26)
    label(1299, 225, "over tokens", 23)
    label(1299, 310, "64", 26)
    edge("M1368 201 H1401")
    f.rect(1416, 144, 185, 114, head_fill, ink, 2, 1.3)
    label(1508, 178, "MLP", 28)
    label(1508, 211, "64 → 32 → 10", 24)
    label(1508, 242, "ReLU", 23)
    edge("M1601 201 H1642")
    f.parts.append('<g aria-label="ten-dimensional output logit vector">')
    for i in range(10):
        f.rect(1681, 140 + i*12, 23, 9, head_fill, ink, 0, .6)
    f.path("M1672 134 H1663 V263 H1672", ink, 1.3, False)
    f.path("M1713 134 H1722 V263 H1713", ink, 1.3, False)
    f.parts.append('</g>')
    label(1693, 83, "Class logits")
    label(1693, 310, "10", 26)

    # Subfigure labels replace presentation-style headers and color rules.
    for x1, x2, name in (
        (36, 724, "(a) Convolutional encoder"),
        (781, 1181, "(b) Spatial self-attention"),
        (1224, 1758, "(c) Classification head"),
    ):
        f.path(f'M{x1} 345 v9 H{x2} v-9', ink, 1.1, False)
        label((x1+x2)/2, 399, name, 28)
    return f.finish()


def attention_detail():
    f = Figure(840, "Four-head self-attention detail",
               "The same 64×64 tokens feed independent Q, K and V projections. "
               "Each projection splits into 4 heads of 64×16. Each head computes "
               "softmax(Qh Kh transpose / sqrt(16)) Vh, yielding 64×16. "
               "Concatenate four heads and apply output linear projection, giving "
               "64×64 tokens passed to mean pooling. No attention weights are measured.")
    f.header("Four-head self-attention", "One head is expanded below; all four heads run in parallel.", "ATTENTION DETAIL")
    f.rect(660, 210, 950, 280, "#F5F8F6", "none", 4)
    f.text(685, 250, "PER HEAD   ·   h = 1, 2, 3, 4", 24, TEAL, 600, "start")
    f.tokens(90, 391, 13)
    f.text(153, 367, "X: 64×64", 26, weight=600)
    f.text(153, 571, "Same input", 24, MUTED)
    f.path("M220 453 H280 V300", arrow=False)
    f.path("M280 453 V620", arrow=False)
    for y, title in ((260, "Q = XWq + bq"), (420, "K = XWk + bk"), (580, "V = XWv + bv")):
        f.path(f'M280 {y+40} H343')
        f.block(355, y, 255, 100, title, ["Split → 4 × (64×16)"], TEAL)
    f.path("M610 300 H640 V325 H682", TEAL)
    f.path("M610 460 H640 V395 H682", TEAL)
    f.block(695, 288, 255, 144, "Qₕ Kₕᵀ / √16", ["Scaled scores", "64×64"], TEAL)
    f.path("M950 360 H989", TEAL)
    f.block(1002, 310, 225, 101, "Softmax", ["Over keys"], TEAL)
    f.path("M1227 360 H1266", TEAL)
    f.block(1279, 310, 295, 101, "Weights × Vₕ", ["64×16 per head"], TEAL)
    f.path("M610 620 H1100 V462 H1426 V411", TEAL)
    f.text(835, 599, "Vₕ: 64×16", 25, TEAL)
    f.path("M1574 360 H1632 V516 H1426 V561", TEAL)
    f.block(1279, 574, 295, 133, "Concat + Linear", ["4 × 16 → 64", "Output projection"], ORANGE, "#F5F2EC")
    f.path("M1574 640 H1635", ORANGE)
    f.tokens(1650, 585, 10)
    f.text(1700, 560, "64×64", 26, weight=600)
    f.text(1700, 731, "To mean", 24, ORANGE)
    f.path("M48 761 H1752", LINE, 1.5, False)
    f.text(48, 807, "Independent Q/K/V weights · N = 64 positions · d = 64 · d/head = 16 · batch B omitted", 24, MUTED, anchor="start")
    return f.finish()


def build_svg(view="overview"):
    if view == "overview":
        return overview()
    if view == "attention":
        return attention_detail()
    raise ValueError(f"Unknown view: {view}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--view", choices=("overview", "attention"), default="overview")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.output.exists() and not args.overwrite:
        parser.error(f"Output already exists: {args.output}; use --overwrite to replace it")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(build_svg(args.view), encoding="utf-8")
    print(args.output)
