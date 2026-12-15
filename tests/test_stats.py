import pandas as pd
import pytest

from academic_insights.data import load_all, load_subject
from academic_insights.stats import compare_subjects, describe_grades, descriptive, quantiles


def test_descriptive_exact_values_on_handmade_series():
    serie = pd.Series([2, 4, 4, 6, 9])
    d = descriptive(serie)
    assert d["media"] == 5
    assert d["mediana"] == 4
    assert d["moda"] == 4
    assert d["rango"] == 7
    assert d["varianza"] == 7  # varianza muestral (ddof=1): 28 / (5 - 1)
    assert d["desviación estándar"] == pytest.approx(7 ** 0.5)
    assert d["Q1"] == 4
    assert d["Q2"] == 4
    assert d["Q3"] == 6
    assert d["rango intercuartílico"] == 2


def test_quantiles_cuartiles():
    assert quantiles(pd.Series([2, 4, 4, 6, 9]), "cuartiles") == {"Q1": 4, "Q2": 4, "Q3": 6}


def test_quantiles_deciles_and_percentiles():
    serie = pd.Series(range(1, 101))
    deciles = quantiles(serie, "deciles")
    assert len(deciles) == 9
    assert deciles["D5"] == pytest.approx(50.5)
    percentiles = quantiles(serie, "percentiles")
    assert len(percentiles) == 99
    assert percentiles["P50"] == pytest.approx(50.5)


def test_quantiles_invalid_kind_raises_spanish_error():
    with pytest.raises(ValueError, match="Tipo de cuantil desconocido"):
        quantiles(pd.Series([1, 2, 3]), "quintiles")


def test_describe_grades_covers_all_periods():
    df = load_subject("mat")
    tabla = describe_grades(df)
    assert list(tabla.index) == ["G1", "G2", "G3"]
    assert tabla.loc["G3", "media"] == pytest.approx(df["G3"].mean())


def test_compare_subjects_rows_and_counts():
    tabla = compare_subjects(load_all())
    assert list(tabla["asignatura"]) == ["Matemática", "Portugués"]
    assert list(tabla["observaciones"]) == [395, 649]


def test_compare_subjects_excludes_zero_final():
    tabla = compare_subjects(load_all(), exclude_zero=True)
    assert list(tabla["observaciones"]) == [357, 634]


def test_compare_subjects_accepts_another_grade():
    tabla = compare_subjects(load_all(), grade="G1").set_index("asignatura")
    assert tabla.loc["Matemática", "media"] == pytest.approx(load_subject("mat")["G1"].mean())


def test_math_grades_are_more_dispersed_than_portuguese():
    tabla = compare_subjects(load_all()).set_index("asignatura")
    assert tabla.loc["Matemática", "desviación estándar"] > tabla.loc["Portugués", "desviación estándar"]
