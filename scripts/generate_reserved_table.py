#!/usr/bin/env python3
"""Generate the section 3.2.8 reserved-tag tables from docs/source/_static/reserved_tags.json.

The block between ``<!-- reserved-tags:begin -->`` and ``<!-- reserved-tags:end -->`` in
``docs/source/03_HED_formats.md`` is rewritten from the JSON file, so the prose and the file that
validators load cannot disagree. The script also checks the file itself: every row has every key
with the right type, each row's name matches its key, the subgroup limits and the value limits
are consistent, every
``otherAllowedNonDefTags`` name is another row, every ``ERROR_CODE`` is a heading of
``Appendix_B.md``, every row field is documented in the Appendix A.6 field table and nothing else
is, every ``secondaryWith`` name is an allowed companion that is not secondary in turn,
every ``valueForms`` entry names a known form, the top-level keys are exactly those that the
A.6.1 layout lists, ``fileVersion`` has the form X.Y.Z, and ``specificationVersion`` equals the
version in ``pyproject.toml``.

Usage (from the repository root, standard library only):

    python scripts/generate_reserved_table.py           # rewrite the tables
    python scripts/generate_reserved_table.py --check   # exit 1 if the tables or the file are off

CI runs ``--check`` (.github/workflows/reserved-tags.yaml).
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = REPO_ROOT / "docs" / "source" / "_static" / "reserved_tags.json"
MARKDOWN_PATH = REPO_ROOT / "docs" / "source" / "03_HED_formats.md"
APPENDIX_A_PATH = REPO_ROOT / "docs" / "source" / "Appendix_A.md"
APPENDIX_B_PATH = REPO_ROOT / "docs" / "source" / "Appendix_B.md"
PYPROJECT_PATH = REPO_ROOT / "pyproject.toml"
APPENDIX_A_SECTION = "## A.6. Reserved tags file"
APPENDIX_A_LAYOUT = "### A.6.1. File layout"
TOP_KEYS = ("title", "description", "specificationVersion", "fileVersion", "tags", "valueForms")
BEGIN = "<!-- reserved-tags:begin -->"
END = "<!-- reserved-tags:end -->"

BOOLEAN_KEYS = (
    "noExtension",
    "requireValue",
    "tagGroup",
    "topLevelTagGroup",
    "requiresDef",
    "requiresTimeline",
    "allowSpliceInGroup",
)
OPTIONAL_KEYS = ("secondaryWith",)
REQUIRED_KEYS = (
    "name",
    *BOOLEAN_KEYS,
    "minValue",
    "maxValue",
    "minNonDefSubgroups",
    "maxNonDefSubgroups",
    "otherAllowedNonDefTags",
    "ERROR_CODE",
)
SECOND_PARTS = {
    "placeholder": ("`name` or `name/#`", "only `#`, present exactly when the definition's contents hold one `#`"),
    "placeholderValue": (
        "`name` or `name/value`",
        "the value of the definition's placeholder, checked against that placeholder tag's value class "
        "and units; present exactly when the definition has a placeholder",
    ),
}


def is_count(value):
    """True for a non-negative integer; JSON true and false are not counts."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def is_limit(value):
    """True for null or a finite number; JSON true and false, NaN and the infinities are not limits.

    Python's json module reads the literals NaN and Infinity, and a number too large for a float (1e999),
    as non-finite floats. NaN passes every comparison of two limits and an infinite limit excludes every value.
    """
    if value is None:
        return True
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def is_name_list(value):
    """True for a list of strings."""
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def load_data():
    with open(JSON_PATH, encoding="utf-8") as fp:
        return json.load(fp)


