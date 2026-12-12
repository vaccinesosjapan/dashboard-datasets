"""Run with: uv run --with matplotlib python try-scripts/_sum-certified-reports-by-repudiation-reason.py"""

import json
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager


script_dir = Path(__file__).resolve().parent
data_path = script_dir.parent / "_datasets" / "certified-reports.json"
with data_path.open(encoding="utf-8") as file:
    reports = json.load(file)

available_fonts = {font.name for font in font_manager.fontManager.ttflist}
for font_name in ("Meiryo", "Yu Gothic", "MS Gothic", "Noto Sans JP"):
    if font_name in available_fonts:
        plt.rcParams["font.family"] = font_name
        break

denied_reports = [
    report for report in reports if report.get("judgment_result") == "否認"
]
reason_counts = Counter()
multiple_reason_cases = 0

for report in denied_reports:
    reasons = report.get("reasons_for_repudiation")
    if isinstance(reasons, list) and reasons:
        reason_counts[str(reasons[0])] += 1
        multiple_reason_cases += len(reasons) > 1
    else:
        reason_counts["未記載"] += 1

ordered_reasons = sorted(reason_counts.items(), key=lambda item: (-item[1], item[0]))
labels = [reason for reason, _ in ordered_reasons]
counts = [count for _, count in ordered_reasons]
total_denied = len(denied_reports)

print(f"否認案件: {total_denied}件（複数理由あり: {multiple_reason_cases}件）")
for reason, count in ordered_reasons:
    print(f"{reason}\t{count}\t{count / total_denied * 100:.2f}%")

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(labels, counts)
ax.invert_yaxis()
ax.set_xlim(0, max(counts) * 1.25)
ax.set_xlabel("件数")
ax.set_title(f"否認理由の内訳（全{total_denied}件、各案件の1つ目の理由）")
ax.bar_label(
    bars,
    labels=[
        f"{count:,}件 ({count / total_denied * 100:.2f}%)" for count in counts
    ],
    padding=3,
)
ax.grid(axis="x", alpha=0.3)
fig.tight_layout()

output_path = script_dir / "certified-reports-repudiation-reasons.png"
fig.savefig(output_path, dpi=180)
print(f"グラフを保存しました: {output_path}")
