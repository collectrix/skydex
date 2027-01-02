#!/usr/bin/env python3
"""Recomputes the numbers for the four tables added on 2027-01-02 (III/280 logs and logg, J/ApJS/158/139 table5 and
table6) from added_rows.csv, table6_rows.csv and first_region.csv. Python standard library, no network."""
import csv, math, os, re, statistics
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'check.py'), encoding='utf-8').read()
g = {'math': math, 'R': math.radians, 'G': math.degrees}
exec(src[src.index('def deg'):src.index('T = defaultdict')], g)          # deg, precess, sep of the main script
deg, precess, sep = g['deg'], g['precess'], g['sep']
RIGHT = {'III/280/logs': 1975, 'III/280/logg': 1975, 'J/ApJS/158/139/table5': 1950, 'J/ApJS/158/139/table6': 1950}
R = list(csv.DictReader(open(os.path.join(here, 'added_rows.csv'), encoding='utf-8')))
for r in R:
    p = deg(r['listed_ra']) * 15, deg(r['listed_dec'])
    r['label'], r['right'] = precess(*p, int(r['label'])), precess(*p, RIGHT[r['table']])
for t, y in RIGHT.items():
    if t.endswith('table6'):
        continue                                                        # no names: see table6_rows.csv below
    L = [r for r in R if r['table'] == t]
    M = [r for r in L if r['simbad_ra']]
    star = lambda r: (float(r['simbad_ra']), float(r['simbad_dec']))
    dl, dt = [sep(r['label'], star(r)) for r in M], [sep(r['right'], star(r)) for r in M]
    shift = [sep(r['label'], r['right']) / 60 for r in L]
    print('%s: %d rows, %d compared with SIMBAD (%d objects), nearer under %d: %d' % (
        t, len(L), len(M), len({r['simbad_id'] for r in M}), y, sum(b < a for a, b in zip(dl, dt))))
    for tol in (20, 150):
        print('   within %3d": %d under the label, %d under %d' % (tol, sum(a <= tol for a in dl), sum(b <= tol for b in dt), y))
    print('   median distance: %.0f" under the label, %.0f" under %d; label moves places by %.1f to %.1f arcmin' % (
        statistics.median(dl), statistics.median(dt), y, min(shift), max(shift)))
    print('   rows that fit both within 150":', sorted({r['name'] for r, a in zip(M, dl) if a <= 150}))
    print('   VizieR J2000 position against the label, largest difference: %.1f"' % max(
        sep((float(r['vizier_ra']), float(r['vizier_dec'])), r['label']) for r in L))
H = {r['name'].split()[-1]: r for r in R if r['table'] == 'J/ApJS/158/139/table6'}
print('table6, the sources for which the article names an object:')
S = list(csv.DictReader(open(os.path.join(here, 'table6_rows.csv'), encoding='utf-8')))
hit1950, hit2000 = 0, 0
for f in S:
    r = H[f['hercules_row']]
    if not f['ra_deg']:
        print('   source %2s: %s: none found' % (f['hercules_row'], f['article_names']))
        continue
    q = float(f['ra_deg']), float(f['dec_deg'])
    hit1950 += sep(r['right'], q) <= 90
    hit2000 += sep(r['label'], q) <= 90
    print('   source %2s: %s: %s at %.0f" under 1950, %.0f" under the label' % (
        f['hercules_row'], f['article_names'], f['object'], sep(r['right'], q), sep(r['label'], q)))
print('   found within 90": %d of %d under 1950, %d under the label' % (hit1950, len(S), hit2000))
F = [(float(f['ra_deg']), float(f['dec_deg']))
     for f in csv.DictReader(open(os.path.join(here, 'first_region.csv'), encoding='utf-8'))]
near = lambda p: any(sep(p, q) <= 90 for q in F)
shifts = [(x, y) for x in (-12, -6, 0, 6, 12) for y in (-12, -6, 0, 6, 12) if x or y]
count = [sum(near((r['right'][0] + x / 60 / math.cos(math.radians(38)), r['right'][1] + y / 60)) for r in H.values())
         for x, y in shifts]
print('FIRST source within 90" of the %d rows: %d under 1950, %d under the label, %.1f on average at %d shifted places' % (
    len(H), sum(near(r['right']) for r in H.values()), sum(near(r['label']) for r in H.values()), statistics.mean(count), len(shifts)))
E = list(csv.DictReader(open(os.path.join(here, 'rows.csv'), encoding='utf-8')))
P = [precess(deg(e['ra_listed']) * 15, deg(e['dec_listed']), int(e['true_equinox'])) for e in E]
names = {}
for r in R:                                                             # one object per name in III/280, parts of a galaxy counted once
    if r['table'].startswith('III/280'):
        names.setdefault(re.sub(r'-M\d+$| JET$', '', r['name'].upper()), r)
ids = {e['simbad_id'] for e in E if e['simbad_id']}
dup = sum(r['table'].endswith('logs') and (r['simbad_id'] in ids or min(sep(r['right'], p) for p in P) <= 150)
          for r in names.values())
n = len([r for r in R if r['table'].startswith('J/')])
print('III/280 objects by name %d, already counted among the stars of the entry %d; J/ApJS/158/139 rows %d' % (len(names), dup, n))
print('objects in all: 1926 + %d + %d = %d' % (len(names) - dup, n, 1926 + len(names) - dup + n))
