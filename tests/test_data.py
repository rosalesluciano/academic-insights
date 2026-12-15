import pandas as pd
import pytest

from academic_insights.data import SUBJECTS, load_all, load_subject, without_zero_final
from academic_insights.dictionary import VARIABLES


def test_math_and_portuguese_have_the_documented_size():
    assert load_subject("mat").shape == (395, 33)
    assert load_subject("por").shape == (649, 33)


def test_grades_are_numeric_even_if_quoted_in_the_csv():
    df = load_subject("mat")
    for grade in ("G1", "G2", "G3"):
        assert pd.api.types.is_numeric_dtype(df[grade])


def test_unknown_subject_is_rejected_with_a_clear_message():
    with pytest.raises(ValueError, match="Asignatura desconocida: 'bio'. Opciones: mat, por."):
        load_subject("bio")


def test_load_all_stacks_both_subjects_with_a_label():
    df = load_all()
    assert len(df) == 395 + 649
    assert df["subject"].value_counts().to_dict() == {SUBJECTS["por"]: 649, SUBJECTS["mat"]: 395}


def test_without_zero_final_drops_only_g3_zero():
    df = load_subject("mat")
    kept = without_zero_final(df)
    assert (kept["G3"] > 0).all()
    assert len(kept) == len(df) - int((df["G3"] == 0).sum())


def test_dictionary_describes_every_column():
    df = load_subject("mat")
    assert set(VARIABLES) == set(df.columns)
    for name, var in VARIABLES.items():
        assert var.label and var.description, name
        assert var.kind in {"numérica", "ordinal", "binaria", "nominal"}, name


def test_dictionary_ranges_match_the_uci_documentation():
    assert (VARIABLES["age"].min, VARIABLES["age"].max) == (15, 22)
    assert (VARIABLES["studytime"].min, VARIABLES["studytime"].max) == (1, 4)
    assert (VARIABLES["G3"].min, VARIABLES["G3"].max) == (0, 20)
    assert VARIABLES["sex"].values == ("F", "M")
