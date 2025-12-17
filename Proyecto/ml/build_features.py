"""
Build features from cleaned dataset (no ejecución automática)
Genera: Proyecto/exports/features_v1.csv

Uso: python Proyecto/ml/build_features.py
Este script está pensado para ser ejecutado manualmente. Aquí solo creamos el archivo
con la lógica para generar lags, rolling means y agregados por presentación.
"""
from pathlib import Path
import pandas as pd
import numpy as np

THIS_DIR = Path(__file__).resolve().parent
PROYECTO_DIR = THIS_DIR.parent
EXPORTS_DIR = PROYECTO_DIR / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

INPUT_CSV = EXPORTS_DIR / "cleaned_data-v1.csv"
OUTPUT_CSV = EXPORTS_DIR / "features_v1.csv"


def build_features(df: pd.DataFrame, price_col: str = 'PRECIO_UNITARIO', name_col: str = 'DESCRIPCIÓN_LIMPIA') -> pd.DataFrame:
    # asegurarnos de columnas
    if price_col not in df.columns:
        raise ValueError(f"Columna de precio no encontrada: {price_col}")
    if name_col not in df.columns:
        # intentar otras alternativas
        candidates = [c for c in df.columns if 'DESCRIPC' in c.upper()]
        if candidates:
            name_col = candidates[0]
        else:
            raise ValueError(f"Columna de nombre no encontrada: {name_col}")

    df_local = df.copy()
    # convertir a numérico por si acaso
    df_local[price_col] = pd.to_numeric(df_local[price_col], errors='coerce')

    # ordenar por grupo manteniendo el orden original (si hay fecha, se puede ajustar)
    # crear lags y rolling stats por grupo
    df_local['__group_order'] = df_local.groupby(name_col).cumcount()

    # lags (shift) por grupo
    df_local['lag_1'] = df_local.groupby(name_col)[price_col].shift(1)
    df_local['lag_2'] = df_local.groupby(name_col)[price_col].shift(2)
    df_local['lag_3'] = df_local.groupby(name_col)[price_col].shift(3)

    # rolling means (usamos shift(1) para evitar leakage: stats basadas en valores previos)
    df_local['rm_3'] = df_local.groupby(name_col)[price_col].rolling(window=3, min_periods=1).mean().shift(1).reset_index(level=0, drop=True)
    df_local['rm_7'] = df_local.groupby(name_col)[price_col].rolling(window=7, min_periods=1).mean().shift(1).reset_index(level=0, drop=True)

    # agregados por grupo (transform to align with rows)
    df_local['grp_count'] = df_local.groupby(name_col)[price_col].transform('count')
    df_local['grp_mean'] = df_local.groupby(name_col)[price_col].transform('mean')
    df_local['grp_std'] = df_local.groupby(name_col)[price_col].transform('std').fillna(0)
    df_local['grp_min'] = df_local.groupby(name_col)[price_col].transform('min')
    df_local['grp_max'] = df_local.groupby(name_col)[price_col].transform('max')
    df_local['grp_last'] = df_local.groupby(name_col)[price_col].transform('last')

    # ratios / cambios
    df_local['pct_change_1'] = (df_local[price_col] - df_local['lag_1']) / df_local['lag_1'].replace({0: np.nan})
    df_local['volatility'] = df_local['grp_std'] / df_local['grp_mean'].replace({0: np.nan})

    # indicadores simples
    df_local['has_enough_history'] = (df_local['grp_count'] >= 5).astype(int)

    # columnas resultantes (mantener metadata original + features)
    feature_cols = [name_col, price_col, '__group_order', 'lag_1', 'lag_2', 'lag_3', 'rm_3', 'rm_7',
                    'grp_count', 'grp_mean', 'grp_std', 'grp_min', 'grp_max', 'grp_last',
                    'pct_change_1', 'volatility', 'has_enough_history']

    return df_local[feature_cols]


def main():
    if not INPUT_CSV.exists():
        print(f"Error: no se encontró {INPUT_CSV}. Ejecuta export_cleaned.py primero.")
        return 2

    df = pd.read_csv(INPUT_CSV, encoding='utf-8', low_memory=False)
    print(f"Leyendo cleaned CSV: {INPUT_CSV} (rows={len(df)})")

    df_feat = build_features(df)
    df_feat.to_csv(OUTPUT_CSV, index=False, encoding='utf-8')

    print(f"Features generadas y guardadas en: {OUTPUT_CSV} (rows={len(df_feat)})")
    print("Columnas de features:", ', '.join(df_feat.columns.tolist()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
