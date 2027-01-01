"""Read a CSV locally and report missing or conflicting SKU records. Python 3.10+."""
import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
import sys


@dataclass(frozen=True)
class Issue:
    record: int
    kind: str
    earlier: int | None = None

    def __str__(self):
        source = "" if self.earlier is None else f"（首次出现在记录 {self.earlier}）"
        return f"记录 {self.record} · {self.kind}{source}"


def check(stream, key="SKU"):
    """Record numbers count the header, even when a quoted value spans lines."""
    reader = csv.reader(stream, strict=True)
    header = [v.strip() for v in next(reader, [])]
    if not header or not all(header) or len(set(header)) != len(header):
        raise ValueError("需要非空且不重名的表头。")
    if key not in header:
        raise ValueError("找不到编号列，请用 --column 指定表头名称。")
    index = header.index(key)
    seen = {}
    issues = []
    for i, row in enumerate(reader, start=2):
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(f"记录 {i} 的列数与表头不一致。")
        values = tuple(v.strip() for v in row)
        code = values[index]
        if not code:
            issues.append(Issue(i, "缺少编号"))
        elif code in seen:
            first, previous = seen[code]
            kind = "整行重复" if values == previous else "同号不同内容"
            issues.append(Issue(i, kind, first))
        else:
            seen[code] = i, values
    return issues


def main():
    parser = argparse.ArgumentParser(description="本地检查 CSV 的商品编号，保留原表。")
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--column", default="SKU", help="商品编号所在列的表头")
    args = parser.parse_args()
    try:
        with args.csv_file.open("r", encoding="utf-8-sig", newline="") as stream:
            issues = check(stream, args.column)
    except (ValueError, csv.Error, OSError) as err:
        print(f"未完成检查 · {err}", file=sys.stderr)
        return 2
    for issue in issues:
        print(issue)
    print(f"发现 {len(issues)} 条需要复核的记录。")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
