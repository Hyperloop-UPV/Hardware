#!/usr/bin/env python3
"""LCU_H12 Phase 2, step 1: verify that every BOM part resolves to a usable symbol and footprint.

Inputs:
    lib/library.json              the mapping (hand written, reviewed)
    bom/lcu_h12.bom.json          the part list, so nothing can be forgotten
    /usr/share/kicad/{symbols,footprints}   the KiCad 10 system libraries
    libraries/                    the shared HL UPV libraries

Outputs (docs/phase2/generated/):
    library-status.md             one row per part: symbol, footprint, pin/pad counts, status
    library-gaps.md               what is missing and what it is waiting for

The pin/pad cross-check is the point of the exercise: a symbol with 48 pins against a
footprint with 49 pads, or a pad named "SH" that no pin maps to, is the kind of error that
survives review and fails at assembly.

Usage:
    python lib/build.py            # verify and regenerate
    python lib/build.py --check    # exit 1 if anything is red
"""

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# The shared HL UPV libraries live at the repository root, not under the board folder:
# the project's sym-lib-table points at ${KIPRJMOD}/../../libraries/..., i.e. H12/LCU -> repo.
REPO = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(ROOT, "docs", "phase2", "generated")

SYM_DIR = "/usr/share/kicad/symbols"
FP_DIR = "/usr/share/kicad/footprints"


# --------------------------------------------------------------------------
# Minimal S-expression reader. KiCad files are pure S-expressions, so this is
# all that stands between us and the pin numbers.
# --------------------------------------------------------------------------

TOKEN = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def parse(text):
    tokens = TOKEN.findall(text)
    stack, current = [], []
    for token in tokens:
        if token == "(":
            stack.append(current)
            current = []
        elif token == ")":
            if not stack:
                raise ValueError("unbalanced")
            parent = stack.pop()
            parent.append(current)
            current = parent
        else:
            if token.startswith('"'):
                token = token[1:-1].replace('\\"', '"').replace("\\\\", "\\")
            current.append(token)
    return current[0] if current else []


def head(node):
    return node[0] if isinstance(node, list) and node else None


def children(node, name):
    return [c for c in node if isinstance(c, list) and head(c) == name]


def find_symbol(tree, name):
    """Top-level symbol definition by name, ignoring unit sub-symbols."""
    for node in tree:
        if head(node) == "symbol" and len(node) > 1 and node[1] == name:
            return node
    return None


def extends_of(symbol_node):
    """Parent symbol name for a derived symbol, or None."""
    for node in symbol_node:
        if head(node) == "extends" and len(node) > 1:
            return node[1]
    return None


def symbol_pins_resolved(tree, name, depth=0):
    """Pin numbers of a symbol, following the (extends "...") chain.

    Much of the KiCad catalogue is aliases: 74AHCT541 has no pins of its own and inherits
    all twenty from 74LS541. Reading only the named symbol reports zero pins and would look
    like a broken library when it is a perfectly good alias.
    """
    if depth > 8:
        return []
    node = find_symbol(tree, name)
    if node is None:
        return []
    numbers = symbol_pins(node)
    parent = extends_of(node)
    if parent:
        numbers += symbol_pins_resolved(tree, parent, depth + 1)
    return numbers


def symbol_pins(symbol_node):
    """All pin numbers declared anywhere inside a symbol, including its units."""
    numbers = []

    def walk(node):
        if not isinstance(node, list):
            return
        if head(node) == "pin":
            for number in children(node, "number"):
                if len(number) > 1:
                    numbers.append(number[1])
        for child in node:
            if isinstance(child, list):
                walk(child)

    walk(symbol_node)
    return numbers


def footprint_pads(footprint_node):
    pads = []
    for node in footprint_node:
        if head(node) == "pad" and len(node) > 1:
            pads.append(node[1])
    return pads


# --------------------------------------------------------------------------
# Resolution
# --------------------------------------------------------------------------

def resolve_symbol(part, spec):
    source = spec["source"]
    sym_dirs = project_lib_dirs("sym-lib-table")
    if spec["lib"] in sym_dirs:
        path = sym_dirs[spec["lib"]]
    elif source in ("official", "generic"):
        path = os.path.join(SYM_DIR, "%s.kicad_sym" % spec["lib"])
    else:
        path = os.path.join(REPO, "libraries", "symbols", "hyperloop.kicad_sym")
    if not os.path.exists(path):
        return None, path, []
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            tree = parse(handle.read())
    except Exception:
        return None, path, []
    node = find_symbol(tree, spec["name"])
    if node is None:
        return None, path, []
    return node, path, symbol_pins_resolved(tree, spec["name"])


