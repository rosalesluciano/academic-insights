"""Tests del dashboard Streamlit (T8, S10).

Se usa `streamlit.testing.v1.AppTest` para ejecutar la app real una vez con los
filtros por defecto (debe correr sin excepciones) y otra vez con un filtro que no
deja ningún estudiante (debe mostrar un aviso, no una excepción).
"""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "dashboard.py"

# Tiempo generoso: la app carga los CSV, scipy, plotly y scikit-learn.
TIMEOUT = 120


def test_dashboard_runs_with_default_filters_without_exceptions():
    app = AppTest.from_file(APP, default_timeout=TIMEOUT)
    app.run()

    assert not app.exception
    # La app debe haber renderizado las métricas y las pestañas esperadas.
    etiquetas = {metrica.label for metrica in app.metric}
    assert "Estudiantes que cumplen los filtros" in etiquetas
    assert app.metric[0].value != "0"


def test_dashboard_warns_instead_of_crashing_when_filters_yield_no_rows():
    app = AppTest.from_file(APP, default_timeout=TIMEOUT)
    app.run()
    assert not app.exception

    # Ninguna escuela seleccionada → ningún estudiante cumple los filtros.
    app.get_by_key("escuela").set_value([]).run()

    assert not app.exception
    assert app.warning, "se esperaba un st.warning con el resultado vacío"
    assert any("No hay estudiantes" in aviso.value for aviso in app.warning)
