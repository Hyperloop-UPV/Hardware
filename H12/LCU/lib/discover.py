#!/usr/bin/env python3
"""Discover which LCU_H12 parts exist in the official KiCad libraries.

Queries the KiCad GitLab repositories through the public API and looks for each part in the
candidate symbol and footprint libraries. The output is a starting manifest, not a decision:
anything it finds still has to be inspected for pin count and pin naming.

Usage:
    python lib/discover.py            # print candidates
    python lib/discover.py --json     # machine-readable
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request

SYMBOLS = "kicad%2Flibraries%2Fkicad-symbols"
FOOTPRINTS = "kicad%2Flibraries%2Fkicad-footprints"
API = "https://gitlab.com/api/v4/projects/%s/repository/tree"

# part -> (candidate symbol libdirs, candidate footprint .pretty, search needles)
TARGETS = {
    "STM32H723ZGT6":        (["MCU_ST_STM32H7"], ["Package_QFP"], ["STM32H723ZGT", "LQFP-144"]),
    "KSZ8041TLI":           (["Interface_Ethernet"], ["Package_QFP"], ["KSZ8041", "LQFP-48"]),
    "7499011222A":          (["Connector"], ["Connector_RJ"], ["7499011222", "RJ45"]),
    "ASE-50.000MHZ-LR-T":   (["Oscillator"], ["Oscillator"], ["ASE-", "Abracon"]),
    "TJA1051T/3":           (["Interface_CAN_LIN"], ["Package_SO"], ["TJA1051", "SO-8"]),
    "MCP6022-E/SN":         (["Amplifier_Operational"], ["Package_SO"], ["MCP6022", "SOIC-8"]),
    "LT1963AEST-3.3":       (["Regulator_Linear"], ["Package_TO_SOT_SMD"], ["LT1963", "SOT-223"]),
    "LM5013-Q1":            (["Regulator_Switching"], ["Package_SO"], ["LM5013", "HTSSOP"]),
    "SN74AHCT541":          (["74xx"], ["Package_SO"], ["74AHCT541", "TSSOP-20"]),
    "ICM-42688-P":          (["Sensor_Motion"], ["Sensor_Motion"], ["ICM-42688", "ICM42688"]),
    "MOLEX-216571-2002":    (["Connector"], ["Connector_Card"], ["microSD", "uSD"]),
    "VLMTG1300-GS08":       (["Device"], ["LED_SMD"], ["LED", "LED_0603"]),
    "160R-0603-0.1pct":     (["Device"], ["Resistor_SMD"], ["R", "R_0603"]),
    "82306050029":          (["Device", "Power_Protection"], ["Power_Protection"], ["TVS", "ESD"]),
}


def tree(project, path, page):
    url = "%s?path=%s&per_page=100&page=%d" % (API % project, urllib.parse.quote(path), page)
    with urllib.request.urlopen(url, timeout=40) as response:
        return json.load(response)


def list_dir(project, path, limit=4000):
    """Paginate a repository directory. GitLab caps per_page at 100."""
    out, page = [], 1
    while len(out) < limit:
        try:
            batch = tree(project, path, page)
        except Exception as error:
            return out, str(error)
        if not batch:
            break
        out += [entry["path"] for entry in batch]
        page += 1
    return out, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    results = {}
    for part, (sym_dirs, fp_dirs, needles) in TARGETS.items():
        entry = {"symbols": [], "footprints": [], "errors": []}
        for libdir in sym_dirs:
            files, error = list_dir(SYMBOLS, "%s.kicad_symdir" % libdir)
            if error:
                entry["errors"].append("symbols/%s: %s" % (libdir, error))
            for path in files:
                name = path.split("/")[-1].replace(".kicad_sym", "")
                if any(n.lower() in name.lower() for n in needles):
                    entry["symbols"].append("%s:%s" % (libdir, name))
        for pretty in fp_dirs:
            files, error = list_dir(FOOTPRINTS, "%s.pretty" % pretty)
            if error:
                entry["errors"].append("footprints/%s: %s" % (pretty, error))
            for path in files:
                name = path.split("/")[-1].replace(".kicad_mod", "")
                if any(n.lower() in name.lower() for n in needles):
                    entry["footprints"].append("%s:%s" % (pretty, name))
        results[part] = entry

    if args.json:
        print(json.dumps(results, indent=2))
        return 0

    for part, entry in results.items():
        print("%s" % part)
        print("  symbols   : %s" % (", ".join(entry["symbols"][:6]) or "-"))
        print("  footprints: %s" % (", ".join(entry["footprints"][:6]) or "-"))
        if entry["errors"]:
            print("  errors    : %s" % "; ".join(entry["errors"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
