# Extracted from BMProjects/MotionCoach 6b00b3f, align.py. MIT, see MotionCoach-LICENSE.txt
import numpy as np
MISSING_COST = 2.0   # cost of a cell where too few features are measurable on both sides


def cost_matrix(R: np.ndarray, U: np.ndarray, scales: np.ndarray, min_valid: int = 3,
                chunk: int = 256) -> np.ndarray:
    """Mean absolute standardised difference over mutually valid features. (N,K),(M,K) -> (N,M) float32."""
    min_valid = min(min_valid, R.shape[1])
    Rs = (R / scales).astype(np.float32)
    Us = (U / scales).astype(np.float32)
    Rv, Uv = np.isfinite(Rs), np.isfinite(Us)
    Rz, Uz = np.nan_to_num(Rs), np.nan_to_num(Us)
    N, M = len(R), len(U)
    C = np.empty((N, M), dtype=np.float32)
    for s in range(0, N, chunk):
        r, rv = Rz[s:s + chunk, None, :], Rv[s:s + chunk, None, :]
        both = rv & Uv[None]
        d = np.abs(r - Uz[None]) * both
        n = both.sum(axis=2)
        with np.errstate(invalid="ignore", divide="ignore"):
            c = np.minimum(d.sum(axis=2) / n, 3.0)   # cap so a single wild frame cannot dominate
        c[n < min_valid] = MISSING_COST
        C[s:s + chunk] = c
    return C


def smooth_nan(F: np.ndarray, win: int) -> np.ndarray:
    """NaN-aware centred moving average along time."""
    if win <= 1:
        return F
    k = np.ones(win)
    ok = np.isfinite(F)
    num = np.apply_along_axis(lambda c: np.convolve(c, k, "same"), 0, np.where(ok, F, 0.0))
    den = np.apply_along_axis(lambda c: np.convolve(c, k, "same"), 0, ok.astype(float))
    with np.errstate(invalid="ignore", divide="ignore"):
        out = num / den
    out[den < win * 0.3] = np.nan
    return out


