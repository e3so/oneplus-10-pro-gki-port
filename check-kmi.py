#!/usr/bin/env python3
import argparse
from pathlib import Path


def read_exports(path):
    exports = {}
    for line_number, row in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        fields = row.split("\t")
        if len(fields) < 3 or fields[2] != "vmlinux":
            continue
        if len(fields) not in (4, 5):
            raise SystemExit(f"{path}:{line_number}: expected 4 or 5 columns for a vmlinux export, "
                             f"got {len(fields)}")
        crc, symbol, _, export_type = fields[:4]
        symbol = symbol.strip()
        export_type = export_type.strip()
        if not symbol or not export_type:
            raise SystemExit(f"{path}:{line_number}: incomplete vmlinux export")
        namespace = fields[4].strip() if len(fields) == 5 else ""
        try:
            crc_value = int(crc, 16)
        except ValueError:
            raise SystemExit(f"{path}:{line_number}: invalid CRC {crc!r} for {symbol}") from None
        exports[symbol] = (crc_value, export_type, namespace)
    if not exports:
        raise SystemExit(f"No vmlinux exports in {path}")
    return exports


def read_vendor_exports(path):
    for line_number, row in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not row.strip() or row.lstrip().startswith("#"):
            continue
        fields = row.split("\t")
        if len(fields) != 2:
            raise SystemExit(f"{path}:{line_number}: expected 2 columns (symbol and module), "
                             f"got {len(fields)}")
        if not all(field.strip() for field in fields):
            raise SystemExit(f"{path}:{line_number}: expected nonempty symbol and module")
        yield fields[0].strip(), fields[1].strip()


def format_export(export):
    crc, export_type, namespace = export
    return f"0x{crc:08x} {export_type} (namespace={namespace!r})"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--vendor-exports", type=Path,
                        help="check newly added vmlinux exports against vendor modules")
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
        print(f"Changed: {symbol} {format_export(baseline[symbol])} -> "
              f"{format_export(candidate[symbol])}")
    for symbol in sorted(extra):
        print(f"Added: {symbol}")
    collisions = set()
    if args.vendor_exports:
        collisions = {(symbol, module) for symbol, module in read_vendor_exports(args.vendor_exports)
                      if symbol in extra}
        for symbol, module in sorted(collisions):
            print(f"New export conflicts with {module}: {symbol}")
    required_missing = set(args.require_export) - candidate.keys()
    for symbol in sorted(required_missing):
        print(f"Required export missing: {symbol}")
    return int(bool(missing or changed or collisions or required_missing))


if __name__ == "__main__":
    raise SystemExit(main())
