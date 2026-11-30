#!/usr/bin/env python3
"""Render explicit display-unit data using the chart-style-handoff design."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "result-graphs-mpl"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
STYLE = json.loads((ROOT / "references/style.json").read_text(encoding="utf-8"))
COLORS = [STYLE["colors"][role] for role in ("gray", "blue")] + ["#5D968B", "#8D7AA8", "#727D8B"]


def configure_font(path=None, bold_path=None):
    regular = Path(path) if path else ROOT / STYLE["fonts"]["regular"]
    bold = Path(bold_path) if bold_path else (regular if path else ROOT / STYLE["fonts"]["bold"])
    for font in (regular, bold):
        if not font.is_file():
            raise FileNotFoundError(f"글꼴 파일을 찾을 수 없습니다: {font}")
        font_manager.fontManager.addfont(str(font))
    family = font_manager.FontProperties(fname=str(regular)).get_name()
    plt.rcParams.update({"font.family": family, "axes.unicode_minus": False,
                         "svg.fonttype": STYLE["fonts"]["svg_fonttype"]})
    return regular, bold


def style_axes(ax):
    colors, axes = STYLE["colors"], STYLE["axes"]
    ax.set_facecolor("white")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=colors["grid"], linewidth=axes["grid_linewidth_pt"])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(colors["baseline"])
    ax.spines["bottom"].set_linewidth(axes["baseline_linewidth_pt"])
    ax.tick_params(axis="both", which="both", length=0)
    ax.tick_params(axis="x", pad=axes["x_tick_pad_pt"])
    ax.tick_params(axis="y", pad=axes["y_tick_pad_pt"], colors=colors["muted"])


def validate(spec):
    kind = spec["kind"]
    if kind not in {"bar", "line", "scatter"}:
        raise ValueError("kind는 bar, line, scatter 중 하나여야 합니다.")
    if not spec.get("title") or not spec.get("x") or not spec.get("series"):
        raise ValueError("title, x, series는 비어 있을 수 없습니다.")
    def numeric(value):
        return not isinstance(value, bool) and isinstance(value, (float, int)) and math.isfinite(value)
    names, finite = [], []
    for series in spec["series"]:
        names.append(series["name"])
        values = series["values"]
        if len(values) != len(spec["x"]):
            raise ValueError("모든 계열의 values 길이는 x와 같아야 합니다.")
        if any(value is not None and not numeric(value) for value in values):
            raise ValueError("values에는 유한한 숫자 또는 null만 사용할 수 있습니다.")
        finite.extend(value for value in values if value is not None)
    if len(set(names)) != len(names) or any(not name for name in names):
        raise ValueError("계열 이름은 비어 있지 않고 고유해야 합니다.")
    if not finite:
        raise ValueError("표시할 수치가 없습니다.")
    if kind != "bar" and not all(numeric(x) for x in spec["x"]):
        raise ValueError("꺾은선·산점도의 x는 유한한 숫자여야 합니다.")
    if kind == "line" and any(a >= b for a, b in zip(spec["x"], spec["x"][1:])):
        raise ValueError("꺾은선 x는 중복 없이 오름차순이어야 합니다.")
    if kind == "bar" and len(set(spec["x"])) != len(spec["x"]):
        raise ValueError("막대 범주 이름은 고유해야 합니다.")
    if spec.get("unit") == "%" and any(not 0 <= value <= 100 for value in finite):
        raise ValueError("백분율은 표시 단위인 0~100 범위여야 합니다.")
    for series in spec["series"]:
        if "display_values" in series:
            displays = series["display_values"]
            if len(displays) != len(spec["x"]):
                raise ValueError("display_values 길이는 x와 같아야 합니다.")
            suffix = spec.get("unit", "")
            for value, text in zip(series["values"], displays):
                if value is None:
                    continue
                if suffix and not text.endswith(suffix):
                    raise ValueError("표시 라벨의 단위가 unit과 다릅니다.")
                number = text[:-len(suffix)] if suffix else text
                if not math.isclose(float(number.replace("−", "-")), value, rel_tol=0, abs_tol=1e-8):
                    raise ValueError("표시 라벨이 원본 수치와 다릅니다.")
    highlight = spec.get("highlight")
    if highlight and (kind != "bar" or highlight["category"] not in spec["x"] or not highlight.get("label")):
        raise ValueError("highlight는 존재하는 막대 범주 category와 label이 필요합니다.")
    if highlight and "label_y" in highlight and not numeric(highlight["label_y"]):
        raise ValueError("highlight.label_y는 유한한 숫자여야 합니다.")
    diff = spec.get("difference")
    if diff and (kind != "bar" or diff["from"] not in names or diff["to"] not in names or "unit" not in diff):
        raise ValueError("difference는 막대 비교 계열 from/to와 unit을 지정해야 합니다.")
    if "ylim" in spec:
        low, high = spec["ylim"]
        if not numeric(low) or not numeric(high) or low >= high or low > min(finite) or high < max(finite):
            raise ValueError("ylim은 모든 데이터를 포함하는 유한한 증가 범위여야 합니다.")
        if kind == "bar" and not low <= 0 <= high:
            raise ValueError("막대 ylim은 0을 포함해야 합니다.")


def render(spec, output):
    validate(spec)
    regular, bold = configure_font(spec.get("font"), spec.get("font_bold"))
    def fp(size, is_bold=False):
        return font_manager.FontProperties(fname=str(bold if is_bold else regular), size=size,
                                           weight="bold" if is_bold else "normal")

    colors, fs, axes = STYLE["colors"], STYLE["figure"], STYLE["axes"]
    show_footer = spec.get("show_footer", True)
    axes_rect = list(axes["rect"])
    xlabel_xy = list(STYLE["x_axis_label"]["xy"])
    if not show_footer:
        compact = STYLE["footer_hidden"]
        axes_rect[3] += axes_rect[1] - compact["axes_bottom"]
        axes_rect[1] = compact["axes_bottom"]
        xlabel_xy[1] = compact["x_axis_label_y"]
    kind, series = spec["kind"], spec["series"]
    count = len(series)
    suffix, decimals = spec.get("unit", ""), spec.get("decimals", 0)
    fig = plt.figure(figsize=spec.get("figsize", [fs["width_inches"], fs["height_inches"]]),
                     dpi=fs["base_dpi"], facecolor=fs["background"])
    for key, role, is_bold in (("title", "navy", True), ("subtitle", "muted", False)):
        layout = STYLE[key]
        fig.text(*layout["xy"], spec.get(key, ""), fontproperties=fp(layout["size_pt"], is_bold),
                 color=colors[role], ha="left", va="top")
    ax = fig.add_axes(axes_rect)
    style_axes(ax)
    x = np.arange(1, len(spec["x"]) + 1) if kind == "bar" else np.asarray(spec["x"], dtype=float)
    if kind == "bar":
        ax.set_xlim(axes["x_min"], len(x) + axes["x_right_padding"])
        ax.set_xticks(x, spec["x"])
    if suffix == "%":
        ax.set_ylim(axes["y_min"], axes["y_max"])
        ax.set_yticks(axes["y_ticks"])
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: f"{y:g}%"))
    if "ylim" in spec:
        ax.set_ylim(spec["ylim"])
    if "yticks" in spec:
        ax.set_yticks(spec["yticks"])
    for label in ax.get_yticklabels():
        label.set_fontproperties(fp(axes["y_tick_size_pt"]))
        label.set_color(colors["muted"])
    for label in ax.get_xticklabels():
        label.set_fontproperties(fp(axes["x_tick_size_pt"], True))
        label.set_color(colors["navy"])
    ax.tick_params(axis="x", labelrotation=spec.get("rotation", 0))
    highlight = spec.get("highlight")
    if highlight:
        hx = list(spec["x"]).index(highlight["category"]) + 1
        hs = STYLE["highlight"]
        ax.axvspan(hx - hs["half_width"], hx + hs["half_width"],
                   color=colors["blue"], alpha=hs["alpha"], zorder=0)
    width = STYLE["bars"]["width"] if count <= 2 else min(STYLE["bars"]["width"], 0.8 / count)
    plotted = []
    for index, item in enumerate(series):
        palette = index % len(COLORS)
        y = np.asarray([np.nan if value is None else value for value in item["values"]], dtype=float)
        color = item.get("color", COLORS[palette])
        offset = STYLE["bars"]["offsets"][index] if count == 2 else (index - (count - 1) / 2) * width
        positions = x + offset if kind == "bar" else x
        if kind == "bar":
            ax.bar(positions, y, width, label=item["name"], color=color,
                   edgecolor=item.get("edgecolor", color if item.get("hatch") else "none"),
                   linewidth=1 if item.get("edgecolor") or item.get("hatch") else 0,
                   hatch=item.get("hatch", ""), zorder=3)
        elif kind == "line":
            ax.plot(x, y, label=item["name"], color=color, linewidth=2.2,
                    marker=["o", "s", "^", "D", "v"][palette], markersize=4)
        else:
            ax.scatter(x, y, label=item["name"], color=color,
                       marker=["o", "s", "^", "D", "v"][palette], s=40, alpha=0.85)
        plotted.append((item, positions, y))
    if suffix != "%" and "ylim" not in spec:
        ax.margins(y=0.20 if spec.get("difference") else 0.15)
    value_texts = []
    if spec.get("show_values", kind == "bar"):
        for item, positions, y in reversed(plotted):
            for i, (position, value) in enumerate(zip(positions, y)):
                if np.isfinite(value):
                    text = item["display_values"][i] if "display_values" in item else f"{value:.{decimals}f}{suffix}"
                    offset = STYLE["value_labels"]["offset_y_pt"]
                    value_texts.append(ax.annotate(text, (position, value),
                        xytext=(0, offset if value >= 0 else -offset), textcoords="offset points",
                        ha="center", va="bottom" if value >= 0 else "top",
                        fontproperties=fp(spec.get("value_label_size", STYLE["value_labels"]["size_pt"]), True),
                        color=colors["navy"], zorder=7))
    if highlight:
        data_position = "label_y" in highlight or suffix == "%"
        ax.text(hx, highlight.get("label_y", hs["label_y"] if data_position else 0.98),
                highlight["label"], ha="center", va="top",
                transform=ax.transData if data_position else ax.get_xaxis_transform(),
                fontproperties=fp(hs["label_size_pt"], True), color=colors["blue"])
    if spec.get("difference"):
        diff = spec["difference"]
        lookup = {item["name"]: item["values"] for item in series}
        for i, (a, b) in enumerate(zip(lookup[diff["from"]], lookup[diff["to"]])):
            if a is None or b is None:
                continue
            top = max([0] + [item["values"][i] for item in series if item["values"][i] is not None])
            ax.annotate(f"{diff['to']} − {diff['from']}  {b-a:+.{decimals}f}{diff['unit']}",
                        (x[i], top), xytext=(0, 48), textcoords="offset points",
                        ha="center", va="bottom", fontproperties=fp(16), color=colors["muted"])
    leg = STYLE["legend"]
    if kind == "bar":
        handles = [Patch(facecolor=item.get("color", COLORS[i % len(COLORS)]), label=item["name"],
                         edgecolor=item.get("edgecolor", item.get("color", COLORS[i % len(COLORS)]))
                         if item.get("hatch") or item.get("edgecolor") else "none",
                         hatch=item.get("hatch", ""))
                   for i, item in enumerate(series)]
    else:
        handles = ax.get_legend_handles_labels()[0]
    fig.legend(handles=handles, loc=leg["location"], bbox_to_anchor=leg["anchor"],
               ncol=min(count, leg["ncol"]), frameon=leg["frame"], prop=fp(leg["size_pt"]),
               labelcolor=colors["navy"], handlelength=leg["handlelength"],
               handletextpad=leg["handletextpad"], columnspacing=leg["columnspacing"], borderaxespad=0)
    layout = STYLE["x_axis_label"]
    fig.text(*xlabel_xy, spec.get("xlabel", ""), fontproperties=fp(layout["size_pt"]),
             color=colors["muted"], ha="center", va="center")
    ax.set_ylabel(spec.get("ylabel", ""), fontproperties=fp(22), color=colors["muted"])
    if show_footer:
        footer = "출처: " + spec.get("source", "사용자 제공 데이터")
        missing = sum(value is None for item in series for value in item["values"])
        note = spec.get("note", "")
        if missing:
            note += f" · 누락 {missing}개 (0으로 대체하지 않음)"
        for key, text in (("footer_1", spec.get("footer_1", footer)), ("footer_2", spec.get("footer_2", note))):
            layout = STYLE[key]
            fig.text(*layout["xy"], text, fontproperties=fp(layout["size_pt"]),
                     color=colors["muted"], ha="left", va="center")
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boxes = [text.get_window_extent(renderer) for text in value_texts]
    overlaps = [(i, j) for i in range(len(boxes)) for j in range(i + 1, len(boxes)) if boxes[i].overlaps(boxes[j])]
    if overlaps:
        plt.close(fig)
        raise ValueError(f"수치 라벨이 겹칩니다: {overlaps}. figsize를 늘리거나 소수 자릿수·배치를 조정하세요.")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    paths = {extension: Path(str(output) + "." + extension) for extension in ("png", "svg", "json")}
    for extension in ("png", "svg"):
        fig.savefig(paths[extension], format=extension, dpi=spec.get("dpi", fs["delivery_dpi"]), facecolor="white")
    plt.close(fig)
    paths["json"].write_text(json.dumps(spec, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return {extension: str(path.resolve()) for extension, path in paths.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Chart specification JSON")
    parser.add_argument("--output", type=Path, required=True, help="Output base path without extension")
    args = parser.parse_args()
    try:
        result = render(json.loads(args.input.read_text(encoding="utf-8")), args.output)
    except (ValueError, KeyError, TypeError, FileNotFoundError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False))
