#!/usr/bin/env python3
"""Generate CV PDFs from YAML data using LaTeX templates.

Examples:
    python scripts/generate.py --track ic --lang pt --style ats
    python scripts/generate.py --all
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from lib.loader import load  # noqa: E402
from lib.render import render_and_compile  # noqa: E402

TRACKS = ("ic", "manager")
LANGS = ("pt", "en")
STYLES = ("ats", "premium")

STYLE_DIRS = {"ats": "ats-strict", "premium": "premium"}


def build_one(track: str, lang: str, style: str) -> Path:
    context = load(ROOT / "data", track, lang)
    template_dir = ROOT / "templates" / STYLE_DIRS[style]
    out_dir = ROOT / "build"
    out_dir.mkdir(parents=True, exist_ok=True)
    basename = f"cv-{track}-{lang}-{style}"
    pdf = render_and_compile(template_dir, context, out_dir, basename)
    print(f"  ok  {pdf.relative_to(ROOT)}")
    return pdf


def build_all() -> int:
    combos = [(t, l, s) for t in TRACKS for l in LANGS for s in STYLES]
    print(f"Building {len(combos)} variants...")
    failures: list[tuple[tuple[str, str, str], Exception]] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        future_to_combo = {pool.submit(build_one, *c): c for c in combos}
        for fut in as_completed(future_to_combo):
            combo = future_to_combo[fut]
            try:
                fut.result()
            except Exception as exc:
                failures.append((combo, exc))
                print(f"  FAIL  cv-{'-'.join(combo)}: {exc}")
    if failures:
        print(f"\n{len(failures)} variant(s) failed.")
        return 1
    print("\nAll variants built successfully.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--track", choices=TRACKS)
    p.add_argument("--lang", choices=LANGS)
    p.add_argument("--style", choices=STYLES)
    p.add_argument("--all", action="store_true", help="Build all 8 variants")
    args = p.parse_args()

    if args.all:
        return build_all()
    if not (args.track and args.lang and args.style):
        p.error("specify --track, --lang and --style, or pass --all")
    try:
        build_one(args.track, args.lang, args.style)
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
