"""Informe de calidad de datos: qué hay, qué falta y qué está fuera de lo esperado."""

from __future__ import annotations

import pandas as pd

from academic_insights.dictionary import VARIABLES

# Atributos que identifican a un mismo estudiante en ambos archivos (según student-merge.R de UCI).
STUDENT_KEY = ["school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
               "Mjob", "Fjob", "reason", "nursery", "internet"]


def out_of_range(df: pd.DataFrame) -> dict[str, int]:
    """Cantidad de valores fuera del rango o de las categorías documentadas, por columna."""
    counts: dict[str, int] = {}
    for column, var in VARIABLES.items():
        if column not in df.columns:
            continue
        values = df[column].dropna()
        if var.values is not None:
            counts[column] = int((~values.isin(var.values)).sum())
        else:
            counts[column] = int(((values < var.min) | (values > var.max)).sum())
    return counts


def column_report(df: pd.DataFrame) -> pd.DataFrame:
    """Una fila por columna: nombre en español, tipos, faltantes, valores distintos y fuera de rango."""
    bad = out_of_range(df)
    rows = []
    for column in df.columns:
        var = VARIABLES.get(column)
        rows.append({
            "columna": column,
            "nombre": var.label if var else column,
            "tipo en el archivo": "numérica" if pd.api.types.is_numeric_dtype(df[column]) else "categórica",
            "tipo según diccionario": var.kind if var else "—",
            "faltantes": int(df[column].isna().sum()),
            "valores distintos": int(df[column].nunique()),
            "fuera de rango": bad.get(column, 0),
        })
    return pd.DataFrame(rows)


def dataset_summary(df: pd.DataFrame) -> dict[str, int]:
    return {
        "observaciones": len(df),
        "variables": df.shape[1],
        "valores faltantes": int(df.isna().sum().sum()),
        "filas duplicadas": int(df.duplicated().sum()),
        "valores fuera de rango": sum(out_of_range(df).values()),
        "nota final 0": int((df["G3"] == 0).sum()),
    }


def students_in_both(mat: pd.DataFrame, por: pd.DataFrame) -> int:
    """Estudiantes que aparecen en Matemática y en Portugués (UCI informa 382)."""
    return len(mat.merge(por, on=STUDENT_KEY))
