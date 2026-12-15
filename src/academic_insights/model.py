"""Extensión de aprendizaje automático para la nota final (G3).

Regresión lineal y Random Forest Regressor, evaluados con MAE, MSE y R². El objetivo
es comparar un modelo que usa las notas previas (G1 y G2) con otro que no las usa,
para mostrar cuánto aporta el historial académico. Es un ejercicio descriptivo:
las notas previas son tan predictivas que un R² alto no significa predecir el futuro
de una persona.
"""

from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# Advertencia de la spec S8, textual.
AVISO = "No utilizar las predicciones para clasificar ni tomar decisiones sobre estudiantes reales."

TARGET = "G3"
NOTAS_PREVIAS = ["G1", "G2"]
MODELOS = ("Regresión lineal", "Random Forest")


def features(df: pd.DataFrame, use_previous_grades: bool) -> tuple[pd.DataFrame, pd.Series]:
    """Matriz de variables (X) y objetivo (y = G3).

    Las variables categóricas se codifican con one-hot (`get_dummies`, `drop_first=True`)
    y las numéricas se usan tal cual. G3 se excluye siempre; G1 y G2 solo se incluyen
    cuando `use_previous_grades` es verdadero; `subject` se excluye si está presente.
    """
    excluidas = [TARGET, "subject"]
    if not use_previous_grades:
        excluidas += NOTAS_PREVIAS
    predictoras = df.drop(columns=[c for c in excluidas if c in df.columns])
    X = pd.get_dummies(predictoras, drop_first=True)
    return X, df[TARGET]


def evaluate(
    df: pd.DataFrame,
    use_previous_grades: bool,
    random_state: int = 42,
    test_size: float = 0.2,
) -> pd.DataFrame:
    """MAE, MSE y R² de regresión lineal y Random Forest sobre una partición de prueba.

    La partición se hace con `train_test_split` y `random_state`, de modo que la misma
    semilla produce siempre la misma tabla.
    """
    X, y = features(df, use_previous_grades)
    X_entrenamiento, X_prueba, y_entrenamiento, y_prueba = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    modelos = {
        "Regresión lineal": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=200, random_state=random_state),
    }
    filas = []
    for nombre, modelo in modelos.items():
        modelo.fit(X_entrenamiento, y_entrenamiento)
        prediccion = modelo.predict(X_prueba)
        filas.append({
            "modelo": nombre,
            "MAE": mean_absolute_error(y_prueba, prediccion),
            "MSE": mean_squared_error(y_prueba, prediccion),
            "R²": r2_score(y_prueba, prediccion),
        })
    return pd.DataFrame(filas)


def compare_models(df: pd.DataFrame, random_state: int = 42, test_size: float = 0.2) -> pd.DataFrame:
    """Compara los dos modelos con y sin G1/G2 en una sola tabla.

    La columna «con G1 y G2» (Sí / No) hace explícita la comparación que pide la spec S8:
    un modelo que utiliza las notas previas frente a otro que no las utiliza.
    """
    tablas = []
    for use_previous_grades in (False, True):
        tabla = evaluate(df, use_previous_grades, random_state=random_state, test_size=test_size)
        tabla.insert(0, "con G1 y G2", "Sí" if use_previous_grades else "No")
        tablas.append(tabla)
    return pd.concat(tablas, ignore_index=True)
