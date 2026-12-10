#!/usr/bin/env python3
"""Week 7 sync, gated by the Week 8 YANG model: an invalid intent never reaches the API."""
import argparse, os, sys
import yaml

from validate import validate


def load_intent(path):
    with open(path) as f:
        return yaml.safe_load(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("intent")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    ok, msg = validate(args.intent)
    if not ok:
        print("INVALID:", msg, file=sys.stderr)
        sys.exit(1)

    user = os.environ.get("LAB_USERNAME")
    pw = os.environ.get("LAB_PASSWORD")
    if not user or not pw:
        print("missing LAB_USERNAME / LAB_PASSWORD", file=sys.stderr)
        sys.exit(2)

    print("Intent valid. Plan ready.")
    if args.dry_run:
        print("dry-run: no requests sent")
        return
    print("(would apply)")


if __name__ == "__main__":
    main()
