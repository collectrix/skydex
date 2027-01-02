#!/usr/bin/env python3
"""Set SIMBAD's proper motions beside the articles' tables and Gaia DR3, recompute the counts.
Standard library only, offline, one second."""
import csv, math, pathlib, statistics

HERE = pathlib.Path(__file__).parent
ROWS = list(csv.DictReader(open(HERE / "rows.csv", encoding="utf8")))
BLANCO, WISE, KEPLER = "2012MNRAS.425.3112C", "2014ApJ...787..126L", "2017AJ....153..267M"
UNIT = {BLANCO: 1.0, WISE: 1000.0, KEPLER: 1000.0}          # article's unit in mas/yr, from its table heading


def same(a, b, step):
    return abs(float(a) - float(b)) <= step * 1.001


def numbers(r, *names):
    return [float(r[n]) for n in names]


for ref in (BLANCO, WISE, KEPLER):
    rows = [r for r in ROWS if r["reference"] == ref]
    print(f"\n{ref}: {len(rows)} objects")
    if ref == BLANCO:
        print("  RA field  = 1000 x article's RA motion          :", sum(same(float(r["article_pmra"]) * 1000, r["simbad_mes_pmra"], 1) for r in rows))
        print("  Dec field = 1000 x article's ERROR of RA motion :", sum(same(float(r["article_e_pmra"]) * 1000, r["simbad_mes_pmde"], 1) for r in rows))
        print("  Dec field = 1000 x article's Dec motion         :", sum(same(float(r["article_pmde"]) * 1000, r["simbad_mes_pmde"], 1) for r in rows))
        main = [r for r in rows if r["simbad_main_pmra"]]
        print("  main proper motion taken from this article      :", len(main))
        print("    RA equals the article's RA motion             :", sum(same(r["article_pmra"], r["simbad_main_pmra"], .006) for r in main))
        print("    Dec equals the article's ERROR of RA motion   :", sum(same(r["article_e_pmra"], r["simbad_main_pmde"], .006) for r in main))
        d = [abs(float(r["article_pmde"]) - float(r["simbad_main_pmde"])) for r in main]
        print("    main Dec off by (mas/yr) median, least, most  : %.1f %.1f %.1f" % (statistics.median(d), min(d), max(d)))
    else:
        print("  article's arcsec/yr number in the mas/yr fields :", sum(same(r["article_pmra"], r["simbad_mes_pmra"], .001) and same(r["article_pmde"], r["simbad_mes_pmde"], .001) for r in rows))
        e = [r for r in rows if r["simbad_mes_e_pmra"] and r["article_e_pmra"]]
        if ref == KEPLER:
            print("  motion errors 10 times too large (in mas/yr)    :", sum(same(float(r["article_e_pmra"]) * 10000, r["simbad_mes_e_pmra"], .01) and same(float(r["article_e_pmde"]) * 10000, r["simbad_mes_e_pmde"], .01) for r in e))
        p = [r for r in rows if r["article_plx"]]
        if p:
            print("  article's arcsec parallax in the mas field      :", sum(same(r["article_plx"], r["simbad_mes_plx"], .0001) for r in p))
            print("    Gaia parallax / SIMBAD's value, median        : %.0f" % statistics.median(float(r["gaia_dr3_plx"]) / float(r["simbad_mes_plx"]) for r in p))
    gaia = [r for r in rows if r["gaia_dr3_pmra"]]
    near = 0
    for r in gaia:
        g = numbers(r, "gaia_dr3_pmra", "gaia_dr3_pmde")
        a = [UNIT[ref] * v for v in numbers(r, "article_pmra", "article_pmde")]
        s = numbers(r, "simbad_mes_pmra", "simbad_mes_pmde")
        near += math.dist(a, g) < math.dist(s, g)
    print(f"  Gaia DR3 motion nearer to the article than to SIMBAD: {near} of {len(gaia)}")

print("\nall objects of the three papers:", len(ROWS))
B = list(csv.DictReader(open(HERE / "rows_151b.csv", encoding="utf8")))
as_is, comp = 0, 0
for r in B:
    t, a = float(r["total_motion"]), float(r["position_angle"])
    as_is += same(t, r["simbad_mes_pmra"], .05) and same(a, r["simbad_mes_pmde"], .05)
    main = numbers(r, "simbad_main_pmra", "simbad_main_pmde")
    parts = (t * math.sin(math.radians(a)), t * math.cos(math.radians(a)))
    comp += math.dist(main, parts) < math.dist(main, (t, a))
print("\n2017AJ....154..151B:", len(B), "objects")
print("  RA field = total motion and Dec field = position angle:", as_is)
print("  main proper motion nearer to the components than to (total, angle):", comp)
print("\nobjects in both sets:", len({r["simbad_name"] for r in ROWS} & {r["simbad_name"] for r in B}))
print("all objects:", len(ROWS) + len(B))
