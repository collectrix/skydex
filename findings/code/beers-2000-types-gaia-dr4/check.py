"""Redo the whole count from the saved rows, offline, with the Python standard library only.

Input: list_2000.csv (rows of VizieR J/AJ/119/2866), gaia_near.csv (Gaia DR4 stars near each listed
place), name_match.csv, second_control.csv, initial_control.csv, galah_control.csv, gaia_near_shifted.csv.
Each star is matched, tested and counted again. stars.csv is the output; it is compared with the new
result, or written when the script is run with --write."""
import collections, csv, math, os, statistics as st, sys
H = os.path.dirname(os.path.abspath(__file__)); fail = []
def rd(f): return list(csv.DictReader(open(os.path.join(H, f), encoding='utf-8', newline='')))
def F(x): return float(x) if x not in ('', None) else None
def need(what, got, want):
    print('%-66s %s' % (what, got))
    if got != want: fail.append('%s: got %s, expected %s' % (what, got, want))
def degrees(s, hours):
    a = s.split(); v = abs(float(a[0])) + float(a[1]) / 60 + float(a[2] if len(a) > 2 else 0) / 3600
    return (-v if s.startswith('-') else v) * (15 if hours else 1)
def v_band(x):
    g, c = F(x['phot_g_mean_mag']), F(x['bp_rp'])
    return None if g is None or c is None else g + 0.02704 - 0.01424 * c + 0.2156 * c * c - 0.01426 * c ** 3
def verdict(V, E, p, s, bright=3.2, faint=4.0):
    hi, lo = p + 3 * s + .03, p - 3 * s - .03
    if hi <= 0 or V + 5 * math.log10(hi) - 10 < bright: return 'luminous'
    if lo > 0 and V + 5 * math.log10(lo) - 10 - 3.1 * E > faint: return 'main sequence'
    return 'between'
def test(x, E):
    """None if the star cannot be tested, else V, parallax, error used and verdict."""
    V, p, e = v_band(x), F(x['parallax']), F(x['parallax_error'])
    if None in (V, p, e): return None
    s = e * max(1, F(x['ruwe']) or 1)
    return (V, p, s, verdict(V, E, p, s)) if 3 * s + .03 < .3 * 10 ** ((4 - V) / 5) * 100 else None

L = rd('list_2000.csv')
def near(f):
    d = collections.defaultdict(list)
    for x in rd(f): d[int(x['k'])].append(x)
    return d
def candidates(r, rows, shift=0.0):
    """Gaia stars within 20 arcsec of the listed place in the year 2000 and 0.5 mag in V (1.0 if V is an estimate)."""
    V = F(r['Vmag']); out = []
    if V is None: return out
    a, d = degrees(r['RAJ2000'], 1), degrees(r['DEJ2000'], 0) + shift
    for x in rows:
        if abs(v_band(x) - V) > (1.0 if r['n_Vmag'] else 0.5): continue
        dec = float(x['dec']); t = 17.5 / 3.6e6
        ra0 = float(x['ra']) - t * (F(x['pmra']) or 0) / math.cos(math.radians(dec)); dec0 = dec - t * (F(x['pmdec']) or 0)
        if math.hypot((ra0 - a) * math.cos(math.radians(d)), dec0 - d) * 3600 < 20: out.append(x)
    return out
G = near('gaia_near.csv'); C = {r['recno']: candidates(r, G[int(r['recno'])]) for r in L}
one = {k: c[0] for k, c in C.items() if len(c) == 1}
n_id = collections.Counter(x['source_id'] for x in one.values())
GIANT, DWARF = ('G', 'AGB'), ('TO', 'D')
uncertain = lambda r: 'uncertain' in r['Text'] or r['Dpho2'] != ''
S = []
for r in L:
    x = one.get(r['recno'])
    if not x or n_id[x['source_id']] > 1: continue
    E = F(r['E(B-V)']) or 0; t = test(x, E)
    if t: S.append(dict(recno=r['recno'], name=' '.join(r['Name'].split()), gaia_dr4=x['source_id'], type_2000=r['Type'], feh_2000=r['[Fe/H]'], distance_2000_kpc=r['Dadopt'],
                        ebv_2000=r['E(B-V)'], v_gaia='%.4f' % t[0], parallax_mas='%.5f' % t[1], error_used_mas='%.5f' % t[2], ruwe=x['ruwe'],
                        uncertain_in_2000=int(uncertain(r)), verdict=t[3], _t=t, _E=E))
cols = [k for k in S[0] if k[0] != '_']
if '--write' in sys.argv:
    with open(os.path.join(H, 'stars.csv'), 'w', newline='') as h:
        w = csv.DictWriter(h, cols, extrasaction='ignore', lineterminator='\n'); w.writeheader(); w.writerows(S)
need('rows of stars.csv that differ from this run', sum(a != {k: str(b[k]) for k in cols} for a, b in zip(rd('stars.csv'), S)) + abs(len(rd('stars.csv')) - len(S)), 0)
need('listed stars, matched to one Gaia star, testable', (len(L), len(one), len(S)), (2106, 1974, 1845))
K = [o for o in S if not o['uncertain_in_2000']]
def split(types, Q=K):
    c = collections.Counter(o['verdict'] for o in Q if o['type_2000'] in types)
    return (sum(c.values()), c['luminous'], c['between'], c['main sequence'])
