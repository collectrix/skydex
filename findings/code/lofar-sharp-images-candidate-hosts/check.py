#!/usr/bin/env python3
"""Recomputes the counts in the finding (Python standard library, no network).
sources.csv: one line per radio source. hit = a compact part lies within 0.6 arcsec of a kept galaxy;
shift_bits = the same test at 48 shifted places; rotation_bits = at 22 places turned about the source centre.
rows.csv: the matched sources, one line each."""
import csv, math, os, statistics
here = os.path.dirname(os.path.abspath(__file__))
read = lambda n: list(csv.DictReader(open(os.path.join(here, n), encoding='utf-8')))
S, R = read('sources.csv'), read('rows.csv')

def counts(rows, key):
    n = sum(int(r['hit']) for r in rows)
    tot = [sum(int(r[key][i]) for r in rows) for i in range(len(rows[0][key]))]
    e = statistics.mean(tot)
    sd = max(statistics.stdev(tot), math.sqrt(e))
    return n, e, sd, (n - e) / sd, max(tot)

for lab, sets in (('test', ('test',)), ('pilot', ('pilot',)), ('all', ('test', 'pilot'))):
    rows = [r for r in S if r['set'] in sets]
    for key in ('shift_bits', 'rotation_bits'):
        print('%-5s %3d sources, %-13s matched %2d, by chance %.1f (sd %.1f, %.1f sd above, largest trial %d)' % ((lab, len(rows), key) + counts(rows, key)))
C = [r for r in S if r['set'] == 'control']
print('control: %d sources with a DR2 galaxy; that galaxy within 0.6 arcsec of a part for %d; a galaxy passing our cuts on a part for %d'
      % (len(C), sum(int(r['host_on_part']) for r in C), sum(int(r['hit']) for r in C)))
assert {r['radio_source'] for r in R} == {r['radio_source'] for r in S if r['set'] != 'control' and r['hit'] == '1'}
for lab, sel in (('test', [r for r in R if r['set'] == 'test']), ('all', R)):
    k = sum(bool(r['earlier_radio_link']) for r in sel)
    print('%-5s matches %d: linked to the radio source by an earlier catalogue %d, not found %d' % (lab, len(sel), k, len(sel) - k))
z = [float(r['z_mag']) for r in R if r['z_mag']]
print('z magnitude of the matched galaxies: median %.1f, range %.1f to %.1f; offset: median %.2f arcsec' %
      (statistics.median(z), min(z), max(z), statistics.median(float(r['offset_arcsec']) for r in R)))
print('test matches fainter than z = 22:', sum(float(r['z_mag']) > 22 for r in R if r['set'] == 'test' and r['z_mag']),
      '| point-like (PSF) in all:', sum(r['type'] == 'PSF' for r in R))

# the published figures
def rows_of(*sets): return [r for r in S if r['set'] in sets]
for sets, n, shifted, rotated, big_s, big_r in ((('test',), 33, 6.5, 11.0, 12, 18), (('pilot',), 22, 4.6, 8.1, None, None), (('test', 'pilot'), 55, 11.1, 19.1, None, None)):
    a, b = counts(rows_of(*sets), 'shift_bits'), counts(rows_of(*sets), 'rotation_bits')
    assert a[0] == b[0] == n and round(a[1], 1) == shifted and round(b[1], 1) == rotated, (sets, a, b)
    assert big_s is None or (a[4], b[4]) == (big_s, big_r)
assert (len(rows_of('test')), len(rows_of('pilot')), len(C)) == (410, 277, 80)
assert sum(int(r['host_on_part']) for r in C) == 57 and sum(int(r['hit']) for r in C) == 44
T = [r for r in R if r['set'] == 'test']
assert sum(bool(r['earlier_radio_link']) for r in T) == 9 and sum(bool(r['earlier_radio_link']) for r in R) == 13
look = [sum(r['image_look'] == k for r in R) for k in ('supports the galaxy', 'cannot decide', 'doubtful', 'probably wrong', 'not looked at')]
assert look == [10, 10, 4, 1, 30]
assert round(statistics.median(z), 1) == 21.9 and sum(float(r['z_mag']) > 22 for r in T if r['z_mag']) == 15
assert sum(r['type'] == 'PSF' for r in R) == 16
# the chart holds the same trials
chart = {}
for r in csv.DictReader(open(os.path.join(here, 'chart.csv'), encoding='utf-8')):
    chart.setdefault(r['kind'], []).append(int(r['matched']))
t = rows_of('test')
for key in ('shift_bits', 'rotation_bits'):
    assert sorted(sum(int(r[key][i]) for r in t) for i in range(len(t[0][key]))) in [sorted(v) for v in chart.values()]
print('all published figures reproduced')
