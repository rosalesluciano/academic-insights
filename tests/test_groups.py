import pandas as pd
import pytest

from academic_insights.data import load_subject
from academic_insights.groups import (
    attendance_level,
    compare_by,
    grade_distribution,
    studytime_label,
)

ATTENDANCE_LEVELS = ["0 ausencias", "1–5", "6–15", "más de 15"]
STUDYTIME_LABELS = ["<2 h", "2–5 h", "5–10 h", ">10 h"]


def test_attendance_level_places_values_on_the_documented_bins():
    levels = attendance_level(pd.Series([0, 1, 5, 6, 15, 16]))
    assert list(levels) == ["0 ausencias", "1–5", "1–5", "6–15", "6–15", "más de 15"]
    assert str(levels.dtype) == "category"
    assert levels.cat.ordered
    assert list(levels.cat.categories) == ATTENDANCE_LEVELS


def test_studytime_label_follows_the_student_txt_scale():
    labels = studytime_label(pd.Series([1, 2, 3, 4]))
    assert list(labels) == STUDYTIME_LABELS
    assert list(labels.cat.categories) == STUDYTIME_LABELS


def test_compare_by_returns_the_descriptive_columns_per_group():
    df = pd.DataFrame({
        "grupo": ["A", "A", "B", "B"],
        "G3": [10, 20, 5, 15],
    })
    result = compare_by(df, "grupo")
    assert list(result.columns) == [
        "grupo", "n", "media", "mediana", "desviación estándar", "% aprobados",
    ]
    a = result[result["grupo"] == "A"].iloc[0]
    b = result[result["grupo"] == "B"].iloc[0]
    assert a["n"] == 2
    assert a["media"] == 15
    assert a["mediana"] == 15
    assert a["desviación estándar"] == pytest.approx(7.0710678)
    assert a["% aprobados"] == pytest.approx(100)
    assert b["media"] == 10
    assert b["% aprobados"] == pytest.approx(50)


def test_compare_by_accepts_the_derived_attendance_level():
    df = pd.DataFrame({
        "absences": [0, 0, 3, 3, 20, 20],
        "G3": [10, 20, 10, 20, 0, 5],
    })
    result = compare_by(df, "nivel de asistencia")
    assert list(result["nivel de asistencia"]) == ["0 ausencias", "1–5", "más de 15"]
    assert list(result["n"]) == [2, 2, 2]
    assert list(result["% aprobados"]) == pytest.approx([100, 100, 0])


def test_compare_by_accepts_the_derived_studytime_label():
    df = pd.DataFrame({
        "studytime": [4, 4, 1, 1],
        "G3": [5, 15, 10, 20],
    })
    result = compare_by(df, "tiempo de estudio")
    assert list(result["tiempo de estudio"]) == ["<2 h", ">10 h"]
    assert list(result["n"]) == [2, 2]


def test_compare_by_rejects_an_unknown_group_column_in_spanish():
    with pytest.raises(ValueError, match="Columna de agrupación desconocida: 'inexistente'"):
        compare_by(load_subject("mat"), "inexistente")


def test_grade_distribution_covers_every_grade_on_real_math_data():
    df = load_subject("mat")
    counts = grade_distribution(df)
    assert len(counts) == 21
    assert list(counts["nota"]) == list(range(21))
    assert counts["cantidad"].sum() == len(df)
    assert int(counts.loc[counts["nota"] == 0, "cantidad"].iloc[0]) == 38
