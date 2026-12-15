"""Estadística descriptiva y comparación de asignaturas (S2, S4).

Funciones puras sobre los `DataFrame` de `data.py`: reciben una serie o un
`DataFrame` y devuelven `dict` o `DataFrame`. Los gráficos viven en `charts.py`.
"""

from __future__ import annotations

import pandas as pd

from academic_insights.data import GRADES, SUBJECTS, without_zero_final

# Tipos de cuantiles admitidos en `quantiles`.
KINDS = ("cuartiles", "deciles", "percentiles")


def descriptive(series: pd.Series) -> dict[str, float]:
    """Resumen descriptivo de una serie de notas.

    Incluye media, mediana, moda, rango, varianza, desviación estándar, rango
    intercuartílico y los cuartiles Q1, Q2 y Q3.

    La varianza es **muestral** (`ddof=1`, divide por n-1): los datos son una
    muestra de estudiantes, no la población completa, y la varianza muestral es
    la estimación insesgada. La desviación estándar usa el mismo criterio, así su
    cuadrado vuelve a dar la varianza. Los cuartiles usan interpolación lineal
    (el método por defecto de pandas).
    """
    values = pd.to_numeric(series, errors="coerce").dropna()
    q1 = values.quantile(0.25)
    q2 = values.quantile(0.50)
    q3 = values.quantile(0.75)
    modes = values.mode()
    return {
        "media": values.mean(),
        "mediana": values.median(),
        "moda": modes.iloc[0] if not modes.empty else float("nan"),
        "rango": values.max() - values.min(),
        "varianza": values.var(ddof=1),
        "desviación estándar": values.std(ddof=1),
        "rango intercuartílico": q3 - q1,
        "Q1": q1,
        "Q2": q2,
        "Q3": q3,
    }


def quantiles(series: pd.Series, kind: str) -> dict[str, float]:
    """Cuantiles de una serie.

    `kind` debe ser "cuartiles" (Q1–Q3), "deciles" (D1–D9) o "percentiles"
    (P1–P99). Con cualquier otro valor lanza `ValueError` con mensaje en español.
    """
    if kind not in KINDS:
        raise ValueError(
            f"Tipo de cuantil desconocido: '{kind}'. Opciones: {', '.join(KINDS)}."
        )
    values = pd.to_numeric(series, errors="coerce").dropna()
    if kind == "cuartiles":
        points = [(f"Q{i}", i / 4) for i in range(1, 4)]
    elif kind == "deciles":
        points = [(f"D{i}", i / 10) for i in range(1, 10)]
    else:
        points = [(f"P{i}", i / 100) for i in range(1, 100)]
    return {name: values.quantile(q) for name, q in points}


def describe_grades(df: pd.DataFrame) -> pd.DataFrame:
    """Una fila por período (G1, G2, G3) con las estadísticas descriptivas de cada nota."""
    return pd.DataFrame({grade: descriptive(df[grade]) for grade in GRADES}).T


def compare_subjects(
    df_all: pd.DataFrame, grade: str = "G3", exclude_zero: bool = False
) -> pd.DataFrame:
    """Compara asignaturas: una fila por asignatura con las estadísticas de `grade`.

    `df_all` es el resultado de `load_all` (ambas asignaturas, con la columna
    `subject`). Con `exclude_zero=True` usa `data.without_zero_final` para no
    mezclar a quienes tienen nota final 0 (probablemente no rindieron el examen).
    """
    if grade not in GRADES:
        raise ValueError(f"Nota desconocida: '{grade}'. Opciones: {', '.join(GRADES)}.")
    if exclude_zero:
        df_all = without_zero_final(df_all)
    rows = []
    for name in SUBJECTS.values():
        values = df_all.loc[df_all["subject"] == name, grade]
        row: dict[str, object] = {"asignatura": name, "observaciones": int(values.notna().sum())}
        row.update(descriptive(values))
        rows.append(row)
    return pd.DataFrame(rows)
