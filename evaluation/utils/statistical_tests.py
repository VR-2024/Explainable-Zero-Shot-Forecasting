from typing import Dict, List

import numpy as np
from scipy.stats import t, wilcoxon


def diebold_mariano_test(e1: np.ndarray, e2: np.ndarray, h: int = 1, loss: str = "squared"):
    e1 = np.asarray(e1, dtype=float)
    e2 = np.asarray(e2, dtype=float)
    mask = ~(np.isnan(e1) | np.isnan(e2))
    e1 = e1[mask]
    e2 = e2[mask]
    if e1.size < 3 or e2.size < 3:
        return np.nan, np.nan

    if loss == "absolute":
        d = np.abs(e1) - np.abs(e2)
    else:
        d = e1**2 - e2**2

    d_bar = np.mean(d)
    gamma_0 = np.var(d, ddof=1)
    T = len(d)
    sigma2_d = gamma_0
    upper = min(h, T - 1)
    for k in range(1, upper + 1):
        gamma_k = np.cov(d[k:], d[:-k])[0, 1]
        sigma2_d += 2 * (1 - (k / (h + 1e-8))) * gamma_k
    if sigma2_d <= 0:
        return np.nan, np.nan
    dm_stat = d_bar / np.sqrt(sigma2_d / T)
    p_value = 2 * t.sf(np.abs(dm_stat), df=T - 1)
    return float(dm_stat), float(p_value)


def wilcoxon_test(errors_1: np.ndarray, errors_2: np.ndarray):
    errors_1 = np.asarray(errors_1, dtype=float)
    errors_2 = np.asarray(errors_2, dtype=float)
    mask = ~(np.isnan(errors_1) | np.isnan(errors_2))
    errors_1 = errors_1[mask]
    errors_2 = errors_2[mask]
    if errors_1.size < 3 or errors_2.size < 3:
        return np.nan, np.nan
    stat, p = wilcoxon(errors_1, errors_2, zero_method="wilcox", correction=False)
    return float(stat), float(p)


def pairwise_significance(error_map: Dict[str, List[float]], reference_model: str):
    rows = []
    ref = np.asarray(error_map.get(reference_model, []), dtype=float)
    for model, errs in error_map.items():
        if model == reference_model:
            continue
        e = np.asarray(errs, dtype=float)
        n = min(len(ref), len(e))
        dm_stat, dm_p = diebold_mariano_test(ref[:n], e[:n], h=1, loss="absolute")
        w_stat, w_p = wilcoxon_test(ref[:n], e[:n])
        rows.append(
            {
                "reference_model": reference_model,
                "compared_model": model,
                "dm_stat": dm_stat,
                "dm_p_value": dm_p,
                "wilcoxon_stat": w_stat,
                "wilcoxon_p_value": w_p,
            }
        )
    return rows
