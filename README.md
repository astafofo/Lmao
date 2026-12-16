# csvflow

A compact, dependency-free command-line toolkit for common CSV transformations. Commands read a header row and write results to a separate output file.

## Features

- Merge files with matching headers
- Filter by text, equality, or numeric comparison
- Sort by text or numeric values
- Select columns and remove duplicate rows

## Requirements

Python 3.9 or newer; no third-party packages.

## Installation

No installation is required. Run `main.py` with Python.

## Usage

```bash
python main.py --help
python main.py merge jan.csv feb.csv -o year.csv
python main.py filter data.csv --column score --op gt --value 80 -o high-scores.csv
python main.py sort data.csv --column date --descending -o newest.csv
python main.py select data.csv --columns name score -o subset.csv
python main.py dedupe data.csv --columns email -o unique.csv
```

## Migration note

This replaces the previous `Lmao` project with CSV processing utilities. Existing commits remain in history; previous releases, if any, are unchanged.

## Author

Astafofo — [GitHub](https://github.com/astafofo) · [Website](https://astafofo-site.vercel.app)
