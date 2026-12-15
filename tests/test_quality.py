import pandas as pd

from academic_insights.data import load_subject
from academic_insights.quality import column_report, dataset_summary, out_of_range, students_in_both


def test_summary_of_math_dataset():
    summary = dataset_summary(load_subject("mat"))
    assert summary["observaciones"] == 395
    assert summary["variables"] == 33
    assert summary["valores faltantes"] == 0
    assert summary["filas duplicadas"] == 0
    assert summary["nota final 0"] == 38


def test_column_report_classifies_numeric_and_categorical():
    report = column_report(load_subject("mat")).set_index("columna")
    assert report.loc["age", "tipo en el archivo"] == "numérica"
    assert report.loc["Mjob", "tipo en el archivo"] == "categórica"
    assert report.loc["studytime", "tipo según diccionario"] == "ordinal"
    assert report["fuera de rango"].sum() == 0


def test_out_of_range_values_are_detected():
    df = load_subject("mat").head(3).copy()
    df.loc[0, "age"] = 30
    df.loc[1, "sex"] = "X"
    df.loc[2, "G3"] = -1
    counts = out_of_range(df)
    assert counts["age"] == 1
    assert counts["sex"] == 1
    assert counts["G3"] == 1
    assert counts["school"] == 0


def test_missing_values_are_counted():
    df = load_subject("por").head(5).copy()
    df.loc[0, "absences"] = None
    report = column_report(df).set_index("columna")
    assert report.loc["absences", "faltantes"] == 1


def test_students_present_in_both_subjects_match_uci_note():
    assert students_in_both(load_subject("mat"), load_subject("por")) == 382
