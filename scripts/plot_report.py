"""Recreate the financial report figures from the normalized annual data."""

import argparse
import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.setdefault("MPLCONFIGDIR", "/tmp/financial-analytics-matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import MaxNLocator
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
YEARS = (2024, 2025, 2026)
HISTORY = tuple(range(2017, 2027))
COLORS = ("#3158bd", "#13867b", "#748198")
REPORT_KEYS = (
    "segment_productivity_revenue",
    "segment_intelligent_cloud_revenue",
    "segment_personal_computing_revenue",
    "operating_cash_flow",
    "capital_expenditure",
)
HISTORY_SERIES = (("revenue", "营业收入"), ("operating_income", "营业利润"), ("net_income", "净利润"))


def read_values(path, years, keys):
    with path.open(newline="", encoding="utf-8-sig") as source:
        values = {
            (int(row["year"]), row["key"]): int(row["value"]) / 1_000_000_000
            for row in csv.DictReader(source)
            if row["key"] in keys and row["value"] and int(row["year"]) in years
        }
    return {key: [values[year, key] for year in years] for key in keys}


def chart(values, series, title, file):
    figure, axis = plt.subplots(figsize=(8.2, 3.75), dpi=180)
    figure.subplots_adjust(left=.099, right=.972, top=.775, bottom=.15)
    figure.text(.095, .94, title, fontsize=14.5, weight="bold", color="#1b2b45")
    width = .24
    for group, (key, label) in enumerate(series):
        positions = [index + (group - 1) * width for index in range(len(YEARS))]
        bars = axis.bar(positions, values[key], width=width * .9, label=label, color=COLORS[group], zorder=3)
        axis.bar_label(bars, fmt="%.1f", padding=3, color="#20324b", fontsize=8.5)

    maximum = max(value for key, _ in series for value in values[key])
    axis.set_ylim(0, maximum * 1.18)
    axis.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    axis.set_ylabel("十亿美元", fontsize=9, color="#506481")
    axis.set_xticks(range(len(YEARS)), labels=[f"FY{year}" for year in YEARS])
    axis.tick_params(length=0, labelcolor="#506481", labelsize=9)
    axis.set_xlim(-.56, len(YEARS) - .44)
    axis.grid(axis="y", color="#dfe7f2", linewidth=.7)
    axis.spines[:].set_visible(False)
    axis.legend(loc="lower left", bbox_to_anchor=(-.01, 1.005), ncols=3, frameon=False,
                labelcolor="#344c69", fontsize=9, handlelength=1.05, columnspacing=1.4)
    figure.savefig(file, facecolor="white")
    plt.close(figure)


def plot_history(path, output):
    keys = [key for key, _ in HISTORY_SERIES]
    values = read_values(path, HISTORY, keys)
    figure, axis = plt.subplots(figsize=(8.2, 3.75), dpi=180)
    figure.subplots_adjust(left=.099, right=.972, top=.775, bottom=.15)
    figure.text(.095, .94, "十年间营收与营业利润连续上升", fontsize=14.5, weight="bold", color="#1b2b45")
    for color, (key, label) in zip(COLORS, HISTORY_SERIES, strict=True):
        axis.plot(HISTORY, values[key], color=color, label=label, marker="o", linewidth=2, markersize=3.4)

    axis.annotate("FY2018\n税法调整影响净利润", xy=(2018, values["net_income"][1]), xytext=(2017, 195),
                  fontsize=8.5, color="#344c69", arrowprops={"arrowstyle": "-", "color": "#748198"})
    axis.set_ylim(0, 370)
    axis.set_xlim(2016.65, 2026.35)
    axis.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    axis.set_ylabel("十亿美元", fontsize=9, color="#506481")
    axis.set_xticks(HISTORY, labels=[str(year) for year in HISTORY])
    axis.tick_params(length=0, labelcolor="#506481", labelsize=9)
    axis.grid(axis="y", color="#dfe7f2", linewidth=.7)
    axis.spines[:].set_visible(False)
    axis.legend(loc="lower left", bbox_to_anchor=(-.01, 1.005), ncols=3, frameon=False,
                labelcolor="#344c69", fontsize=9, columnspacing=1.4)
    figure.savefig(output, facecolor="white")
    plt.close(figure)


def render(input_path, output_dir, family):
    plt.rcParams["font.family"] = family
    plt.rcParams["axes.unicode_minus"] = False
    values = read_values(input_path, YEARS, REPORT_KEYS)
    values["free_cash_flow"] = [
        cash - capex for cash, capex in zip(values["operating_cash_flow"], values["capital_expenditure"], strict=True)
    ]
    output_dir.mkdir(parents=True, exist_ok=True)
    plot_history(input_path, output_dir / "report-history.png")
    chart(values, (
        ("segment_productivity_revenue", "生产力与业务流程"),
        ("segment_intelligent_cloud_revenue", "智能云"),
        ("segment_personal_computing_revenue", "更多个人计算"),
    ), "智能云贡献了最大的收入增量", output_dir / "report-segments.png")
    chart(values, (
        ("operating_cash_flow", "经营活动现金流"),
        ("capital_expenditure", "现金资本开支"),
        ("free_cash_flow", "自由现金流"),
    ), "现金资本开支的增量超过经营现金流", output_dir / "report-cash.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "public/data/normalized.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "docs/figures")
    parser.add_argument("--font", type=Path, default=Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
                        help="Simplified Chinese font file, or the standard Noto CJK collection")
    args = parser.parse_args()

    with TemporaryDirectory() as temporary:
        font_path = args.font
        if font_path.suffix.lower() == ".ttc":
            with TTFont(font_path, fontNumber=2) as simplified_chinese:
                font_path = Path(temporary) / "noto-sans-cjk-sc.otf"
                simplified_chinese.save(font_path)
        font_manager.fontManager.addfont(font_path)
        family = font_manager.FontProperties(fname=font_path).get_name()
        render(args.source, args.output, family)


if __name__ == "__main__":
    main()
