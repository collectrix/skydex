#!/usr/bin/env python3
"""Recomputes the counts from the CSV files beside it (standard library only).
The planted-fault counts are read from controls.csv as the runs printed them.
col_a and col_b are the numbers in the columns labelled GLON and GLAT. A row's own galactic
position is computed from its own right ascension and declination at the equinox of the table."""
import csv, math, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [r for f in ("rows.csv", "rows_run2.csv") for r in csv.DictReader(open(os.path.join(HERE, f), encoding="utf8"))]
R = math.radians

def num(s):
    return float(s) if s.strip() else None

def vec(lon, lat):
    return (math.cos(R(lat))*math.cos(R(lon)), math.cos(R(lat))*math.sin(R(lon)), math.sin(R(lat)))

def sep(a, b):
    d = math.sqrt(sum((x-y)**2 for x, y in zip(vec(*a), vec(*b))))
    return math.degrees(2*math.asin(min(1.0, d/2)))

def precess_1900_1950(ra, de):
    # Newcomb precession from B1900 to B1950 (t = 0.5 tropical century)
    t = 0.5
    zeta = (2304.250*t + 0.302*t*t + 0.018*t**3)/3600
    z = zeta + (0.791*t*t)/3600
    th = (2004.682*t - 0.853*t*t - 0.042*t**3)/3600
    a = R(ra + zeta); d = R(de); th = R(th)
    x = math.cos(d)*math.sin(a)
    y = math.cos(th)*math.cos(d)*math.cos(a) - math.sin(th)*math.sin(d)
    w = math.sin(th)*math.cos(d)*math.cos(a) + math.cos(th)*math.sin(d)
    return (math.degrees(math.atan2(x, y)) + z) % 360, math.degrees(math.asin(w))

def to_gal(ra, de):
    # galactic system of 1958, defined in B1950: pole (192.25, 27.4), node l = 33
    a, d, p, g = R(ra - 192.25), R(de), R(27.4), R(123.0)
    b = math.asin(math.sin(d)*math.sin(p) + math.cos(d)*math.cos(p)*math.cos(a))
    y = math.cos(d)*math.sin(a)
    x = math.sin(d)*math.cos(p) - math.cos(d)*math.sin(p)*math.cos(a)
    return (math.degrees(g - math.atan2(y, x))) % 360, math.degrees(b)

def to_gal2000(ra, de):
    # galactic coordinates from J2000: pole (192.85948, 27.12825), node l = 32.93192
    a, d, p = R(ra - 192.85948), R(de), R(27.12825)
    b = math.asin(math.sin(d)*math.sin(p) + math.cos(d)*math.cos(p)*math.cos(a))
    y = math.cos(d)*math.sin(a)
    x = math.sin(d)*math.cos(p) - math.cos(d)*math.sin(p)*math.cos(a)
    return (122.93192 - math.degrees(math.atan2(y, x))) % 360, math.degrees(b)

def position(r):
    if not (r["rah"] and r["ded"]):
        return None
    ra = 15*(float(r["rah"]) + float(r["ram"] or 0)/60 + float(r["ras"] or 0)/3600)
    de = float(r["ded"]) + float(r["dem"] or 0)/60 + float(r["des"] or 0)/3600
    if r["design"] == "-":
        de = -de
    if r["equinox"] == "1900":
        ra, de = precess_1900_1950(ra, de)
    return ra, de

for r in rows:
    p = position(r)
    r["p"] = p
    r["own"] = (to_gal2000 if r["equinox"] == "2000" else to_gal)(*p) if p else None
    a, b = num(r["col_a"]), num(r["col_b"])
    r["a"], r["b"] = a, b

def labelled_off(r, tol):
    if r["a"] is None or r["b"] is None:
        return False
    return abs(r["b"]) > 90 or sep((r["a"], r["b"]), r["own"]) > tol

# 1. J/ApJS/103/433: the two columns exchanged
T = [r for r in rows if r["table"] == "J/ApJS/103/433/table3"]
as_label = sum(not labelled_off(r, 0.1) for r in T)
swapped = sum(abs(r["a"]) <= 90 and sep((r["b"], r["a"]), r["own"]) <= 0.1 for r in T)
over90 = sum(abs(r["b"]) > 90 for r in T)
print("J/ApJS/103/433 rows", len(T), "| fit as labelled", as_label, "| fit with the two exchanged", swapped,
      "| 'latitude' above 90 deg", over90)
