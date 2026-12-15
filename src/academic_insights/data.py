"""Carga del dataset UCI Student Performance (Matemática y Portugués)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
SUBJECTS = {"mat": "Matemática", "por": "Portugués"}
GRADES = ["G1", "G2", "G3"]


def load_subject(subject: str, raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    """Lee student-<subject>.csv. Las notas vienen a veces entre comillas: se convierten a número."""
    if subject not in SUBJECTS:
        raise ValueError(f"Asignatura desconocida: '{subject}'. Opciones: {', '.join(SUBJECTS)}.")
    df = pd.read_csv(raw_dir / f"student-{subject}.csv", sep=";")
    for grade in GRADES:
        df[grade] = pd.to_numeric(df[grade], errors="coerce")
    return df


def load_all(raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    """Ambas asignaturas apiladas, con la columna `subject` (Matemática / Portugués)."""
    frames = [load_subject(code, raw_dir).assign(subject=name) for code, name in SUBJECTS.items()]
    return pd.concat(frames, ignore_index=True)


def without_zero_final(df: pd.DataFrame) -> pd.DataFrame:
    """Quita a quienes tienen nota final 0.

    En una escala de 0 a 20, un 0 casi siempre indica que el estudiante no rindió el examen final,
    no que obtuvo la peor nota posible. Mezclarlos distorsiona promedios y correlaciones.
    """
    return df[df["G3"] > 0].copy()