need('typed giant: tested, luminous, between, main sequence', split(GIANT), (802, 718, 38, 46))
need('typed turnoff or dwarf: the same', split(DWARF), (562, 42, 334, 186))
need('RR Lyrae stars: the same', split(('RRV',)), (308, 305, 2, 1))
MS = [o for o in K if o['type_2000'] in GIANT and o['verdict'] == 'main sequence']
LU = [o for o in K if o['type_2000'] in DWARF and o['verdict'] == 'luminous']
absmag = lambda o: o['_t'][0] + 5 * math.log10(o['_t'][1]) - 10
ratio = lambda q: st.median(float(o['distance_2000_kpc']) * o['_t'][1] for o in q if o['distance_2000_kpc'] and o['_t'][1] > 0)
mv = [absmag(o) for o in LU if o['_t'][1] > 0]
need('the 46: median absolute magnitude, listed over Gaia distance', (round(st.median(map(absmag, MS)), 1), round(ratio(MS), 1)), (5.1, 3.1))
need('the 42: median absolute magnitude, brighter than 2, distance', (round(st.median(mv), 2), sum(m < 2 for m in mv), round(ratio(LU), 2)), (0.28, 30, 0.16))
need('the 42: typed turnoff', sum(o['type_2000'] == 'TO' for o in LU), 41)
for d, want in ((-.3, (52, 36)), (.3, (40, 73))):
    f = lambda T, v: sum(verdict(o['_t'][0], o['_E'], o['_t'][1], o['_t'][2], 3.2 + d, 4 + d) == v for o in K if o['type_2000'] in T)
    need('limits moved by %+.1f mag: first and second count' % d, (f(GIANT, 'main sequence'), f(DWARF, 'luminous')), want)
Q = [o for o in K if o['ruwe'] and float(o['ruwe']) < 1.4]
need('RUWE under 1.4: first count, second count', (split(GIANT, Q)[3], split(GIANT, Q)[0], split(DWARF, Q)[1], split(DWARF, Q)[0]), (41, 737, 40, 498))

# the same test on stars found through their SIMBAD names
B = {r['recno']: r for r in L}; N = {}
for x in rd('name_match.csv'):
    r = B[x['recno']]; t = test(x, F(r['E(B-V)']) or 0)
    if t and not uncertain(r): N[x['recno']] = t[3]
pick = lambda T, v: {k for k in N if B[k]['Type'] in T and (v is None or N[k] == v)}
mine = {o['recno']: o['verdict'] for o in K}
odd = {k for k in set(mine) if B[k]['Type'] == 'RRV' and mine[k] != 'luminous'}
need('RR Lyrae stars not luminous by place, and luminous by name', (len(odd), sum(N.get(k) == 'luminous' for k in odd)), (3, 3))
need('matched by name: giants tested and main sequence', (len(pick(GIANT, None)), len(pick(GIANT, 'main sequence'))), (808, 46))
need('matched by name: turnoff or dwarf tested and luminous', (len(pick(DWARF, None)), len(pick(DWARF, 'luminous'))), (562, 43))
need('the same 46 stars by both routes', pick(GIANT, 'main sequence') == {o['recno'] for o in MS}, True)
need('stars judged by both routes, verdicts that differ', (len(set(N) & set(mine)), sum(N[k] != mine[k] for k in set(N) & set(mine))), (1805, 3))
why = collections.Counter()
for k in sorted((pick(GIANT, None) | pick(DWARF, None)) ^ {o['recno'] for o in K if o['type_2000'] in GIANT + DWARF}, key=int):
    how = 'in both lists of candidates' if k in N and k in mine else 'no such star at the listed place' if not C[k] else 'two or more stars fit the listed place' if len(C[k]) > 1 else 'matched by place only'
    why[how] += 1; print('   only one route: %-20s %-3s %s' % (B[k]['Name'], B[k]['Type'], how))
need('reasons', dict(sorted(why.items())), {'matched by place only': 3, 'no such star at the listed place': 5, 'two or more stars fit the listed place': 4})
Z = near('gaia_near_shifted.csv')
need('matches with every place moved by 0.1 degree', sum(len(candidates(r, Z[int(r['recno']) + 100000], 0.1)) == 1 for r in L), 24)

# controls
def control(rows, E):
    c = collections.Counter(t[3] for t in (test(x, F(x[E]) or 0 if E else 0) for x in rows) if t)
    return (len(rows), sum(c.values()), c['luminous'], c['main sequence'])
P = rd('initial_control.csv')
need('initial control: drawn, tested, luminous, main sequence', control(P, None), (128, 128, 4, 121))
need('initial control without the known variables', control([x for x in P if not x['vsx_within_10_arcsec']], None), (124, 124, 3, 118))
need('second control', control(rd('second_control.csv'), 'ebv'), (600, 494, 0, 487))
A = rd('galah_control.csv')
need('GALAH dwarfs', control([x for x in A if x['kind'] == 'dwarf'], 'E(B-V)'), (706, 651, 0, 648))
need('GALAH giants', control([x for x in A if x['kind'] == 'giant'], 'E(B-V)'), (1000, 990, 990, 0))
print('FAIL\n' + '\n'.join(fail) if fail else 'all checks pass')
sys.exit(1 if fail else 0)
