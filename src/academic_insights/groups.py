"""Comparación de grupos de estudiantes (S6).

Funciones puras que reciben un `DataFrame` de `load_subject`/`load_all` y devuelven
`DataFrame`. Los gráficos viven en `charts.py` (T8); aquí solo se preparan los datos.

Niveles de asistencia (columna derivada `nivel de asistencia`, a partir de `absences`):
    «0 ausencias» = 0; «1–5» = 1 a 5; «6–15» = 6 a 15; «más de 15» = 16 o más.

Horas de estudio (`tiempo de estudio`, a partir de `studytime`, según student.txt):
    1 «<2 h»; 2 «2–5 h»; 3 «5–10 h»; 4 «>10 h».

En Portugal la escala de calificación es 0–20 y 10 es el mínimo para aprobar: se cuenta
como aprobado a quien tiene `G3 >= 10`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Umbral de aprobación en la escala portuguesa 0–20.
NOTA_APROBACION = 10

NIVEL_ASISTENCIA = "nivel de asistencia"
TIEMPO_ESTUDIO = "tiempo de estudio"

ATTENDANCE_LEVELS = ["0 ausencias", "1–5", "6–15", "más de 15"]
STUDYTIME_LABELS = ["<2 h", "2–5 h", "5–10 h", ">10 h"]

_STUDYTIME_MAP = {1: "<2 h", 2: "2–5 h", 3: "5–10 h", 4: ">10 h"}


def _as_series(values: pd.Series | list) -> pd.Series:
    """Devuelve una Serie (sin copiar si ya lo es) conservando el índice original."""
    return values if isinstance(values, pd.Series) else pd.Series(values)


def attendance_level(absences: pd.Series) -> pd.Series:
    """Clasifica las ausencias en los cuatro niveles ordenados de asistencia.

    Límites: 0 | 1–5 | 6–15 | 16 o más. Devuelve una categórica ordenada.
    """
    series = _as_series(absences)
    niveles = pd.cut(
        series,
        bins=[-0.5, 0.5, 5.5, 15.5, np.inf],
        labels=ATTENDANCE_LEVELS,
        ordered=True,
    )
    return niveles.rename(NIVEL_ASISTENCIA)


def studytime_label(studytime: pd.Series) -> pd.Series:
    """Traduce el código `studytime` (1 a 4) a su etiqueta horaria, como categórica ordenada."""
    series = _as_series(studytime)
    etiquetas = series.map(_STUDYTIME_MAP)
    return pd.Series(
        pd.Categorical(etiquetas, categories=STUDYTIME_LABELS, ordered=True),
        index=series.index,
        name=TIEMPO_ESTUDIO,
    )


def _group_series(df: pd.DataFrame, group_col: str) -> pd.Series:
    """Resuelve la columna de agrupación, admitiendo las columnas derivadas de asistencia y estudio."""
    if group_col == NIVEL_ASISTENCIA:
        return attendance_level(df["absences"])
    if group_col == TIEMPO_ESTUDIO:
        return studytime_label(df["studytime"])
    if group_col in df.columns:
        return df[group_col]
    raise ValueError(
        f"Columna de agrupación desconocida: '{group_col}'. "
        f"Opciones: '{NIVEL_ASISTENCIA}', '{TIEMPO_ESTUDIO}' o una columna existente."
    )


def compare_by(df: pd.DataFrame, group_col: str, grade: str = "G3") -> pd.DataFrame:
    """Compara la nota `grade` entre grupos.

    `group_col` puede ser `nivel de asistencia` (derivada de `absences`), `tiempo de estudio`
    (derivada de `studytime`) o cualquier columna existente. Devuelve, por grupo: `n`, `media`,
    `mediana`, `desviación estándar` y `% aprobados` (G3 >= 10, mínimo para aprobar en Portugal).
    """
    grupo = _group_series(df, group_col).reset_index(drop=True)
    nota = df[grade].reset_index(drop=True)
    datos = pd.DataFrame({"_grupo": grupo, "_nota": nota})

    resultado = datos.groupby("_grupo", observed=True, sort=True).agg(
        n=("_nota", "size"),
        media=("_nota", "mean"),
        mediana=("_nota", "median"),
        desviacion=("_nota", "std"),
        aprobados=("_nota", lambda s: float((s.dropna() >= NOTA_APROBACION).mean() * 100)),
    )
    resultado = resultado.rename(
        columns={"desviacion": "desviación estándar", "aprobados": "% aprobados"}
    )
    return resultado.reset_index().rename(columns={"_grupo": group_col})


def grade_distribution(df: pd.DataFrame, grade: str = "G3") -> pd.DataFrame:
    """Cuenta estudiantes por cada nota de 0 a 20 (rellena con 0 los valores ausentes).

    Devuelve las columnas `nota` (0 a 20) y `cantidad`, una fila por nota.
    """
    conteos = df[grade].value_counts().reindex(range(21), fill_value=0).sort_index()
    return pd.DataFrame({"nota": conteos.index.astype(int), "cantidad": conteos.to_numpy()})
