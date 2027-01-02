"""Counts how many orbit tilts of Jancart et al. (2005) agree with Gaia DR4. Offline, standard library only."""
import csv, math, os, random
here = os.path.dirname(os.path.abspath(__file__))
rows = lambda name: list(csv.DictReader(open(os.path.join(here, name), encoding="utf-8")))


def sigma(a, ea, b, eb, floor_a, floor_b):
    return abs(a - b) / math.hypot(max(ea, floor_a), max(eb, floor_b))


def unpack(rs, names):
    return [tuple(float(r[n]) for n in names) for r in rs]


def chance(v, floor_a, floor_b, turns=20000):
    """Mean number that agree when the Gaia tilts are shuffled among the stars."""
    rng, total, n = random.Random(1), 0, len(v)
    for _ in range(turns):
        p = rng.sample(range(n), n)
        total += sum(sigma(v[k][0], v[k][1], v[p[k]][2], v[p[k]][3], floor_a, floor_b) < 3 for k in range(n))
    return total / turns


stars = rows("tilts.csv")
tested = [r for r in stars if r["tilt_dr4"]]
cols = ("tilt_2005", "error_2005", "tilt_dr4", "error_dr4")
print("listed:", len(stars), " tested:", len(tested))
for group in ("reliable", "other"):
    g = [r for r in tested if r["group"] == group]
    v = unpack(g, cols)
    print(group, "listed", sum(r["group"] == group for r in stars), "tested", len(v))
    for floor in (0, 1, 2):
        s = [sigma(*x, floor, floor) for x in v]
        print("  smallest error allowed", floor, "deg: agree", sum(x < 3 for x in s), "of", len(s))
        if floor == 1:
            print("    differ:", ", ".join("HIP %s (%.1f)" % (r["hip"], x) for r, x in zip(g, s) if x >= 3))
            turned = [r["hip"] for r, x, y in zip(g, s, v)
                      if x >= 3 and sigma(y[0], y[1], 180 - y[2], y[3], 1, 1) < 3]
            print("    would agree with the turning reversed:", turned or "none")
            print("    shuffled: %.1f" % chance(v, 1, 1))
control = unpack(rows("control.csv"), ("tilt_orb6", "error_orb6", "tilt_dr4", "error_dr4"))
print("visual or interferometric orbits: agree", sum(sigma(*x, 2, 1) < 3 for x in control), "of", len(control))
