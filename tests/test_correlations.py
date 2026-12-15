import numpy as np
import pandas as pd
import pytest

from academic_insights.correlations import (
    DEFAULT_COLUMNS,
    PAIRS,
    correlate,
    correlation_matrix,
    pair_table,
)
from academic_insights.data import load_subject


def test_perfect_linear_relationship_gives_r_one():
    df = pd.DataFrame({"x": [1, 2, 3, 4, 5], "y": [2, 4, 6, 8, 10]})
    resultado = correlate(df, "x", "y")
    assert resultado["r_pearson"] == pytest.approx(1.0)
    assert resultado["rho_spearman"] == pytest.approx(1.0)
    assert resultado["p_pearson"] == pytest.approx(0.0)
    assert resultado["n"] == 5


def test_monotonic_non_linear_spearman_is_one_and_beats_pearson():
    df = pd.DataFrame({"x": [1, 2, 3, 4, 5, 6], "y": [1, 4, 9, 16, 25, 36]})
    resultado = correlate(df, "x", "y")
    assert resultado["rho_spearman"] == pytest.approx(1.0)
    assert resultado["r_pearson"] < 1.0
    assert resultado["r_pearson"] < resultado["rho_spearman"]


def test_interpretation_reports_strength_direction_and_caution():
    fuerte = correlate(pd.DataFrame({"x": [1, 2, 3, 4, 5], "y": [2, 4, 6, 8, 10]}), "x", "y")
    texto = fuerte["interpretación"]
    assert "positiva" in texto
    assert "fuerte" in texto
    assert "Correlación no significa causalidad." in texto

    negativa = correlate(
        pd.DataFrame({"x": list(range(1, 11)), "y": [9, 1, 8, 2, 10, 3, 7, 4, 6, 5]}), "x", "y"
    )
    assert "negativa" in negativa["interpretación"]
    assert "débil" in negativa["interpretación"]

    moderada = correlate(
        pd.DataFrame({"x": list(range(1, 11)), "y": [5, 4, 6, 3, 7, 5, 8, 4, 9, 6]}), "x", "y"
    )
    assert "moderada" in moderada["interpretación"]


def test_pairs_cover_the_four_s5_relationships_with_spanish_labels():
    pares = {(par["x"], par["y"]) for par in PAIRS}
    assert pares == {
        ("studytime", "G3"),
        ("absences", "G3"),
        ("G1", "G3"),
        ("studytime", "absences"),
    }
    assert all(par["etiqueta"] for par in PAIRS)


def test_pair_table_has_one_row_per_s5_pair():
    tabla = pair_table(load_subject("mat"))
    assert len(tabla) == len(PAIRS) == 4
    assert list(tabla["x"]) == ["studytime", "absences", "G1", "studytime"]
    assert list(tabla["y"]) == ["G3", "G3", "G3", "absences"]


def test_correlation_matrix_is_square_symmetric_with_unit_diagonal():
    for method in ("pearson", "spearman"):
        matriz = correlation_matrix(load_subject("mat"), method=method)
        assert matriz.shape == (len(DEFAULT_COLUMNS), len(DEFAULT_COLUMNS))
        assert list(matriz.columns) == list(DEFAULT_COLUMNS)
        assert list(matriz.index) == list(DEFAULT_COLUMNS)
        assert np.allclose(matriz.values, matriz.values.T, equal_nan=True)
        assert np.allclose(np.diag(matriz.values), 1.0)


def test_correlation_matrix_accepts_a_column_subset():
    matriz = correlation_matrix(load_subject("por"), method="spearman", columns=["G1", "G3"])
    assert list(matriz.columns) == ["G1", "G3"]
    assert matriz.loc["G1", "G3"] > 0.8


def test_correlation_matrix_rejects_unknown_method_with_spanish_message():
    with pytest.raises(ValueError, match="Método desconocido: 'kendall'. Opciones: pearson, spearman."):
        correlation_matrix(load_subject("mat"), method="kendall")


def test_g1_and_g3_are_strongly_correlated_in_both_subjects():
    for subject in ("mat", "por"):
        resultado = correlate(load_subject(subject), "G1", "G3")
        assert resultado["r_pearson"] > 0.8
