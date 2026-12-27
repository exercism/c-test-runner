#!/usr/bin/env python3

import json
from pathlib import Path
import re
import sys


rgx_testnames = re.compile(r"\n\s*RUN_TEST\([\n\r\s]*([^)]+)\);")
last_test_name = {}
FEATURES = {"tests": ["results_per_test"]}


def get_last_test_name(filepath):
    if filepath not in last_test_name:
        last_test_name[filepath] = rgx_testnames.findall(
            Path(filepath).read_text())[-1]
    return last_test_name[filepath]


def truncate(text, maxlength=500):
    if len(text) > maxlength:
        text = f"{text[:maxlength]}\nOutput was truncated. Please limit to {maxlength} chars."
    return text


def process_results(filepath):
    output = {"features": FEATURES, "status": "pass", "message": None, "tests": []}
    pattern = r"(?m)^.*?((?P<file>test_.*\.c):\d+:(?P<name>\w+):(?:\033\[\d+m)?(?P<status>PASS|FAIL)(?:\033\[\d+m)?(?:: (?P<message>.*))?)$"
    text = filepath.read_text()
    # remove text "Compiling tests.out"
    text = text[20:]
    for match in re.finditer(pattern, text):
        full_line, source_file, name, status, message = match.groups()
        case = {"name": name, "status": status.lower()}
        if status == "FAIL":
            output["status"] = "fail"
        if message:
            case["message"] = message
        output_text, _, text = text.partition(f"{full_line}\n")
        if output_text:
            case["output"] = truncate(output_text)
        output["tests"].append(case)
        if name == get_last_test_name(source_file):
            break
    else:
        output["status"] = "error"
        output["message"] = text
    return output


def write_output_file(filename, output):
    with filename.open("w") as f:
        json.dump(output, f, indent=2)
        f.write("\n")


def main():
    # Read the one argument from sys.argv. Importing argparse costs about 35 ms on each run.
    results_file = Path(sys.argv[1])
    output = process_results(results_file)
    output_file = results_file.with_suffix(".json")
    write_output_file(output_file, output)


if __name__ == "__main__":
    main()