assert (len(T), swapped, as_label, over90) == (4310, 4309, 6, 2790)

# the authors' later catalogue (paper III, arXiv astro-ph/0610282, sample rows of its table 3)
III = {r["name"]: r for r in csv.DictReader(open(os.path.join(HERE, "paper3_rows.csv")))}
byname = {r["name"]: r for r in T}
same = sum(float(x["l"]) == byname[n]["b"] and float(x["b"]) == byname[n]["a"] for n, x in III.items() if n in byname)
print("paper III sample rows: its l, b equal the GLAT, GLON columns of paper II on", same, "of", len(III))
assert (same, len(III)) == (30, 30)

# 2. V/81: the pair belongs to the position of another row
T = [r for r in rows if r["table"] == "V/81/catalog"]
G = [r for r in T if r["a"] is not None]
P = [r for r in T if r["own"]]
# the file's l,b were evidently computed from the B1900 numbers read as B1950: used only to find the source row
raw = {}
for r in P:
    ra = 15*(float(r["rah"]) + float(r["ram"] or 0)/60)
    de = (float(r["ded"]) + float(r["dem"] or 0)/60) * (-1 if r["design"] == "-" else 1)
    raw[r["record"]] = to_gal(ra, de)
moved, offsets, dist_other, dist_own, dist_rows = [], collections.Counter(), 0, 0, 0
for r in G:
    best = min(P, key=lambda s: sep((r["a"], r["b"]), raw[s["record"]]))
    d = sep((r["a"], r["b"]), raw[best["record"]])
    assert d < 0.3
    off = int(best["record"]) - int(r["record"])
    offsets[off] += 1
    if off:
        moved.append(r)
        V, Mv, D, V2 = num(r["vmag"]), num(r["mv"]), num(r["dist_pc"]), num(best["vmag"])
        if None not in (V, Mv, D, V2):
            dist_rows += 1
            dist_other += abs(10**((V2 - Mv + 5)/5)/D - 1) < 0.02
            dist_own += abs(10**((V - Mv + 5)/5)/D - 1) < 0.02
print("V/81 rows with l,b", len(G), "| pair belongs to another row", len(moved), "| rows further down",
      min(o for o in offsets if o), "to", max(offsets))
print("V/81 of those, listed distance follows from the other row's V and this row's Mv:", dist_other,
      "of", dist_rows, "| from this row's own V and Mv:", dist_own)
byrec = {r["record"]: r for r in T}
def hm(r):   # reduced proper motion, V + 5 log10(proper motion in arcsec per year) + 5
    V, x, y = num(r["vmag"]), num(r["pm_ra"]), num(r["pm_de"])
    return None if None in (V, x, y) or not (x or y) else V + 5*math.log10(math.hypot(x, y)/1000) + 5
hm_rows = hm_other = hm_own = 0
for r in moved:
    best = min(P, key=lambda s: sep((r["a"], r["b"]), raw[s["record"]]))
    H, a1, a2 = num(r["hm"]), hm(best), hm(r)
    if None not in (H, a1, a2):
        hm_rows += 1
        hm_other += abs(a1 - H) < 0.16
        hm_own += abs(a2 - H) < 0.16
zd = sum(abs(abs(num(r["dist_pc"])*math.sin(R(r["b"]))) - abs(num(r["zdis"]))) < max(2, 0.01*abs(num(r["zdis"]))) for r in G)
print("V/81 Hm follows the other row:", hm_other, "of", hm_rows, "| this row:", hm_own, "| Zdis = Dist sin(listed b):", zd, "of", len(G))
assert (hm_rows, hm_other, zd) == (291, 291, 343)
far = sum(labelled_off(r, 1.0) for r in moved)
print("V/81 moved rows more than 1 deg from the row's own position:", far)
assert (len(G), len(moved), dist_rows, dist_other) == (343, 320, 320, 320)

