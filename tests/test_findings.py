"""Tests de los hallazgos respaldados por evidencia (S7)."""

import pandas as pd
import pytest

from academic_insights.data import load_subject, without_zero_final
from academic_insights.findings import TEXTO_AUSENCIAS, TEXTO_DISPERSION, Finding, findings


def _sintetico(mat_g3, por_g3):
    """Dos `DataFrame` mínimos con las columnas que consumen los hallazgos."""
    mat = pd.DataFrame({
        "G1": [10, 11, 12, 13],
        "G3": mat_g3,
        "absences": [0, 1, 2, 3],
        "studytime": [1, 2, 3, 4],
    })
    por = pd.DataFrame({
        "G1": [10, 11, 12, 13],
        "G3": por_g3,
        "absences": [0, 1, 2, 3],
        "studytime": [1, 2, 3, 4],
    })
    return mat, por


def test_real_data_emits_dispersion_finding_with_exact_sentence_and_evidence():
    lista = findings(load_subject("mat"), load_subject("por"))
    dispersion = [f for f in lista if "Dispersión" in f.titulo]
    assert len(dispersion) == 1
    hallazgo = dispersion[0]
    assert isinstance(hallazgo, Finding)
    assert hallazgo.respaldado is True
    assert hallazgo.texto.startswith(TEXTO_DISPERSION)
    assert hallazgo.evidencia["std_mat"] > hallazgo.evidencia["std_por"]
    assert hallazgo.evidencia["std_mat"] == pytest.approx(4.5814, abs=1e-3)
    assert hallazgo.evidencia["std_por"] == pytest.approx(3.2307, abs=1e-3)


def test_real_data_emits_absences_finding_with_exact_claim_and_non_zero_n():
    lista = findings(load_subject("mat"), load_subject("por"))
    aus_mat = [f for f in lista if "Ausencias" in f.titulo and "Matemática" in f.titulo][0]
    aus_por = [f for f in lista if "Ausencias" in f.titulo and "Portugués" in f.titulo][0]

    assert aus_mat.respaldado is True
    assert aus_por.respaldado is True
    assert TEXTO_AUSENCIAS in aus_mat.texto
    assert TEXTO_AUSENCIAS in aus_por.texto

    n_mat = len(without_zero_final(load_subject("mat")))
    n_por = len(without_zero_final(load_subject("por")))
    assert n_mat == 357
    assert n_por == 634
    assert aus_mat.evidencia["n"] == n_mat
    assert aus_por.evidencia["n"] == n_por


def test_study_time_finding_carries_strength_wording_and_causality_caveat():
    lista = findings(load_subject("mat"), load_subject("por"))
    estudio = [f for f in lista if "Tiempo de estudio" in f.titulo]
    assert len(estudio) == 2
    for hallazgo in estudio:
        assert hallazgo.respaldado is True
        assert "Correlación no significa causalidad." in hallazgo.texto
        assert any(palabra in hallazgo.texto for palabra in ("débil", "moderada", "fuerte"))
        assert hallazgo.evidencia["n"] in (357, 634)


def test_g1_to_g3_finding_is_backed_and_strong_in_both_subjects():
    lista = findings(load_subject("mat"), load_subject("por"))
    relacionados = [f for f in lista if "primer período" in f.titulo]
    assert len(relacionados) == 2
    for hallazgo in relacionados:
        assert hallazgo.respaldado is True
        assert "fuerte" in hallazgo.texto
        assert hallazgo.evidencia["r_pearson"] > 0.5


def test_data_quality_note_counts_zeros_and_says_they_were_excluded():
    lista = findings(load_subject("mat"), load_subject("por"))
    calidad = [f for f in lista if "Calidad" in f.titulo]
    assert len(calidad) == 1
    hallazgo = calidad[0]
    assert hallazgo.respaldado is True
    assert hallazgo.evidencia["ceros_mat"] == 38
    assert hallazgo.evidencia["ceros_por"] == 15
    assert "38" in hallazgo.texto and "15" in hallazgo.texto


def test_dispersion_sentence_is_not_emitted_when_portuguese_is_more_dispersed():
    mat, por = _sintetico([10, 10, 10, 10], [5, 10, 15, 20])
    lista = findings(mat, por)
    assert not any(TEXTO_DISPERSION in f.texto for f in lista)
    dispersion = [f for f in lista if "Dispersión" in f.titulo][0]
    assert dispersion.respaldado is False
    assert dispersion.evidencia["std_mat"] < dispersion.evidencia["std_por"]


def test_absences_claim_is_not_backed_without_a_significant_association():
    # Ausencias monótonas y notas alternadas: sin asociación real.
    mat = pd.DataFrame({
        "G1": [10, 20, 10, 20, 10, 20, 10, 20, 10, 20],
        "G3": [10, 20, 10, 20, 10, 20, 10, 20, 10, 20],
        "absences": [0, 0, 1, 1, 2, 2, 3, 3, 4, 4],
        "studytime": [1, 1, 2, 2, 3, 3, 4, 4, 1, 1],
    })
    lista = findings(mat, mat.copy())
    ausencias = [f for f in lista if "Ausencias" in f.titulo]
    assert ausencias
    for hallazgo in ausencias:
        assert hallazgo.respaldado is False
        assert TEXTO_AUSENCIAS not in hallazgo.texto


def test_every_finding_carries_the_numbers_behind_it():
    for hallazgo in findings(load_subject("mat"), load_subject("por")):
        assert isinstance(hallazgo.evidencia, dict)
        assert hallazgo.evidencia


def test_small_p_values_render_as_an_inequality_and_never_as_zero():
    lista = findings(load_subject("mat"), load_subject("por"))
    assert "p = 0,00" not in " ".join(hallazgo.texto for hallazgo in lista)

    respaldados = [
        hallazgo for hallazgo in lista if hallazgo.evidencia.get("p_spearman", 1.0) < 0.001
    ]
    assert respaldados, "los datos reales deberían producir algún p < 0,001"
    for hallazgo in respaldados:
        assert "p < 0,001" in hallazgo.texto


def test_study_time_wording_lowercases_correlation_after_the_subject():
    lista = findings(load_subject("mat"), load_subject("por"))
    estudio = [hallazgo for hallazgo in lista if "Tiempo de estudio" in hallazgo.titulo]
    assert len(estudio) == 2
    for hallazgo in estudio:
        assert ", Correlación" not in hallazgo.texto
        assert "correlación positiva" in hallazgo.texto or "correlación negativa" in hallazgo.texto
