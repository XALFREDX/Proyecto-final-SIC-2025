"""
Entrena y evalúa baselines (Moving Average y Regresión Lineal)
Guarda métricas por presentación en: Proyecto/exports/baselines_results.csv

Ejecución:
    python Proyecto/ml/train_baselines.py
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

THIS_DIR = Path(__file__).resolve().parent
PROYECTO_DIR = THIS_DIR.parent
EXPORTS_DIR = PROYECTO_DIR / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

FEATURES_CSV = EXPORTS_DIR / "features_v1.csv"
CLEANED_CSV = EXPORTS_DIR / "cleaned_data-v1.csv"
OUTPUT_CSV = EXPORTS_DIR / "baselines_results.csv"


def load_data():
    if FEATURES_CSV.exists():
        df = pd.read_csv(FEATURES_CSV, encoding='utf-8', low_memory=False)
        name_col = 'DESCRIPCIÓN_LIMPIA' if 'DESCRIPCIÓN_LIMPIA' in df.columns else df.columns[0]
        price_col = 'PRECIO_UNITARIO' if 'PRECIO_UNITARIO' in df.columns else df.columns[1]
    elif CLEANED_CSV.exists():
        df = pd.read_csv(CLEANED_CSV, encoding='utf-8', low_memory=False)
        name_col = 'DESCRIPCIÓN_LIMPIA' if 'DESCRIPCIÓN_LIMPIA' in df.columns else ( 'DESCRIPCIÓN' if 'DESCRIPCIÓN' in df.columns else df.columns[0])
        price_col = 'PRECIO_UNITARIO' if 'PRECIO_UNITARIO' in df.columns else [c for c in df.columns if 'PRECIO' in c.upper()][0]
    else:
        raise FileNotFoundError('No se encontró features_v1.csv ni cleaned_data-v1.csv en exports/')
    return df, name_col, price_col


def evaluate_groups(df, name_col, price_col, test_size=0.2, min_count=5, window=3):
    results = []
    groups = df[name_col].dropna().unique()
    for g in groups:
        sub = df[df[name_col] == g].copy()
        # try to sort by group order if available
        if '__group_order' in sub.columns:
            sub = sub.sort_values('__group_order')
        sub_prices = pd.to_numeric(sub[price_col], errors='coerce').dropna().values
        n = len(sub_prices)
        if n < min_count:
            continue
        if test_size and 0 < test_size < 1:
            split = max(1, int(n * (1 - test_size)))
        else:
            split = n
        y_train = sub_prices[:split]
        y_test = sub_prices[split:]
        # Linear regression baseline
        mae_lin = rmse_lin = None
        if len(y_test) > 0 and len(y_train) >= 2:
            X_train = np.arange(len(y_train)).reshape(-1,1)
            X_test = np.arange(len(y_train), len(y_train) + len(y_test)).reshape(-1,1)
            model = LinearRegression()
            try:
                model.fit(X_train, y_train)
                y_pred_lin = model.predict(X_test)
                mae_lin = float(mean_absolute_error(y_test, y_pred_lin))
                rmse_lin = float(mean_squared_error(y_test, y_pred_lin, squared=False))
            except Exception:
                mae_lin = None
                rmse_lin = None
        # Moving average baseline (iterative like forecast_ma)
        mae_ma = rmse_ma = None
        if len(y_test) > 0:
            history = list(y_train)
            preds = []
            for actual in y_test:
                if len(history) >= window:
                    pred = float(np.mean(history[-window:]))
                else:
                    pred = float(np.mean(history)) if len(history)>0 else float('nan')
                preds.append(pred)
                history.append(actual)
            preds = np.array(preds)
            mae_ma = float(np.mean(np.abs(y_test - preds)))
            rmse_ma = float(np.sqrt(np.mean((y_test - preds)**2)))

        results.append({
            'presentacion': g,
            'count': int(n),
            'mae_linear': mae_lin,
            'rmse_linear': rmse_lin,
            'mae_ma': mae_ma,
            'rmse_ma': rmse_ma
        })
    return pd.DataFrame(results)


def main(test_size: float = 0.33, min_count: int = 3, window: int = 3):
    df, name_col, price_col = load_data()
    print(f"Datos cargados. Presentaciones únicas: {df[name_col].nunique()} rows={len(df)}")
    res_df = evaluate_groups(df, name_col, price_col, test_size=test_size, min_count=min_count, window=window)
    if res_df.empty:
        print('No hay suficientes series para evaluar baselines.')
        return 2
    res_df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8')
    # resumen agregado (promedio ignorando NaNs)
    summary = {
        'n_series': int(len(res_df)),
        'mean_mae_linear': float(res_df['mae_linear'].dropna().mean()) if not res_df['mae_linear'].dropna().empty else None,
        'mean_rmse_linear': float(res_df['rmse_linear'].dropna().mean()) if not res_df['rmse_linear'].dropna().empty else None,
        'mean_mae_ma': float(res_df['mae_ma'].dropna().mean()) if not res_df['mae_ma'].dropna().empty else None,
        'mean_rmse_ma': float(res_df['rmse_ma'].dropna().mean()) if not res_df['rmse_ma'].dropna().empty else None,
    }
    print('Baselines evaluados. Resumen:')
    for k,v in summary.items():
        print(f"  {k}: {v}")
    print(f"Resultados individuales guardados en: {OUTPUT_CSV}")
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train and evaluate baseline models')
    parser.add_argument('--test-size', type=float, default=0.33, help='proportion of series used as test (e.g. 0.33)')
    parser.add_argument('--min-count', type=int, default=3, help='minimum observations per series to evaluate')
    parser.add_argument('--window', type=int, default=3, help='window size for moving average baseline')
    args = parser.parse_args()
    raise SystemExit(main(test_size=args.test_size, min_count=args.min_count, window=args.window))
