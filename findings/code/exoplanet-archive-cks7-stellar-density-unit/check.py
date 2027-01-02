"""Recompute the counts from the saved rows. Python standard library, offline."""
import csv, os, statistics
H = os.path.dirname(os.path.abspath(__file__))
load = lambda n: list(csv.DictReader(open(os.path.join(H, n), encoding="utf-8")))
SUN = 1.410                                   # mean density of the Sun, g/cm3
half = lambda s: 0.5 * 10 ** -len(s.rstrip("0").partition(".")[2])      # rounding of a printed value


def fits(dens, mass, rad, unit, tol, hd=None, hm=None, hr=None):
    """Does the printed density meet unit*M/R^3, allowing for rounding of all three and then tol?"""
    hd, hm, hr = hd or half(dens), hm or half(mass), hr or min(half(rad), 0.05)
    d, m, r = float(dens), float(mass), float(rad)
    return d + hd >= unit * (m - hm) / (r + hr) ** 3 * (1 - tol) and d - hd <= unit * (m + hm) / (r - hr) ** 3 * (1 + tol)


table = load("cks7-table2.csv")
good = [t for t in table if all(float(t[k] or 0) for k in ("Miso", "Riso", "rhoiso"))]
args = [(t["rhoiso"], t["Miso"], t["Riso"]) for t in good]
fixed = dict(hd=.005, hm=.0005, hr=.0005)
s1, s3 = (sum(fits(*a, 1, tol, **fixed) for a in args) for tol in (.01, .03))
both = sum(fits(*a, 1, .03, **fixed) and fits(*a, SUN, .03, **fixed) for a in args)
only = sum(not fits(*a, 1, .03, **fixed) and fits(*a, SUN, .03, **fixed) for a in args)
print("table 2: %d stars, %d usable" % (len(table), len(good)))
print("solar units, rounding and 1%%: %d; rounding and 3%%: %d; fits both units %d; fits g/cm3 only %d" % (s1, s3, both, only))
print("median density / (M/R^3) %.3f; median directly measured radius / isochrone radius %.3f" % (
    statistics.median(float(d) * float(r) ** 3 / float(m) for d, m, r in args),
    statistics.median(float(t["R"]) / float(t["Riso"]) for t in good)))

rho = {t["KOI"]: float(t["rhoiso"]) for t in table}
koi = {r["hostname"]: r["KOI"] for r in load("host-koi.csv")}
same = lambda R: sum(abs(float(r["st_dens"]) - rho[koi[r["hostname"]]]) < 1e-6 for r in R)
stars = lambda R: len({r["hostname"] for r in R})
rows, comp = load("archive-rows.csv"), load("composite-rows.csv")
own = [r for r in rows if r["pl_ref"] == r["st_ref"]]
default = [r for r in rows if r["default_flag"] == "1"]
print("ps: %d rows, %d stars, same number as table 2: %d; citing the paper throughout: %d; default rows: %d (%s)" % (
    len(rows), stars(rows), same(rows), len(own), len(default), ", ".join(sorted({r["hostname"] for r in default}))))
print("pscomppars: %d planets, %d stars, same number as table 2: %d; radius from another paper: %d" % (
    len(comp), stars(comp), same(comp), sum(r["st_rad_ref"] != "2018AJ....156..264F" for r in comp)))
control = load("control-rows.csv")
for ref in sorted({r["st_ref"] for r in control}):
    R = [r for r in control if r["st_ref"] == ref and float(r["st_mass"] or 0) and float(r["st_rad"] or 0)]
    print("control %s: %d rows, in g/cm3 %d" % (ref, len(R), sum(fits(r["st_dens"], r["st_mass"], r["st_rad"], SUN, .05) for r in R)))
for name, file, col, conv in (("Huber 2013 asteroseismic", "seismic-rows.csv", "huber_rho_gcm3", float),
                              ("Berger 2020", "berger-rows.csv", "berger_log_rho_sun", lambda x: SUN * 10 ** float(x))):
    R = load(file)
    assert all(abs(float(r["rhoiso"]) - rho[r["KOI"]]) < 1e-9 for r in R)
    q = [conv(r[col]) / float(r["rhoiso"]) for r in R]
    print("%s: %d stars, median density in g/cm3 over table number %.2f" % (name, len(q), statistics.median(q)))
    assert (len(q), round(statistics.median(q), 2)) == ((62, 1.44) if col == "huber_rho_gcm3" else (1156, 1.37))
print("solar value read as g/cm3 is low by %.0f%%" % (100 * (1 - 1 / SUN)))
assert (len(good), s1, s3, only) == (1184, 1166, 1184, 0)
assert (len(rows), stars(rows), same(rows), len(default)) == (1413, 837, 1413, 7)
assert (len(comp), stars(comp), same(comp)) == (1046, 637, 1046)
