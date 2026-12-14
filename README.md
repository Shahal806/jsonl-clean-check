# JSONL Clean Check

Check a JSON Lines export before importing it. The checker reads one line at a time, reports line numbers, and never edits the input. Requires Python 3.7 or later; no additional packages.

```sh
python check.py records.jsonl
python check.py records.jsonl --required title --required rating --unique id
```

Each line must contain one UTF-8 JSON object. Blank lines are errors. Repeat `--required` to check for multiple keys; a key can be present with a null value. `--unique` requires a nonempty string or integer, reports the first matching line for a duplicate, and treats `1` and `"1"` as distinct. Unique IDs are held in memory while checking.

Exit codes: 0 means no errors, 1 means some lines failed validation, and 2 means the file could not be read or the arguments were invalid.
