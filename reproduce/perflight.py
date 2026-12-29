"""Load the packed per-flight statistics in data/per_flight/ in the form the analysis code expects.

A pack holds one array per statistic, stacked over flights, plus the flight ids ("<key>|ids"). Statistics whose
length differs between flights are stored end to end ("<key>|cat") with their lengths ("<key>|len").
"""

import os

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(REPO, "data", "per_flight")
UPPER = np.triu_indices(24)


class Record(dict):
    """A dict that also answers `.files`, like an open .npz file."""

    @property
    def files(self):
        return list(self)


def load_pack(name):
    """Return {flight id: (statistics, classifier features)}."""
    out = {}
    with np.load(os.path.join(DATA, name + ".npz")) as z:
        for key in (k[:-4] for k in z.files if k.endswith("|ids")):
            kind, stat = key.split("/")
            ids = z[key + "|ids"]
            if key in z.files:
                rows = z[key]
            else:
                rows = np.split(z[key + "|cat"], np.cumsum(z[key + "|len"])[:-1])
            for flight, row in zip(ids, rows):
                out.setdefault(str(flight), (Record(), Record()))[kind == "feat"][stat] = row
    return out


_MOMENTS = {}


def moments(pack, flight):
    """Sums over one flight's TSTR rows: n, Σy, Σy², Σx, Σxy, Σxxᵀ (upper triangle). None if it has no rows."""
    if not _MOMENTS:
        with np.load(os.path.join(DATA, "tstr_moments.npz")) as z:
            for name in (k for k in z.files if not k.endswith("|ids")):
                _MOMENTS[name] = dict(zip(z[name + "|ids"].tolist(), z[name]))
    return _MOMENTS[pack].get(flight)


def _pool(keys):
    m = sum(x for x in (moments(*k) for k in keys) if x is not None)
    xx = np.zeros((24, 24))
    xx[UPPER] = m[51:]
    return m[0], m[1], m[2], m[3:27], m[27:51], xx + np.triu(xx, 1).T


def tstr_r2(train, test, alpha=1.0):
    """R² on `test` of a standardised ridge regression fitted on `train`, from the pooled sums alone."""
    n, sy, _, sx, xy, xx = _pool(train)
    mean = sx / n
    sd = np.sqrt(np.maximum(np.diag(xx) / n - mean**2, 0))
    sd[sd == 0] = 1.0
    cov = (xx - n * np.outer(mean, mean)) / np.outer(sd, sd)
    w = np.linalg.solve(cov + alpha * np.eye(24), (xy - mean * sy) / sd) / sd
    b = sy / n - w @ mean
    n, sy, yy, sx, xy, xx = _pool(test)
    sse = yy - 2 * (w @ xy + b * sy) + w @ xx @ w + 2 * b * (w @ sx) + n * b**2
    return float(1 - sse / (yy - sy**2 / n))