def project_lib_dirs(table_name):
    """Map library name -> directory from the project's own lib table.

    A library's *name* need not match its directory: the project declares
    'hyperloop-footprints' pointing at .../hyperloop.pretty. Assuming name == dirname
    silently fails to resolve perfectly valid project footprints.
    """
    out = {}
    table = os.path.join(ROOT, table_name)
    if not os.path.exists(table):
        return out
    try:
        tree = parse(open(table, encoding="utf-8").read())
    except Exception:
        return out
    for node in tree:
        if head(node) != "lib":
            continue
        name = uri = None
        for field in node:
            if isinstance(field, list) and head(field) == "name" and len(field) > 1:
                name = field[1]
            if isinstance(field, list) and head(field) == "uri" and len(field) > 1:
                uri = field[1]
        if name and uri:
            out[name] = uri.replace("${KIPRJMOD}", ROOT)
    return out


def resolve_footprint(spec):
    lib_dirs = project_lib_dirs("fp-lib-table")
    if spec["lib"] in lib_dirs:
        path = os.path.join(lib_dirs[spec["lib"]], "%s.kicad_mod" % spec["name"])
    elif spec["source"] in ("official", "generic"):
        path = os.path.join(FP_DIR, "%s.pretty" % spec["lib"], "%s.kicad_mod" % spec["name"])
    else:
        path = os.path.join(REPO, "libraries", "footprints", "%s.pretty" % spec["lib"],
                            "%s.kicad_mod" % spec["name"])
    if not os.path.exists(path):
        return None, path, []
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            tree = parse(handle.read())
    except Exception:
        return None, path, []
    node = tree[0] if tree and head(tree[0]) == "footprint" else (tree if head(tree) == "footprint" else None)
    return node, path, None


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------

