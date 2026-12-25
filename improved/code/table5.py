"""Table V of Autor, Katz and Krueger (1998), translated from the authors' Stata program MkTab5.do.

Stata stores new variables in single precision. f32() does the same: computed in double, rounded when stored.
"""
import numpy as np
import pandas as pd
from scipy import stats

OUTCOMES = ["dcoll", "dsc", "dhs", "dlhs", "deduc"]
SHARES = {"lesshs": "lhs", "hs": "hs", "somecoll": "sc", "coll": "coll", "educomp": "educ", "weight": "weight"}


def f32(x):
    return np.asarray(x, dtype="float64").astype("float32")


def dbl(x):
    return np.asarray(x, dtype="float64")


def wide(cells, names, years):
    """One row per industry, one column per variable and year (Stata: reshape wide)."""
    d = cells[cells.year.isin(years)]
    if d.duplicated(["ind7090", "year"]).any():
        raise SystemExit("STOP: an industry appears twice in one year")
    out = d.pivot(index="ind7090", columns="year", values=names)
    out.columns = [f"{v}{y}" for v, y in out.columns]
    return out.sort_index()


def education_changes(cells, y0=79, y1=93, lag=74, store=f32):
    """The file temp1.dta of the authors: shares by year and their annual changes."""
    t = wide(cells.rename(columns=SHARES), list(SHARES.values()), [y0, y1, lag])
    yrs = float(y1 - y0)
    for v in ["educ", "lhs", "hs", "sc", "coll"]:
        t["d" + v] = store(100 * (dbl(t[f"{v}{y1}"]) - dbl(t[f"{v}{y0}"])) / yrs)
    t[f"edlag{lag}"] = store(10 * dbl(t[f"educ{lag}"]))
    return t


def sample(cells, y0=79, y1=93, lag=74, cpu=(84, 93), drop=(122, 301), store=f32):
    """The regression sample, with the weights. Returns the sample and the list of industries that left."""
    t = education_changes(cells, y0, y1, lag, store)
    c = wide(cells.rename(columns={"usecompw": "usecpu"}), ["usecpu"], list(cpu))
    c["dusecpu"] = store((dbl(c[f"usecpu{cpu[1]}"]) - dbl(c[f"usecpu{cpu[0]}"])) * 10)
    m = c.join(t, how="outer")
    log = []
    incomplete = m[["dusecpu", *OUTCOMES]].isna().any(axis=1)
    log += [(int(i), "a change is missing") for i in m.index[incomplete]]
    m = m[~incomplete]
    suspect = m.index.isin(drop)
    log += [(int(i), "dropped by the authors' code as suspect") for i in m.index[suspect]]
    m = m[~suspect].copy()
    for y in (y1, y0):
        total = float(store(dbl(m[f"weight{y}"]).sum()))
        m[f"weight{y}"] = store(dbl(m[f"weight{y}"]) / total)
    a, b = dbl(m[f"weight{y1}"]), dbl(m[f"weight{y0}"])
    m["dwt"] = store(a * b / (a + b))
    return m, log


def wls(d, y, xs, w="dwt"):
    """Weighted least squares with a constant; analytic weights; classical errors over n-k."""
    d = d.dropna(subset=[y, *xs, w])
    X = np.column_stack([dbl(d[x]) for x in xs] + [np.ones(len(d))])
    Y, W = dbl(d[y]), dbl(d[w])
    W = W * len(d) / W.sum()
    n, k = X.shape
    XtX = np.linalg.inv(X.T @ (X * W[:, None]))
    b = XtX @ (X.T @ (W * Y))
    ssr = float(W @ (Y - X @ b) ** 2)
    tss = float(W @ (Y - W @ Y / W.sum()) ** 2)
    s2 = ssr / (n - k)
    se = np.sqrt(np.diag(XtX) * s2)
    q = stats.t.ppf(0.975, n - k)
    r2 = 1 - ssr / tss
    F = (r2 / (k - 1)) / ((1 - r2) / (n - k))
    rows = [dict(outcome=y, term=t, coef=b[i], se=se[i], t=b[i] / se[i], p=2 * stats.t.sf(abs(b[i] / se[i]), n - k),
                 lo=b[i] - q * se[i], hi=b[i] + q * se[i]) for i, t in enumerate([*xs, "_cons"])]
    return rows, dict(outcome=y, n=n, parms=k, rmse=np.sqrt(s2), r2=r2, F=F, p=stats.f.sf(F, k - 1, n - k))


def wmean(d, v, w=None):
    """Stata's summarize: n, sum of weights, mean, standard deviation, minimum, maximum."""
    d = d.dropna(subset=[v])
    x = dbl(d[v])
    ww = np.ones(len(x)) if w is None else dbl(d[w])
    m = ww @ x / ww.sum()
    sd = np.sqrt(ww @ (x - m) ** 2 / ww.sum() * len(x) / (len(x) - 1))
    return dict(variable=v, n=len(x), weight=ww.sum(), mean=m, sd=sd, min=x.min(), max=x.max())
