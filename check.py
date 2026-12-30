import argparse
import json
import sys
from pathlib import Path


def reject_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def check(path, required, unique_key):
    seen = {}
    rows = errors = 0
    with path.open("rb") as source:
        for number, line in enumerate(source, 1):
            try:
                row = json.loads(line.decode("utf-8"), parse_constant=reject_constant)
                if not isinstance(row, dict):
                    raise ValueError("expected a JSON object")
            except RecursionError:
                print(f"{path.name}:{number}: JSON nesting too deep", file=sys.stderr)
                errors += 1
                continue
            except (UnicodeError, ValueError) as exc:
                print(f"{path.name}:{number}: {exc}", file=sys.stderr)
                errors += 1
                continue
            rows += 1
            missing = [key for key in required if key not in row]
            if missing:
                print(f"{path.name}:{number}: missing fields: {', '.join(missing)}", file=sys.stderr)
                errors += 1
            if unique_key is not None:
                value = row.get(unique_key)
                if type(value) not in (str, int) or value == "":
                    print(f"{path.name}:{number}: {unique_key} must be a nonempty string or integer", file=sys.stderr)
                    errors += 1
                elif value in seen:
                    print(f"{path.name}:{number}: duplicate {unique_key} (first seen at line {seen[value]})", file=sys.stderr)
                    errors += 1
                else:
                    seen[value] = number
    print(f"{rows} object row(s), {errors} error(s)")
    return int(bool(errors))


def main():
    parser = argparse.ArgumentParser(description="Check a UTF-8 JSONL file without modifying it.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--required", action="append", default=[], metavar="FIELD",
                        help="Require a key on every object (repeat for more keys).")
    parser.add_argument("--unique", metavar="FIELD",
                        help="Require a distinct nonempty string or integer ID per object.")
    args = parser.parse_args()
    try:
        return check(args.file, list(dict.fromkeys(args.required)), args.unique)
    except OSError as exc:
        print(f"Cannot read {args.file.name}: {exc.strerror}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