# 3. J/A+A/308/573: rows 2 to 71
T = [r for r in rows if r["table"] == "J/A+A/308/573/table1"]
block = [r for r in T if 2 <= int(r["record"]) <= 71 and labelled_off(r, 0.1)]
rest = [r for r in T if int(r["record"]) >= 72]
big = max(sep((r["a"], r["b"]), r["own"]) for r in block)
print("J/A+A/308/573 rows 2-71 off by more than 0.1 deg:", len(block), "| largest", round(big, 2),
      "| rows 72-%d off:" % len(T), sum(labelled_off(r, 0.1) for r in rest),
      "| largest", round(max(sep((r["a"], r["b"]), r["own"]) for r in rest), 3))
assert len(block) == 65 and not any(labelled_off(r, 0.1) for r in rest)

# the IRAS name (hhmmt+ddmm, 1950) against the row's own right ascension and declination
bad = 0
for r in T:
    n = r["name"]
    ra = (float(n[0:2]) + float(n[2:5])/10/60)*15
    de = float(n[6:8]) + float(n[8:10])/60
    de = -de if n[5] == "-" else de
    own = (15*(float(r["rah"]) + float(r["ram"])/60 + float(r["ras"])/3600),
           (float(r["ded"]) + float(r["dem"])/60 + float(r["des"])/3600) * (-1 if r["design"] == "-" else 1))
    bad += sep((ra, de), own) > 0.05
print("J/A+A/308/573 rows whose IRAS name disagrees with their RA/Dec by more than 0.05 deg:", bad, "of", len(T))
assert bad == 0

def load(name):
    return list(csv.DictReader(open(os.path.join(HERE, name), encoding="utf8")))
simbad = load("simbad_rows.csv")

# 4. J/AJ/153/252: the pair is the position of another row
T = [r for r in rows if r["table"] == "J/AJ/153/252/table2"]
bad = [r for r in T if labelled_off(r, 0.1)]
blockA = [r for r in bad if 302 <= int(r["record"]) <= 605]
source = []
for r in blockA:
    best = min((x for x in T if x is not r), key=lambda x: sep((r["a"], r["b"]), x["own"]))
    assert sep((r["a"], r["b"]), best["own"]) <= 0.01
    source.append(int(best["record"]))
steps = [s - int(r["record"]) for s, r in zip(source, blockA)]
inside = sum(302 <= s <= 605 for s in source)
print("J/AJ/153/252 rows", len(T), "| rows off in 302-605:", len(blockA), "| pair is another row's position:", len(source),
      "| source rows inside 302-605:", inside, "| steps from", min(steps), "to", max(steps),
      "| most common step", collections.Counter(steps).most_common(1),
      "| rows of the span that agree:", sum(not labelled_off(r, 0.1) for r in T if 302 <= int(r["record"]) <= 605),
      "| off elsewhere:", len(bad) - len(blockA))
assert (len(T), len(blockA), len(source), inside, len(bad)) == (610, 273, 273, 272, 274)
byA = {r["record"]: r for r in blockA}
S = [x for x in simbad if x["table"] == "J/AJ/153/252/table2" and x["record"] in byA]
eq = sum(sep((float(x["ra_deg"]), float(x["dec_deg"])), byA[x["record"]]["p"]) <= 0.01 for x in S)
gl = sum(sep(to_gal2000(float(x["ra_deg"]), float(x["dec_deg"])), (byA[x["record"]]["a"], byA[x["record"]]["b"])) <= 0.1 for x in S)
own_paper = sum(x["coo_bibcode"] == "2017AJ....153..252L" for x in S)
print("J/AJ/153/252 SIMBAD rows:", len(S), "| agree with RA/Dec:", eq, "| with the galactic pair:", gl,
      "| position taken from this paper:", own_paper)
assert eq == len(S) and len(S) >= 10 and gl == 0 and own_paper == 0

# 5. J/MNRAS/473/849: rows 1235-1276, right ascension in hours under a degree heading
T = [r for r in rows if r["table"] == "J/MNRAS/473/849/table1"]
blockM = [r for r in T if labelled_off(r, 0.1)]
src = {x["record"]: x for x in load("mwsc_source.csv")}
hours = sum(abs(r["p"][0] - float(src[r["record"]]["ra_hours"])) < 0.002 and abs(r["p"][1] - float(src[r["record"]]["dec_deg"])) < 0.002
            and abs(r["a"] - float(src[r["record"]]["glon"])) < 0.002 and abs(r["b"] - float(src[r["record"]]["glat"])) < 0.002 for r in blockM)
