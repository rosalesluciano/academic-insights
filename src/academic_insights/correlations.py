"""Correlaciones entre variables (S5).

Implementa las cuatro relaciones que pide la consigna —horas de estudio y
calificaciones, ausencias y rendimiento, primer período y resultado final, y
tiempo de estudio y ausencias— con las dos medidas clásicas:

- Pearson: mide la relación lineal entre dos variables numéricas.
- Spearman: mide la relación monótona; es más adecuada para variables ordinales.

La fuerza se interpreta con el valor absoluto de r:
- |r| < 0,3: débil
- 0,3 <= |r| < 0,5: moderada
- |r| >= 0,5: fuerte

Una correlación no implica causalidad: «Correlación no significa causalidad.»
"""

from __future__ import annotations

import pandas as pd
from scipy import stats

CAUTION = "Correlación no significa causalidad."

# Pares de la consigna S5, con su etiqueta en español.
PAIRS: list[dict[str, str]] = [
    {"x": "studytime", "y": "G3", "etiqueta": "Horas de estudio y calificaciones"},
    {"x": "absences", "y": "G3", "etiqueta": "Ausencias y rendimiento"},
    {"x": "G1", "y": "G3", "etiqueta": "Resultados del primer período y resultado final"},
    {"x": "studytime", "y": "absences", "etiqueta": "Tiempo de estudio y cantidad de ausencias"},
]

# Variables numéricas y ordinales del diccionario; las categóricas no entran en la matriz.
DEFAULT_COLUMNS: tuple[str, ...] = (
    "age", "Medu", "Fedu", "traveltime", "studytime", "failures", "famrel",
    "freetime", "goout", "Dalc", "Walc", "health", "absences", "G1", "G2", "G3",
)


def _fortaleza(r: float) -> str:
    """Clasifica la fuerza según |r| (umbrales 0,3 y 0,5)."""
    magnitud = abs(r)
    if magnitud < 0.3:
        return "débil"
    if magnitud < 0.5:
        return "moderada"
    return "fuerte"


def _direccion(r: float) -> str:
    if r > 0:
        return "positiva"
    if r < 0:
        return "negativa"
    return "nula"


def _numero(valor: float) -> str:
    """Número con dos decimales y coma decimal, al estilo español."""
    return f"{valor:.2f}".replace(".", ",")


def _interpretar(r: float) -> str:
    return f"Correlación {_direccion(r)} {_fortaleza(r)} (r = {_numero(r)}). {CAUTION}"


def correlate(df: pd.DataFrame, x: str, y: str) -> dict[str, float | int | str]:
    """Correlación de Pearson y de Spearman entre dos columnas.

    Descarta las filas con valores faltantes en cualquiera de las dos columnas.
    Devuelve r y p de Pearson, rho y p de Spearman, el n efectivo y una
    `interpretación` en español con la fuerza y la dirección de la relación.
    """
    datos = df[[x, y]].dropna()
    pearson = stats.pearsonr(datos[x], datos[y])
    spearman = stats.spearmanr(datos[x], datos[y])
    r = float(pearson.statistic)
    return {
        "r_pearson": r,
        "p_pearson": float(pearson.pvalue),
        "rho_spearman": float(spearman.statistic),
        "p_spearman": float(spearman.pvalue),
        "n": len(datos),
        "interpretación": _interpretar(r),
    }


def pair_table(df: pd.DataFrame) -> pd.DataFrame:
    """Una fila por cada par de la consigna S5, con su correlación e interpretación."""
    filas = []
    for par in PAIRS:
        resultado = correlate(df, par["x"], par["y"])
        filas.append({"x": par["x"], "y": par["y"], "etiqueta": par["etiqueta"], **resultado})
    return pd.DataFrame(filas)


def correlation_matrix(
    df: pd.DataFrame,
    method: str = "pearson",
    columns: list[str] | None = None,
) -> pd.DataFrame:
    """Matriz de correlación cuadrada sobre las columnas numéricas y ordinales.

    `method` acepta «pearson» (relación lineal) o «spearman» (relación monótona).
    Si no se pasan `columns`, usa las variables numéricas y ordinales por defecto.
    """
    if method not in ("pearson", "spearman"):
        raise ValueError(f"Método desconocido: '{method}'. Opciones: pearson, spearman.")
    seleccion = list(DEFAULT_COLUMNS) if columns is None else list(columns)
    return df[seleccion].corr(method=method)
