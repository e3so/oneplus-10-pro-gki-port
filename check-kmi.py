#!/usr/bin/env python3
import argparse
from pathlib import Path


def read_exports(path):
    exports = {}
    for row in path.read_text().splitlines():
        if not row.strip():
            continue
        crc, symbol, module, export_type, namespace = row.split('\t')
        if module == "vmlinux":
            exports[symbol] = (int(crc, 16), export_type, namespace)
    if not exports:
        raise SystemExit(f"No vmlinux exports in {path}")
    return exports


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--vendor-exports", type=Path)
    parser.add_argument("--require-export", action="append", default=[])
    args = parser.parse_args()
    baseline = read_exports(args.baseline)
    candidate = read_exports(args.candidate)

    missing = baseline.keys() - candidate.keys()
    changed = {symbol for symbol in baseline.keys() & candidate.keys()
               if baseline[symbol] != candidate[symbol]}
    extra = candidate.keys() - baseline.keys()
    print(f"{len(baseline)} baseline exports, {len(missing)} missing, "
          f"{len(changed)} changed, {len(extra)} added.")
    for symbol in sorted(missing):
        print(f"Missing: {symbol}")
    for symbol in sorted(changed):
        print(f"Changed: {symbol} {baseline[symbol]} -> {candidate[symbol]}")
    for symbol in sorted(extra):
        print(f"Added: {symbol}")
    collisions = []
    if args.vendor_exports:
        for row in args.vendor_exports.read_text().splitlines():
            symbol, module = row.split("\t")
            if symbol in extra:
                collisions.append((symbol, module))
        for symbol, module in collisions:
            print(f"New export conflicts with {module}: {symbol}")
    required_missing = set(args.require_export) - candidate.keys()
    for symbol in sorted(required_missing):
        print(f"Required export missing: {symbol}")
    return bool(missing or changed or collisions or required_missing)


if __name__ == "__main__":
    raise SystemExit(main())