class Report:
    def __init__(self):
        self.rows = []

    def add(self, level, tag, text, detail=""):
        self.rows.append((level, tag, text, detail))

    def failures(self):
        return [r for r in self.rows if r[0] == "FAIL"]

    def count(self, level):
        return sum(1 for r in self.rows if r[0] == level)

    def markdown(self):
        label = {"OK": "OK", "FAIL": "**FAIL**", "WARN": "WARN", "SKIP": "skip"}
        lines = ["| Status | Check | Detail |", "|---|---|---|"]
        for level, tag, text, detail in self.rows:
            lines.append("| %s | `%s` %s | %s |" % (label[level], tag, text, detail))
        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    lib = json.load(open(os.path.join(HERE, "library.json"), encoding="utf-8"))
    if lib.get("schema") != "hl-lib/1.0":
        sys.exit("lib/library.json: unexpected schema %r" % lib.get("schema"))
    bom = json.load(open(os.path.join(ROOT, "bom", "lcu_h12.bom.json"), encoding="utf-8"))

    report = Report()
    rows = []

    # every BOM part must be in the manifest
    missing = [p for p in bom["parts"] if p not in lib["parts"]]
    extra = [p for p in lib["parts"] if p not in bom["parts"]]
    if missing:
        report.add("FAIL", "COVERAGE", "BOM parts with no library entry", ", ".join(missing))
    else:
        report.add("OK", "COVERAGE", "Every BOM part has a library entry", "%d parts" % len(lib["parts"]))
    if extra:
        report.add("WARN", "COVERAGE-EXTRA", "Library entries with no BOM part", ", ".join(extra))

    for part, spec in lib["parts"].items():
        status = spec.get("status", "unknown")
        sym_node, sym_path, sym_pin_numbers = resolve_symbol(part, spec["symbol"])
        fp_node, fp_path, _ = resolve_footprint(spec["footprint"])

        pins, pads = None, None
        if sym_node is not None:
            pins = sym_pin_numbers
        if fp_node is not None:
            pads = footprint_pads(fp_node)

        verdict, detail = "to_create", ""
        if status == "not_used":
            verdict = "not_used"
            detail = "reference only"
        elif sym_node is None and fp_node is None:
            verdict = "missing both"
            detail = "symbol: %s" % spec["symbol"].get("name")
        elif sym_node is None:
            verdict = "missing symbol"
            detail = "%s" % spec["symbol"].get("name")
        elif fp_node is None:
            verdict = "missing footprint"
            detail = "%s" % spec["footprint"].get("name")
        else:
            # pad numbers can be numeric, alphanumeric, or empty for mechanical pads
            pad_numbers = {p for p in pads if p not in ("", None)}
            pin_numbers = set(pins or [])
            only_in_symbol = sorted(pin_numbers - pad_numbers)
            only_in_footprint = sorted(pad_numbers - pin_numbers)
            if not pin_numbers:
                verdict = "symbol has no pins"
            elif only_in_symbol or only_in_footprint:
                verdict = "count mismatch"
                bits = []
                if only_in_symbol:
                    bits.append("pins without pads: %s" % ", ".join(only_in_symbol[:8]))
                if only_in_footprint:
                    bits.append("pads without pins: %s" % ", ".join(only_in_footprint[:8]))
                detail = "%d pins / %d pads. %s" % (len(pin_numbers), len(pad_numbers), "; ".join(bits))
            else:
                verdict = "verified"
                detail = "%d pins / %d pads agree" % (len(pin_numbers), len(pad_numbers))

        level = "OK" if verdict == "verified" else ("WARN" if verdict in ("not_used",) else "FAIL")
        if verdict.startswith("missing") or verdict == "count mismatch":
            level = "WARN" if status in ("to_create", "needs_drawing") else "FAIL"
        report.add(level, part, "%s [%s]" % (spec["symbol"].get("name"), spec["footprint"].get("name")),
                   "%s. %s" % (verdict, detail))
        rows.append({
            "part": part, "status": status, "verdict": verdict, "detail": detail,
            "symbol": spec["symbol"], "footprint": spec["footprint"],
            "pins": len(pins) if pins is not None else None,
            "pads": len(pads) if pads is not None else None,
            "symbol_path": os.path.relpath(sym_path, ROOT) if sym_path and sym_path.startswith(ROOT) else sym_path,
            "footprint_path": os.path.relpath(fp_path, ROOT) if fp_path and fp_path.startswith(ROOT) else fp_path,
        })

    verified = sum(1 for r in rows if r["verdict"] == "verified")
    print("\nLibrary status for the %s\n" % lib["meta"]["board"])
    for level, tag, text, detail in report.rows:
        print("  %-5s %-22s %s" % (level, tag, detail or text))
    print("\n%d of %d parts verified, %d warnings, %d failures"
          % (verified, len(rows), report.count("WARN"), report.count("FAIL")))

    if args.check:
        return 1 if report.failures() else 0

    os.makedirs(OUT, exist_ok=True)

    status_md = ["# Library status", "",
                 "> Generated by `lib/build.py` from `lib/library.json` and the KiCad 10 system "
                 "libraries. Do not edit by hand.", "",
                 "| Part | Status | Symbol | Pins | Footprint | Pads | Verdict |",
                 "|---|---|---|---|---|---|---|"]
    for row in sorted(rows, key=lambda r: r["part"]):
        status_md.append("| `%s` | %s | %s | %s | %s | %s | %s |" % (
            row["part"], row["status"], row["symbol"].get("name", "-"),
            row["pins"] if row["pins"] is not None else "-",
            row["footprint"].get("name", "-"),
            row["pads"] if row["pads"] is not None else "-",
            row["verdict"]))
    status_md += ["", "## Checks", "", report.markdown(), ""]
    with open(os.path.join(OUT, "library-status.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(status_md))

    gaps = [r for r in rows if r["verdict"] != "verified" and r["status"] != "not_used"]
    gap_md = ["# Library gaps", "",
              "> Generated by `lib/build.py`. Do not edit by hand.", ""]
    if not gaps:
        gap_md.append("Nothing outstanding.")
    for row in gaps:
        gap_md += ["## `%s` — %s" % (row["part"], row["verdict"]), "",
                   "- symbol: `%s:%s` (%s)" % (row["symbol"].get("lib"), row["symbol"].get("name"),
                                               row["symbol"].get("source")),
                   "- footprint: `%s:%s` (%s)" % (row["footprint"].get("lib"), row["footprint"].get("name"),
                                                  row["footprint"].get("source")),
                   "- detail: %s" % (row["detail"] or "-")]
        blockers = lib["parts"][row["part"]].get("blockers") or []
        if blockers:
            gap_md.append("- waiting on: %s" % "; ".join(blockers))
        gap_md.append("")
    with open(os.path.join(OUT, "library-gaps.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(gap_md))

    print("\n  -> %s" % os.path.relpath(os.path.join(OUT, "library-status.md"), ROOT))
    print("  -> %s" % os.path.relpath(os.path.join(OUT, "library-gaps.md"), ROOT))
    return 1 if report.failures() else 0


if __name__ == "__main__":
    sys.exit(main())
