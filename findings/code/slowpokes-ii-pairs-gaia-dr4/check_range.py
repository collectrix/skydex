#!/usr/bin/env python3
"""Share of the whole SLoWPoKES-II list that does not move together, under several weightings.

The tested pairs are not a fair sample of the list: Gaia measures near, bright pairs more easily.
Each weighting below takes the verdicts of the tested pairs (pairs_1.csv to pairs_3.csv) and
corrects them to the make-up of the whole list. The lowest and highest results give the range
55 to 62 per cent. Needs numpy only and the files beside this one.

whole_list_1.csv to whole_list_6.csv hold all 105,537 pairs of the list, from the columns of
VizieR J/AJ/150/57: sep (arcsec), dist (mean of the two printed distances, pc), printed (chance
alignment probability), imag (fainter i magnitude), rz (redder r-z colour).
pairs_colours.csv holds imag and rz for the pairs in pairs_1.csv to pairs_3.csv.
"""
import csv, pathlib
import numpy as np

HERE = pathlib.Path(__file__).parent


def read(*names):
    return [r for n in names for r in csv.DictReader(open(HERE / n))]


def table(rows, names):
    return {k: np.array([float(r[k]) for r in rows]) for k in names}


whole = table(read(*("whole_list_%d.csv" % i for i in range(1, 7))), ("sep", "dist", "printed", "imag", "rz"))

colours = {(r["slw"], r["cat_sep"]): r for r in read("pairs_colours.csv")}
pairs = [r for r in read("pairs_1.csv", "pairs_2.csv", "pairs_3.csv") if r["verdict"] in ("shares", "does not")]
tested = table([dict(colours[r["slw"], r["cat_sep"]], sep=r["cat_sep"], dist=r["dist"], printed=r["printed"]) for r in pairs],
               ("sep", "dist", "printed", "imag", "rz"))
bad = np.array([r["verdict"] == "does not" for r in pairs], float)


def binned(edges):
    """Share in each cell of the tested pairs (10 or more), averaged over the pairs of the list in those cells."""
    def cell(t):
        return sum(np.searchsorted(e, t[name], "right") * 100 ** i for i, (name, e) in enumerate(edges.items()))
    mine, theirs = cell(tested), cell(whole)
    total = count = 0
    for c in np.unique(mine):
        z = mine == c
        if z.sum() >= 10:
            n = (theirs == c).sum()
            total += n * bad[z].mean()
            count += n
    return total / count


def fitted():
    """Logistic fit of the verdicts in five quantities, then the mean of the fit over every pair of the list."""
    def five(t):
        return np.c_[np.log(t["sep"]), np.log(t["dist"]), t["printed"] * 20, t["imag"] - 18.5, t["rz"] - 1]
    mean, sd = five(tested).mean(0), five(tested).std(0)

    def terms(t):   # a constant, the five, their squares, and each of the other four times separation
        c = (five(t) - mean) / sd
        return np.c_[np.ones(len(c)), c, c ** 2, c[:, :1] * c[:, 1:]]
    m, b = terms(tested), np.zeros(15)
    for _ in range(50):          # Newton steps, with a weak penalty of 0.1 on the coefficients
        p = 1 / (1 + np.exp(-m @ b))
        step = np.linalg.solve((m * (p * (1 - p))[:, None]).T @ m + 0.1 * np.eye(15), m.T @ (p - bad) + 0.1 * b)
        b -= step
    assert abs(step).max() < 1e-8, "fit did not converge"
    return (1 / (1 + np.exp(-terms(whole) @ b))).mean()


results = [
    ("separation only", binned({"sep": [2, 4, 6, 8, 10, 12, 15]})),
    ("printed probability, separation, distance", binned({"printed": [.01, .025], "sep": [4, 8, 12], "dist": [600, 1000, 1500]})),
    ("separation, distance (finer)", binned({"sep": [2, 4, 6, 8, 12], "dist": [400, 600, 800, 1000, 1250, 1500, 1800]})),
    ("separation, distance, i magnitude", binned({"sep": [4, 8, 12], "dist": [600, 1000, 1500], "imag": [17.5, 18.5, 19.3]})),
    ("separation, distance, r-z colour", binned({"sep": [4, 8, 12], "dist": [600, 1000, 1500], "rz": [.8, 1.2, 1.8]})),
    ("fit in all five quantities", fitted()),
]
print("%d pairs in the list, %d tested pairs with a clear verdict, %.1f%% of them do not move together"
      % (len(whole["sep"]), len(bad), 100 * bad.mean()))
for name, share in results:
    print("  %-45s %.1f%%" % (name, 100 * share))
low, high = min(s for _, s in results), max(s for _, s in results)
print("range %.1f to %.1f per cent, rounded %.0f to %.0f" % (100 * low, 100 * high, 100 * low, 100 * high))
assert len(whole["sep"]) == 105537 and len(bad) == 4263
assert (round(100 * low), round(100 * high)) == (55, 62)
