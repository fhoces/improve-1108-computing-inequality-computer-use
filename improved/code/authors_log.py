"""Reads the numbers in the authors' Stata log (MKTab5.log). Used by the checks only."""
import re

NUM = re.compile(r"^-?(\d+\.?\d*|\.\d+)(e[+-]\d+)?$")


def parse(text):
    """List of (block, variable, term, statistic, number as printed)."""
    start = text.rindex(". FDIFF cps1-mf 79 93 74 ind7090;")
    out, block, eq, part = [], None, None, 0
    for line in text[start:].splitlines():
        s = line.strip()
        if s.startswith(". /*"):
            break
        if s.startswith("Variable |"):
            block = "weighted" if "Weight" in s else "plain"
        elif s.startswith("Equation "):
            block, part = "equation", part + 1
        elif "Std. Err." in s:
            block = "coef"
        elif not s or set(s) <= set("-+") or block is None:
            continue
        elif block == "equation":
            f = s.split()
            if len(f) == 7 and all(NUM.match(x) for x in f[1:]):
                out += [(f"part{part}", f[0], "", k, v) for k, v in zip(["n", "parms", "rmse", "r2", "F", "p"], f[1:])]
        elif "|" in s:
            name, rest = [x.strip() for x in s.split("|", 1)]
            f = rest.split()
            if block == "coef" and not f:
                eq = name
            elif f and all(NUM.match(x) for x in f):
                if block == "coef":
                    out += [(f"part{part}", eq, name, k, v) for k, v in zip(["coef", "se", "t", "p", "lo", "hi"], f)]
                else:
                    keys = ["n", "mean", "sd", "min", "max"] if block == "plain" else ["n", "weight", "mean", "sd", "min", "max"]
                    out += [(block, name, "", k, v) for k, v in zip(keys, f)]
    return out


def unit(printed):
    """Value of one unit in the last digit shown."""
    m, _, e = printed.partition("e")
    decimals = len(m.split(".")[1]) if "." in m else 0
    return 10.0 ** (-decimals + int(e or 0))
