#!/usr/bin/env python3
"""Roundtrip check: JSON -> build_specialty.py -> inject scripts must reproduce the committed HTML exactly.

Run from anywhere:  python3 -I _templates/specialty/check_roundtrip.py [slug ...]
Works on a throwaway copy (the working tree is never modified). Exit 1 if any page differs.
Run this before regenerating a specialty page and before merging any change to build_specialty.py or a JSON.
"""
import difflib, json, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
TPL = ROOT / '_templates' / 'specialty'
INJECT = ['inject_tracking.py', 'inject_promo_banner.py', 'inject_roadmap_addon.py']


def main():
    want = set(sys.argv[1:])
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='spec-roundtrip-'))
    try:
        for name in ['CNAME'] + INJECT:
            if (ROOT / name).exists():
                shutil.copy(ROOT / name, tmp / name)
        for d in ['partials', 'specialty', '_templates/specialty']:
            shutil.copytree(ROOT / d, tmp / d)
        slugs = sorted(p.stem for p in TPL.glob('*.json') if not want or p.stem in want)
        pages = {}
        for s in slugs:
            flat = pathlib.Path('specialty') / f'{s}.html'
            folder = pathlib.Path('specialty') / s / 'index.html'
            if (ROOT / flat).exists():
                pages[s] = flat
                cmd = [sys.executable, '-I', str(tmp / '_templates/specialty/build_specialty.py'), f'_templates/specialty/{s}.json']
            else:
                pages[s] = folder
                cmd = [sys.executable, '-I', str(tmp / '_templates/specialty/build_specialty.py'), f'_templates/specialty/{s}.json', '--new', '--shell', str(folder)]
            r = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
            if r.returncode:
                print(f'{s}: BUILD ERROR\n{r.stderr}')
        for n in INJECT:
            r = subprocess.run([sys.executable, '-I', n], cwd=tmp, capture_output=True, text=True)
            if r.returncode:
                print(f'{n}: ERROR\n{r.stderr}')
        bad = 0
        for s, rel in pages.items():
            a = (ROOT / rel).read_text().splitlines()
            b = (tmp / rel).read_text().splitlines()
            if a == b and (ROOT / rel).read_bytes() == (tmp / rel).read_bytes():
                print(f'OK    {s}')
                continue
            bad += 1
            d = list(difflib.unified_diff(a, b, 'committed', 'rebuilt', lineterm='', n=0))
            print(f'DIFF  {s}: {sum(1 for x in d if x[:1] in "+-" and x[:3] not in ("+++", "---"))} changed lines')
            for x in d[:40]:
                print('   ' + x[:220])
        print(f'{len(pages) - bad}/{len(pages)} pages clean')
        return 1 if bad else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
