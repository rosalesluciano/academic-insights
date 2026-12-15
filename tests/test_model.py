import numpy as np
import pandas as pd

from academic_insights.data import load_all, load_subject
from academic_insights.model import AVISO, compare_models, evaluate, features

MODELOS = ["Regresión lineal", "Random Forest"]


def test_features_exclude_previous_grades_when_false():
    df = load_subject("por")
    X, y = features(df, use_previous_grades=False)
    assert "G1" not in X.columns
    assert "G2" not in X.columns
    assert "G3" not in X.columns
    assert y.equals(df["G3"])


def test_features_include_previous_grades_when_true():
    df = load_subject("por")
    X, _ = features(df, use_previous_grades=True)
    assert "G1" in X.columns
    assert "G2" in X.columns
    assert "G3" not in X.columns


def test_features_never_include_g3_or_subject():
    df = load_all()
    for use_previous_grades in (False, True):
        X, _ = features(df, use_previous_grades=use_previous_grades)
        assert "G3" not in X.columns
        assert "subject" not in X.columns


def test_features_one_hot_encode_categoricals_dropping_the_first():
    X, _ = features(load_subject("por"), use_previous_grades=False)
    assert "sex" not in X.columns
    assert "sex_M" in X.columns
    assert "sex_F" not in X.columns
    assert pd.api.types.is_numeric_dtype(X["age"])


def test_evaluate_returns_both_models_with_finite_metrics():
    result = evaluate(load_subject("por"), use_previous_grades=True)
    assert list(result["modelo"]) == MODELOS
    assert set(result.columns) == {"modelo", "MAE", "MSE", "R²"}
    assert np.isfinite(result[["MAE", "MSE", "R²"]].to_numpy()).all()


def test_compare_models_labels_both_variants():
    tabla = compare_models(load_subject("por"))
    assert "con G1 y G2" in tabla.columns
    assert len(tabla) == len(MODELOS) * 2
    assert set(tabla["con G1 y G2"]) == {"Sí", "No"}


def test_previous_grades_improve_r2_for_both_models():
    tabla = compare_models(load_subject("por")).set_index(["modelo", "con G1 y G2"])
    for modelo in MODELOS:
        assert tabla.loc[(modelo, "Sí"), "R²"] > tabla.loc[(modelo, "No"), "R²"]


def test_evaluate_is_deterministic_for_the_same_random_state():
    df = load_subject("por")
    primera = evaluate(df, use_previous_grades=True, random_state=7)
    segunda = evaluate(df, use_previous_grades=True, random_state=7)
    pd.testing.assert_frame_equal(primera, segunda)


def test_aviso_is_the_exact_s8_warning():
    assert AVISO == (
        "No utilizar las predicciones para clasificar ni tomar decisiones sobre estudiantes reales."
    )
