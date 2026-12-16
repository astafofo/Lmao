"""Merge, filter, sort, select, and deduplicate CSV files."""

import argparse
import csv
import operator
import sys


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames:
            raise ValueError(f"{path}: missing CSV header")
        if len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"{path}: duplicate column names")
        return reader.fieldnames, list(reader)


def write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} row(s) to {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    merge = commands.add_parser("merge", help="append CSV files with identical headers")
    merge.add_argument("inputs", nargs="+")
    merge.add_argument("-o", "--output", required=True)
    filt = commands.add_parser("filter", help="keep rows matching a condition")
    filt.add_argument("input")
    filt.add_argument("--column", required=True)
    filt.add_argument("--op", choices=("eq", "ne", "contains", "gt", "lt"), default="eq")
    filt.add_argument("--value", required=True)
    filt.add_argument("-o", "--output", required=True)
    sort = commands.add_parser("sort", help="sort rows by a column")
    sort.add_argument("input")
    sort.add_argument("--column", required=True)
    sort.add_argument("--numeric", action="store_true")
    sort.add_argument("--descending", action="store_true")
    sort.add_argument("-o", "--output", required=True)
    select = commands.add_parser("select", help="keep selected columns")
    select.add_argument("input")
    select.add_argument("--columns", nargs="+", required=True)
    select.add_argument("-o", "--output", required=True)
    dedupe = commands.add_parser("dedupe", help="remove duplicate rows")
    dedupe.add_argument("input")
    dedupe.add_argument("--columns", nargs="+", help="columns used as the unique key")
    dedupe.add_argument("-o", "--output", required=True)
    args = parser.parse_args()

    try:
        if args.command == "merge":
            headers, rows = read_csv(args.inputs[0])
            for path in args.inputs[1:]:
                other_headers, other_rows = read_csv(path)
                if other_headers != headers:
                    raise ValueError(f"{path}: header does not match the first input")
                rows.extend(other_rows)
        else:
            headers, rows = read_csv(args.input)
            if args.command == "filter":
                if args.column not in headers:
                    raise ValueError(f"unknown column: {args.column}")
                if args.op in ("gt", "lt"):
                    try:
                        target = float(args.value)
                        compare = operator.gt if args.op == "gt" else operator.lt
                        rows = [r for r in rows if compare(float(r[args.column]), target)]
                    except (TypeError, ValueError) as error:
                        raise ValueError("numeric comparisons require numeric values in the column and --value") from error
                else:
                    checks = {
                        "eq": lambda value: value == args.value,
                        "ne": lambda value: value != args.value,
                        "contains": lambda value: args.value in value,
                    }
                    rows = [r for r in rows if checks[args.op](r.get(args.column) or "")]
            elif args.command == "sort":
                if args.column not in headers:
                    raise ValueError(f"unknown column: {args.column}")
                if args.numeric:
                    try:
                        rows.sort(key=lambda row: float(row[args.column]), reverse=args.descending)
                    except (TypeError, ValueError) as error:
                        raise ValueError(f"column {args.column!r} contains a non-numeric value") from error
                else:
                    rows.sort(key=lambda row: row[args.column].casefold(), reverse=args.descending)
            elif args.command == "select":
                if not args.columns or any(column not in headers for column in args.columns):
                    raise ValueError("select columns must exist in the input")
                if len(set(args.columns)) != len(args.columns):
                    raise ValueError("select columns must be unique")
                headers = args.columns
            elif args.command == "dedupe":
                keys = args.columns or headers
                if any(column not in headers for column in keys):
                    raise ValueError("dedupe columns must exist in the input")
                seen = set()
                unique = []
                for row in rows:
                    key = tuple(row[column] for column in keys)
                    if key not in seen:
                        seen.add(key)
                        unique.append(row)
                rows = unique
        write_csv(args.output, headers, rows)
    except (OSError, csv.Error, ValueError) as error:
        print(f"csvflow: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
