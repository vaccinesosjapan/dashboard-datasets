# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib"]
# ///

import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    data_path = script_dir.parent / "_datasets" / "judged-data.json"

    with data_path.open(encoding="utf-8") as file:
        records = json.load(file)

    dated_records = [
        (datetime.strptime(record["Date"], "%Y/%m/%d"), record)
        for record in records
    ]
    latest_date = max(date for date, _ in dated_records)

    counts_by_period: dict[tuple[int, int], list[int]] = defaultdict(lambda: [0, 0])
    for date, record in dated_records:
        half = 1 if date.month <= 6 else 2
        counts = counts_by_period[(date.year, half)]
        counts[0] += int(record["CertifiedCount"])
        counts[1] += int(record["RepudiationCount"])

    periods = sorted(counts_by_period)
    labels = [
        f"{year}年{'前半' if half == 1 else '後半'}"
        for year, half in periods
    ]
    rates = [
        certified / (certified + repudiated) * 100
        for certified, repudiated in (counts_by_period[period] for period in periods)
    ]
    totals = [sum(counts_by_period[period]) for period in periods]

    available_fonts = {font.name for font in font_manager.fontManager.ttflist}
    for font_name in ("Meiryo", "Yu Gothic", "MS Gothic", "Noto Sans JP"):
        if font_name in available_fonts:
            plt.rcParams["font.family"] = font_name
            break

    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.bar(labels, rates)
    ax.set_xlabel(
        f"期間（{latest_date:%Y/%m/%d}まで使用）",
        fontweight="bold",
    )
    ax.set_ylabel("認定比率 (%)", fontweight="bold")
    ax.set_ylim(0, 110)
    ax.set_yticks(range(0, 101, 20))
    ax.set_title("半年ごとの認定比率（件数合計から算出）", fontweight="bold")
    ax.bar_label(
        bars,
        labels=[
            f"{rate:.1f}%\n総件数 {total:,}件"
            for rate, total in zip(rates, totals)
        ],
        padding=4,
        fontsize=9,
    )
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()

    output_path = script_dir / "certified-rate-half-year-average.png"
    fig.savefig(output_path, dpi=180)
    plt.close(fig)

    print("期間\t認定件数合計\t否認件数合計\t認定比率")
    for period, label, rate in zip(periods, labels, rates):
        certified, repudiated = counts_by_period[period]
        print(f"{label}\t{certified}\t{repudiated}\t{rate:.2f}%")
    print(f"グラフを保存しました: {output_path}")


if __name__ == "__main__":
    main()
