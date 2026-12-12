import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    datasets_dir = script_dir.parents[1] / "_datasets"
    source_path = datasets_dir / "judged-data.json"
    output_path = datasets_dir / "judged-rate-data.json"

    with source_path.open(encoding="utf-8") as file:
        records = json.load(file)

    counts_by_period: dict[tuple[int, int], list[int]] = defaultdict(lambda: [0, 0])
    latest_date = None
    for record in records:
        date = datetime.strptime(record["Date"], "%Y/%m/%d")
        latest_date = date if latest_date is None else max(latest_date, date)
        half = 1 if date.month <= 6 else 2
        counts = counts_by_period[(date.year, half)]
        counts[0] += int(record["CertifiedCount"])
        counts[1] += int(record["RepudiationCount"])

    if latest_date is None:
        raise ValueError(f"No judged records found in {source_path}")

    data = []
    for (year, half), (certified_count, repudiation_count) in sorted(counts_by_period.items()):
        total_count = certified_count + repudiation_count
        if total_count == 0:
            raise ValueError(f"No judged cases found for {year} H{half}")

        data.append({
            "period": f"{year}年{'前半' if half == 1 else '後半'}",
            "certified_count": certified_count,
            "repudiation_count": repudiation_count,
            "total_count": total_count,
            "certified_rate": round(certified_count / total_count * 100, 2),
        })

    result = {
        "latest_date": latest_date.strftime("%Y/%m/%d"),
        "data": data,
    }
    with output_path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
