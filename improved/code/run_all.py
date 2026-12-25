"""python3 code/run_all.py <inputs folder>

Runs Table V of Autor, Katz and Krueger (1998) from the authors' file of industry cells, and checks it against the
authors' log, the file their code saves mid-chain, and the printed table. Results go to out/.
test/printed_table_v.tsv has a place for each of the 64 printed numbers of Table V. Only the three of the main result are
filled in. The others can be typed in from page 1190 of the article; empty places are not checked.
"""
import csv
import hashlib
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import authors_log as L
import table5 as T

ZIP = "akk-comp_table5.zip"
PARTS = {"part1": ["dusecpu"], "part2": ["dusecpu", "edlag74"]}


def regressions(d):
    coefs, fits = {}, {}
    for part, xs in PARTS.items():
        for y in T.OUTCOMES:
            rows, fit = T.wls(d, y, xs)
            fits[part, y] = fit
            coefs.update({(part, y, r["term"]): r for r in rows})
    return coefs, fits


def main(inputs, out=ROOT / "out"):
    path = Path(inputs) / ZIP
    if not path.exists():
        raise SystemExit(f"STOP: {ZIP} is not in the inputs folder. inputs/SOURCES.tsv has its public address.")
    z = zipfile.ZipFile(path)
    names = {Path(n).name: n for n in z.namelist()}
    for need in ("cps1-mf.dta", "temp1.dta", "MKTab5.log"):
        if need not in names:
            raise SystemExit(f"STOP: {need} is not in {ZIP}.")
    cells = pd.read_stata(z.open(names["cps1-mf.dta"]), convert_categoricals=False)
    saved = pd.read_stata(z.open(names["temp1.dta"]), convert_categoricals=False)
    log = z.read(names["MKTab5.log"]).decode("latin-1")
    out.mkdir(exist_ok=True)
    checks = []

    def check(name, ours, target, ok):
        checks.append((name, ours, target, "passed" if ok else "FAILED"))

    # results
    d, left = T.sample(cells)
    coefs, fits = regressions(d)
    with open(out / "table_v.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["part", "outcome", "term", "coefficient", "standard_error", "n", "r2"])
        for (p, y, t), r in coefs.items():
            w.writerow([p, y, t, f"{r['coef']:.7f}", f"{r['se']:.7f}", fits[p, y]["n"], f"{fits[p, y]['r2']:.4f}"])
    with open(out / "industries_dropped.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["ind7090", "reason"])
        w.writerows(left)
        w.writerows((int(i), "no lagged education in 1974: leaves part (2) only") for i in d.index[d.edlag74.isna()])

    # 1 printed table
    printed = pd.read_csv(ROOT / "test" / "printed_table_v.tsv", sep="\t", dtype=str, keep_default_na=False)
    places = len(printed)
    printed = printed[printed.printed.str.strip() != ""]
    if not ((printed.part == "part1") & (printed.outcome == "dcoll") & (printed.term == "dusecpu") & (printed.stat == "coef")).any():
        raise SystemExit("STOP: the main number (part1, dcoll, dusecpu, coef) is empty in test/printed_table_v.tsv.")
    bad = 0
    for r in printed.itertuples():
        if r.stat in ("coef", "se"):
            v = coefs[r.part, r.outcome, r.term][r.stat]
        elif r.stat == "mean":
            v = T.wmean(d, r.outcome, "dwt")["mean"]  # the authors compute it once, on all industries of part 1
        else:
            v = fits[r.part, r.outcome][r.stat]
        dec = len(r.printed.split(".")[1]) if "." in r.printed else 0
        ok = f"{v:.{dec}f}" == f"{float(r.printed):.{dec}f}"
        bad += not ok
        main_row = (r.part, r.outcome, r.term) == ("part1", "dcoll", "dusecpu")
        if main_row or not ok:
            check(f"Table V, {r.part}, {r.outcome}, {r.term or ''} {r.stat}" + (" (MAIN NUMBER)" if main_row and r.stat == "coef" else ""),
                  f"{v:.7f}", r.printed, ok)
    check(f"Table V, printed numbers that round to the printed digits ({len(printed)} of {places} filled in)", len(printed) - bad, len(printed), bad == 0)

    # 2 authors' log
    target, wide_gap, worst = L.parse(log), [], 0.0
    for block, var, term, stat, shown in target:
        if block.startswith("part"):
            v = coefs[block, var, term][stat] if term else fits[block, var][stat]
        else:
            w = None if block == "plain" else (f"weight{var[-2:]}" if var[-2:] in ("79", "93") else "dwt")
            v = T.wmean(d, var, w)[stat]
        gap = abs(float(v) - float(shown)) / L.unit(shown)
        worst = max(worst, gap)
        if gap > 0.5 + 1e-6:
            wide_gap.append((block, var, term, stat, f"{float(v):.10g}", shown, f"{gap:.2f}"))
    reg = [t for t in target if t[0].startswith("part")]
    check("log: numbers read from the regression blocks (10 equations: 6 fit numbers each, 6 for each of 25 coefficients)", len(reg), 210, len(reg) == 210)
    check("log: numbers read from the summary blocks (20 variables with 5 numbers, 15 with 6)", len(target) - len(reg), 190, len(target) - len(reg) == 190)
    check("log: numbers equal within half a unit of the last digit shown", len(target) - len(wide_gap), len(target), not wide_gap)
    check("log: numbers equal within 1.5 units of the last digit shown (largest gap, in units)", f"{worst:.2f}", "1.5 or less", worst <= 1.5)
    for g in wide_gap:
        check("   gap above half a unit: " + " ".join(g[:4]), g[4], g[5], float(g[6]) <= 1.5)

    # 3 file saved mid-chain
    ours = T.education_changes(cells)
    s = saved.set_index("ind7090").sort_index()
    same_rows = list(s.index) == list(ours.index)
    check("temp1.dta: industries", len(ours), len(s), same_rows)
    common = [c for c in s.columns if c in ours.columns]
    check("temp1.dta: variables that we also have", len(common), s.shape[1], len(common) == s.shape[1])
    if same_rows:
        same = sum(int(((s[c].to_numpy("float32") == ours[c].to_numpy("float32")) | (s[c].isna() & ours[c].isna()).to_numpy()).sum()) for c in common)
        check("temp1.dta: cells equal in single precision", same, len(common) * len(s), same == len(common) * len(s))

    # 4 tests that must fail: "passed" here means that the wrong variant misses 0.152
    goal = printed[(printed.part == "part1") & (printed.outcome == "dcoll") & (printed.term == "dusecpu") & (printed.stat == "coef")].printed.iloc[0]
    x = ["dusecpu"]

    def wrong(name, data):
        r = T.wls(data, "dcoll", x)[0][0]
        check(f"must miss: {name}", f"{r['coef']:.4f} (se {r['se']:.4f})", f"not {goal}", f"{r['coef']:.3f}" != f"{float(goal):.3f}")

    wrong("T1 no weights", d.assign(dwt=1.0))
    wrong("T2 computer change 1984 to 1989", T.sample(cells, cpu=(84, 89))[0])
    wrong("T3 computer change shuffled across industries", d.assign(dusecpu=np.random.default_rng(1108).permutation(d.dusecpu.to_numpy())))

    # diagnostics, no pass or fail
    diag = [("base", d), ("industry 122 kept", T.sample(cells, drop=(301,))[0]), ("all in double precision", T.sample(cells, store=T.dbl)[0]),
            ("weight: share of 1993 only", d.assign(dwt=d.weight93))]
    with open(out / "diagnostics.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["variant", "n", "coefficient", "standard_error"])
        for name, data in diag:
            r, fit = T.wls(data, "dcoll", x)
            w.writerow([name, fit["n"], f"{r[0]['coef']:.7f}", f"{r[0]['se']:.7f}"])

    with open(out / "checks.txt", "w") as f:
        f.write("check\tours\ttarget\tresult\n")
        f.writelines("\t".join(map(str, c)) + "\n" for c in checks)
    print((out / "checks.txt").read_text())
    print("sha256 of", ZIP, hashlib.sha256(path.read_bytes()).hexdigest())
    if any(c[3] != "passed" for c in checks):
        raise SystemExit("At least one check FAILED.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Use: python3 code/run_all.py <inputs folder>")
    main(sys.argv[1])