def check_versions(data):
    """The top-level keys are TOP_KEYS; fileVersion is X.Y.Z; specificationVersion is pyproject's."""
    problems = []
    missing = [k for k in TOP_KEYS if k not in data]
    extra = [k for k in data if k not in TOP_KEYS]
    if missing:
        problems.append(f"top level: missing {missing}")
    if extra:
        problems.append(f"top level: unknown keys {extra}")
    file_version = data.get("fileVersion")
    if not isinstance(file_version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", file_version):
        problems.append(f"fileVersion: {file_version!r} is not of the form X.Y.Z")
    match = re.search(r'^version\s*=\s*"([^"]+)"', PYPROJECT_PATH.read_text(encoding="utf-8"), re.M)
    expected = match.group(1) if match else None
    if data.get("specificationVersion") != expected:
        problems.append(
            f"specificationVersion: {data.get('specificationVersion')!r} differs from pyproject.toml {expected!r}"
        )
    return problems


def check_file(data):
    """Return a list of problems with the JSON file (empty when sound)."""
    problems = check_versions(data)
    codes = set(re.findall(r"^#+ ([A-Z_]+)\\?\*?\s*$", APPENDIX_B_PATH.read_text(encoding="utf-8"), re.M))
    tags = data.get("tags", {})
    for key, row in tags.items():
        where = f"tags.{key}"
        missing = [k for k in REQUIRED_KEYS if k not in row]
        extra = [k for k in row if k not in REQUIRED_KEYS and k not in OPTIONAL_KEYS]
        if missing:
            problems.append(f"{where}: missing {missing}")
        if extra:
            problems.append(f"{where}: unknown keys {extra}")
        if missing:
            continue
        if row["name"] != key:
            problems.append(f"{where}: name {row['name']!r} differs from its key")
        for k in BOOLEAN_KEYS:
            if not isinstance(row[k], bool):
                problems.append(f"{where}.{k}: not a boolean")
        low, high = row["minNonDefSubgroups"], row["maxNonDefSubgroups"]
        low_ok = is_count(low)
        if not low_ok:
            problems.append(f"{where}.minNonDefSubgroups: not a non-negative integer")
        if high is not None and not is_count(high):
            problems.append(f"{where}.maxNonDefSubgroups: not null or a non-negative integer")
        elif high is not None and low_ok and high < low:
            problems.append(f"{where}.maxNonDefSubgroups: less than the minimum")
        least, greatest = row["minValue"], row["maxValue"]
        limits_ok = True
        for field, limit in (("minValue", least), ("maxValue", greatest)):
            if not is_limit(limit):
                problems.append(f"{where}.{field}: not null or a finite number")
                limits_ok = False
            elif limit is not None and row["requireValue"] is False:
                problems.append(f"{where}.{field}: a limit on a tag that takes no value")
        if limits_ok and least is not None and greatest is not None and greatest < least:
            problems.append(f"{where}.maxValue: less than minValue")
        lists_ok = True
        for field in ("otherAllowedNonDefTags", "secondaryWith"):
            if field in row and not is_name_list(row[field]):
                problems.append(f"{where}.{field}: not an array of tag names")
                lists_ok = False
        if not lists_ok:
            continue
        for other in row["otherAllowedNonDefTags"]:
            if other not in tags:
                problems.append(f"{where}.otherAllowedNonDefTags: {other!r} is not a row")
        if row["ERROR_CODE"] not in codes:
            problems.append(f"{where}.ERROR_CODE: {row['ERROR_CODE']!r} is not a heading of Appendix_B.md")
        for other in row.get("secondaryWith", []):
            if other not in row["otherAllowedNonDefTags"]:
                problems.append(f"{where}.secondaryWith: {other!r} is not in otherAllowedNonDefTags")
            elif tags.get(other, {}).get("secondaryWith"):
                problems.append(f"{where}.secondaryWith: {other!r} is itself secondary, so it cannot govern a group")
    for key, form in data.get("valueForms", {}).items():
        if form.get("secondPart") not in SECOND_PARTS:
            problems.append(f"valueForms.{key}.secondPart: expected one of {sorted(SECOND_PARTS)}")
    problems += check_documented()
    return problems


def check_documented():
    """Every row field must have a row in the Appendix A.6 field table, and no other field may."""
    text = APPENDIX_A_PATH.read_text(encoding="utf-8")
    if APPENDIX_A_SECTION not in text:
        return [f"Appendix_A.md: section {APPENDIX_A_SECTION!r} not found"]
    section = text[text.index(APPENDIX_A_SECTION) :]
    following = re.search(r"^## ", section[len(APPENDIX_A_SECTION) :], re.M)
    if following:
        section = section[: len(APPENDIX_A_SECTION) + following.start()]
    documented = set(re.findall(r"^\| `([A-Za-z_]+)` +\|", section, re.M))
    fields = set(REQUIRED_KEYS) | set(OPTIONAL_KEYS)
    problems = [f"Appendix_A.md A.6: field {f!r} is not documented" for f in sorted(fields - documented)]
    problems += [f"Appendix_A.md A.6: documents {f!r}, which the file does not have" for f in sorted(documented - fields)]
    if APPENDIX_A_LAYOUT not in section:
        return problems + [f"Appendix_A.md: subsection {APPENDIX_A_LAYOUT!r} not found"]
    layout = section[section.index(APPENDIX_A_LAYOUT) + len(APPENDIX_A_LAYOUT) :]
    following = re.search(r"^### ", layout, re.M)
    if following:
        layout = layout[: following.start()]
    # Only the first bullet list of the subsection is the key list; later lists define fields.
    first_list = re.search(r"(?:^- .*\n)+", layout, re.M)
    heads = re.findall(r"^- (.*?):", first_list.group(0), re.M) if first_list else []
    listed = {name for head in heads for name in re.findall(r"`([A-Za-z_]+)`", head)}
    problems += [f"Appendix_A.md A.6.1: key {k!r} is not listed" for k in TOP_KEYS if k not in listed]
    problems += [f"Appendix_A.md A.6.1: lists {k!r}, which the file does not have" for k in sorted(listed - set(TOP_KEYS))]
    return problems


def yes_no(value):
    return "yes" if value else "no"


def tag_list(names):
    return ", ".join(f"`{t}`" for t in names) or "none"


def render_table(header, rows):
    """Render a markdown table, aligned the way mdformat aligns it."""
    widths = [max(len(header[i]), *(len(r[i]) for r in rows)) for i in range(len(header))]
    lines = [
        "| " + " | ".join(h.ljust(w) for h, w in zip(header, widths)) + " |",
        "| " + " | ".join("-" * w for w in widths) + " |",
    ]
    lines += ["| " + " | ".join(c.ljust(w) for c, w in zip(row, widths)) + " |" for row in rows]
    return "\n".join(lines)


def render_block(data):
    tags = data["tags"]
    rows = []
    for key, row in tags.items():
        high = row["maxNonDefSubgroups"]
        rows.append(
            (
                f"`{key}`",
                yes_no(row["requireValue"]),
                yes_no(row["requiresDef"]),
                tag_list(row["otherAllowedNonDefTags"]),
                str(row["minNonDefSubgroups"]),
                "no limit" if high is None else str(high),
                yes_no(row["requiresTimeline"]),
                yes_no(row["allowSpliceInGroup"]),
            )
        )
    header = ("Tag", "Value", "Anchor", "Other tags", "Min groups", "Max groups", "Timeline only", "{ } allowed")
    parts = []
    common = []
    if all(r["noExtension"] for r in tags.values()):
        common.append("MUST NOT be extended")
    if all(r["tagGroup"] and r["topLevelTagGroup"] for r in tags.values()):
        common.append("MUST appear in a top-level tag group")
    if common:
        parts.append("Every tag in the following table " + " and ".join(common) + ".")
    parts.append(render_table(header, rows))
    forms = data.get("valueForms", {})
    if forms:
        form_rows = [
            (f"`{key}`", SECOND_PARTS[f["secondPart"]][0], SECOND_PARTS[f["secondPart"]][1])
            for key, f in forms.items()
        ]
        parts.append("Tags whose value has two parts:")
        parts.append(render_table(("Tag", "Value", "After the name"), form_rows))
    return "\n\n".join(parts)


def render_markdown(data, text):
    """Return the markdown with the block between the markers regenerated."""
    begin = text.index(BEGIN) + len(BEGIN)
    end = text.index(END)
    return text[:begin] + "\n\n" + render_block(data) + "\n\n" + text[end:]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--check", action="store_true", help="do not write; fail if anything is stale or unsound")
    args = parser.parse_args(argv)

    data = load_data()
    problems = check_file(data)
    for problem in problems:
        print(problem)

    current = MARKDOWN_PATH.read_text(encoding="utf-8")
    if BEGIN not in current or END not in current:
        print(f"{MARKDOWN_PATH}: markers {BEGIN} / {END} not found")
        return 1
    if problems:
        print("reserved tags: FAILED")
        return 1
    rendered = render_markdown(data, current)
    stale = rendered != current
    if args.check:
        if stale:
            print(f"{MARKDOWN_PATH.relative_to(REPO_ROOT)}: tables are stale; run scripts/generate_reserved_table.py")
        print("reserved tags: FAILED" if stale else "reserved tags: OK")
        return 1 if stale else 0
    if stale:
        MARKDOWN_PATH.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"wrote {MARKDOWN_PATH.relative_to(REPO_ROOT)}")
    else:
        print("tables already current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
