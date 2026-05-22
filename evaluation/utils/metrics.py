import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def compute_all_metrics(y_true, y_pred, train=None):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    mask = ~(np.isnan(y_true) | np.isnan(y_pred))
    y_true = y_true[mask]
    y_pred = y_pred[mask]

    if y_true.size == 0:
        return {
            "mae": np.nan,
            "rmse": np.nan,
            "smape": np.nan,
            "mape": np.nan,
            "r2": np.nan,
            "mase": np.nan,
        }

    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    denom = np.abs(y_true) + np.abs(y_pred) + 1e-8
    smape = np.mean(2.0 * np.abs(y_true - y_pred) / denom) * 100.0

    mape_mask = y_true != 0
    mape = (
        np.mean(np.abs((y_true[mape_mask] - y_pred[mape_mask]) / y_true[mape_mask])) * 100.0
        if mape_mask.any()
        else np.nan
    )

    r2 = r2_score(y_true, y_pred) if y_true.size > 1 else np.nan

    mase = np.nan
    if train is not None:
        train_arr = np.asarray(train, dtype=float)
        train_arr = train_arr[~np.isnan(train_arr)]
        if train_arr.size > 1:
            naive = np.abs(np.diff(train_arr))
            denom_mase = np.mean(naive) if naive.size > 0 else np.nan
            if denom_mase and not np.isnan(denom_mase):
                mase = mae / denom_mase

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "smape": float(smape),
        "mape": float(mape) if not np.isnan(mape) else np.nan,
        "r2": float(r2) if not np.isnan(r2) else np.nan,
        "mase": float(mase) if not np.isnan(mase) else np.nan,
    }