fit = [sep((r["a"], r["b"]), to_gal2000(15*r["p"][0], r["p"][1])) for r in blockM]
print("J/MNRAS/473/849 rows", len(T), "| off:", len(blockM), "| rows", blockM[0]["record"], "to", blockM[-1]["record"],
      "| same as Schmeja et al. with RA in hours:", hours, "| fit with RA times 15:", sum(d <= 0.1 for d in fit),
      "| largest", round(max(fit), 3), "| other rows, largest", round(max(sep((r["a"], r["b"]), r["own"]) for r in T if r not in blockM), 3))
assert (len(T), len(blockM), hours, sum(d <= 0.1 for d in fit)) == (1276, 42, 42, 42)
byM = {r["record"]: r for r in blockM}
S = [x for x in simbad if x["table"] == "J/MNRAS/473/849/table1"]
asdeg = sum(sep((float(x["ra_deg"]), float(x["dec_deg"])), byM[x["record"]]["p"]) <= 0.01 for x in S)
cites = sum(x["coo_bibcode"] == "2018MNRAS.473..849D" for x in S)
print("SIMBAD clusters:", len(S), "| at the served number read as degrees:", asdeg, "| citing this table's paper:", cites)
assert (len(S), asdeg, cites) == (42, 42, 42)

total = (4310 - as_label) + len(moved) + len(block) + len(blockA) + len(blockM)
print("faulty rows in the five tables:", total, "| outside the exchange of names:", len(moved) + len(block) + len(blockA) + len(blockM))
assert total == 5004

# tables and rows compared, and planted faults
done = load("tables_compared.csv")
used = [x for x in done if int(x["rows_compared"]) > 0]
for run in "12":
    print("run", run, "tables", sum(x["run"] == run for x in used), "rows", sum(int(x["rows_compared"]) for x in used if x["run"] == run))
print("both runs:", len(used), "tables,", sum(int(x["rows_compared"]) for x in used), "rows")
assert (len(used), sum(int(x["rows_compared"]) for x in used)) == (559, 1337260)
status = collections.Counter(x["status"] for x in load("tables_listed.csv"))
unread = sum(v for k, v in status.items() if k not in ("compared", "control"))
print("listed tables:", sum(status.values()), dict(status), "| not read:", unread)
assert (sum(status.values()), unread) == (734, 222)
for x in load("controls.csv"):
    print("planted blocks, run", x["run"], "draw", x["draw"], ":", x["found"], "of", x["asked"],
          "= %.1f%%" % (100*int(x["found"])/int(x["asked"])))

with open(os.path.join(HERE, "right_values.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("table record name listed_glon listed_glat right_glon right_glat right_dist_pc right_ra_deg".split())
    for r in [x for x in rows if x["table"] == "J/ApJS/103/433/table3"] + moved + block + blockA + blockM:
        if r["table"] == "J/MNRAS/473/849/table1":   # the galactic pair is right; the right ascension is not
            w.writerow([r["table"], r["record"], r["name"], r["col_a"], r["col_b"], r["col_a"], r["col_b"], "",
                        "%.3f" % (15*r["p"][0])])
            continue
        D = ""
        if r["table"] == "V/81/catalog" and r["vmag"] and r["mv"]:
            D = round(10**((float(r["vmag"]) - float(r["mv"]) + 5)/5), 1)
        w.writerow([r["table"], r["record"], r["name"], r["col_a"], r["col_b"],
                    "%.2f" % r["own"][0], "%.2f" % r["own"][1], D, ""])

with open(os.path.join(HERE, "chart.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["group", "record", "offset_deg"])
    for t in ("J/ApJS/103/433/table3", "V/81/catalog", "J/A+A/308/573/table1",
              "J/AJ/153/252/table2", "J/MNRAS/473/849/table1"):
        S = [x for x in rows if x["table"] == t and x["a"] is not None]
        for x in S[::max(1, len(S)//200)]:
            d = sep((x["a"], max(-90.0, min(90.0, x["b"]))), x["own"])
            w.writerow([t, x["record"], "%.2f" % d])
