"""Hallazgos respaldados por evidencia (S7).

Regla central de S7: «No generar conclusiones automáticas sin evidencia.» Cada
`Finding` reúne un título, una conclusión en español, el diccionario `evidencia`
con los números que la respaldan y `respaldado`. Cuando la condición estadística
se cumple, el texto afirma el hallazgo e incluye sus números; cuando no, se emite
con texto neutro y `respaldado=False`, nunca como una afirmación sin evidencia.

Reutiliza `stats.descriptive`, `correlations.correlate` y `data.without_zero_final`
para no duplicar cálculos. Los análisis de ausencias y tiempo de estudio excluyen
las notas finales 0 (ver `data.without_zero_final` y el log L7): un 0 en la escala
0–20 casi siempre significa que el estudiante no rindió el examen final, y
mezclarlo distorsiona las correlaciones.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import pandas as pd

from academic_insights import stats
from academic_insights.correlations import CAUTION, correlate
from academic_insights.data import SUBJECTS, without_zero_final

# Frases exactas de S7.
TEXTO_DISPERSION = (
    "En el conjunto analizado, las calificaciones de Matemática presentan "
    "una mayor dispersión que las de Portugués."
)
TEXTO_AUSENCIAS = (
    "Se observa una asociación entre la cantidad de ausencias y los resultados "
    "académicos, aunque este análisis no permite establecer una relación causal."
)

# Umbral de correlación fuerte (|r| >= 0,5) y nivel de significación, alineados
# con `correlations._fortaleza`.
UMBRAL_FUERTE = 0.5
ALFA = 0.05


@dataclass(frozen=True)
class Finding:
    """Un hallazgo con su conclusión, la evidencia numérica y si está respaldado."""

    titulo: str
    texto: str
    evidencia: dict[str, float | int]
    respaldado: bool


def _num(valor: float) -> str:
    """Número con dos decimales y coma decimal, al estilo español."""
    if valor != valor:  # NaN
        return "no definida"
    return f"{valor:.2f}".replace(".", ",")


def _p_valor(p: float) -> str:
    """Formatea un p-valor: «p < 0,001» si es muy chico, «p = 0,04» si no.

    Un p redondeado a dos decimales daría «p = 0,00», que se lee como cero exacto;
    para los valores por debajo de 0,001 se informa la cota «p < 0,001».
    """
    if p != p:  # NaN
        return "p no definida"
    if p < 0.001:
        return "p < 0,001"
    texto = _num(p)
    if texto == "0,00":
        texto = f"{p:.3f}".replace(".", ",")
    return f"p = {texto}"


def _minuscula_inicial(texto: str) -> str:
    """Pasa a minúscula la primera letra, para encadenar el texto tras una coma."""
    return texto[:1].lower() + texto[1:]


def _desviacion(df: pd.DataFrame, grade: str = "G3") -> float:
    """Desviación estándar muestral de una nota, reutilizando `stats.descriptive`."""
    return float(stats.descriptive(df[grade])["desviación estándar"])


def _hay_asociacion(corr: dict[str, float | int | str]) -> bool:
    """Asociación Spearman significativa (p < 0,05) y distinta de cero."""
    p = float(corr["p_spearman"])
    rho = float(corr["rho_spearman"])
    return not math.isnan(p) and not math.isnan(rho) and p < ALFA and rho != 0


def _dispersion(mat: pd.DataFrame, por: pd.DataFrame) -> Finding:
    """Compara la dispersión de G3 entre asignaturas."""
    std_mat = _desviacion(mat)
    std_por = _desviacion(por)
    respaldado = std_mat > std_por
    if respaldado:
        texto = (
            f"{TEXTO_DISPERSION} Desviación estándar de Matemática: {_num(std_mat)}; "
            f"de Portugués: {_num(std_por)}."
        )
    else:
        texto = (
            "En el conjunto analizado, no se observa una mayor dispersión de Matemática "
            f"que de Portugués (desviación estándar de Matemática: {_num(std_mat)}; "
            f"de Portugués: {_num(std_por)})."
        )
    return Finding(
        titulo="Dispersión de las calificaciones finales",
        texto=texto,
        evidencia={"std_mat": std_mat, "std_por": std_por},
        respaldado=respaldado,
    )


def _ausencias(df: pd.DataFrame, nombre: str) -> Finding:
    """Asociación Spearman entre ausencias y G3, excluyendo las notas finales 0."""
    corr = correlate(without_zero_final(df), "absences", "G3")
    respaldado = _hay_asociacion(corr)
    evidencia: dict[str, float | int] = {
        "rho_spearman": float(corr["rho_spearman"]),
        "p_spearman": float(corr["p_spearman"]),
        "r_pearson": float(corr["r_pearson"]),
        "p_pearson": float(corr["p_pearson"]),
        "n": int(corr["n"]),
        "ceros_excluidos": int((df["G3"] == 0).sum()),
    }
    if respaldado:
        texto = (
            f"{TEXTO_AUSENCIAS} En {nombre}, Spearman rho = "
            f"{_num(evidencia['rho_spearman'])} ({_p_valor(evidencia['p_spearman'])}), "
            f"n = {evidencia['n']}."
        )
    else:
        texto = (
            f"En {nombre}, no se encontró una asociación estadísticamente significativa "
            "entre la cantidad de ausencias y los resultados "
            f"(Spearman rho = {_num(evidencia['rho_spearman'])}, "
            f"{_p_valor(evidencia['p_spearman'])}, n = {evidencia['n']})."
        )
    return Finding(
        titulo=f"Ausencias y rendimiento ({nombre})",
        texto=texto,
        evidencia=evidencia,
        respaldado=respaldado,
    )


def _tiempo_estudio(df: pd.DataFrame, nombre: str) -> Finding:
    """Asociación Spearman entre tiempo de estudio y G3, excluyendo las notas finales 0."""
    corr = correlate(without_zero_final(df), "studytime", "G3")
    respaldado = _hay_asociacion(corr)
    evidencia: dict[str, float | int] = {
        "rho_spearman": float(corr["rho_spearman"]),
        "p_spearman": float(corr["p_spearman"]),
        "r_pearson": float(corr["r_pearson"]),
        "p_pearson": float(corr["p_pearson"]),
        "n": int(corr["n"]),
        "ceros_excluidos": int((df["G3"] == 0).sum()),
    }
    if respaldado:
        # `interpretación` aporta la fuerza y la advertencia de causalidad.
        texto = (
            f"En {nombre}, {_minuscula_inicial(corr['interpretación'])} "
            f"Tiempo de estudio y calificaciones: Spearman rho = "
            f"{_num(evidencia['rho_spearman'])}, {_p_valor(evidencia['p_spearman'])}, "
            f"n = {evidencia['n']}."
        )
    else:
        texto = (
            f"En {nombre}, no se encontró una asociación estadísticamente significativa "
            "entre el tiempo de estudio y los resultados "
            f"(Spearman rho = {_num(evidencia['rho_spearman'])}, "
            f"{_p_valor(evidencia['p_spearman'])}, n = {evidencia['n']}). {CAUTION}"
        )
    return Finding(
        titulo=f"Tiempo de estudio y rendimiento ({nombre})",
        texto=texto,
        evidencia=evidencia,
        respaldado=respaldado,
    )


def _g1_g3(df: pd.DataFrame, nombre: str) -> Finding:
    """Relación de Pearson entre la nota del primer período (G1) y la final (G3)."""
    corr = correlate(df, "G1", "G3")
    r = float(corr["r_pearson"])
    respaldado = not math.isnan(r) and abs(r) >= UMBRAL_FUERTE
    evidencia: dict[str, float | int] = {
        "r_pearson": r,
        "p_pearson": float(corr["p_pearson"]),
        "n": int(corr["n"]),
    }
    if respaldado:
        texto = (
            f"Resultados del primer período y resultado final en {nombre}: "
            f"{corr['interpretación']}"
        )
    else:
        texto = (
            f"En {nombre}, la nota del primer período y la nota final no muestran una "
            f"relación fuerte (Pearson r = {_num(r)}, "
            f"{_p_valor(evidencia['p_pearson'])}, n = {evidencia['n']})."
        )
    return Finding(
        titulo=f"Nota del primer período y nota final ({nombre})",
        texto=texto,
        evidencia=evidencia,
        respaldado=respaldado,
    )


def _calidad(mat: pd.DataFrame, por: pd.DataFrame) -> Finding:
    """Nota de calidad: cuántas notas finales 0 hay y que se excluyeron de los hallazgos."""
    ceros_mat = int((mat["G3"] == 0).sum())
    ceros_por = int((por["G3"] == 0).sum())
    texto = (
        f"Calidad de los datos: {ceros_mat} estudiantes de Matemática y {ceros_por} de "
        "Portugués tienen nota final 0, lo que en la escala 0–20 probablemente indica "
        "que no rindieron el examen final. Esos registros se excluyeron de los hallazgos "
        "sobre ausencias y tiempo de estudio."
    )
    return Finding(
        titulo="Calidad de los datos",
        texto=texto,
        evidencia={"ceros_mat": ceros_mat, "ceros_por": ceros_por},
        respaldado=True,
    )


def findings(mat: pd.DataFrame, por: pd.DataFrame) -> list[Finding]:
    """Genera los hallazgos de S7 a partir de los datos de Matemática y Portugués.

    `mat` y `por` son los `DataFrame` de `data.load_subject`. Devuelve una lista de
    `Finding`; cada uno se marca `respaldado=True` solo si su condición estadística
    se cumple, y en caso contrario lleva texto neutro y `respaldado=False` con la
    evidencia igualmente incluida.
    """
    return [
        _dispersion(mat, por),
        _ausencias(mat, SUBJECTS["mat"]),
        _ausencias(por, SUBJECTS["por"]),
        _tiempo_estudio(mat, SUBJECTS["mat"]),
        _tiempo_estudio(por, SUBJECTS["por"]),
        _g1_g3(mat, SUBJECTS["mat"]),
        _g1_g3(por, SUBJECTS["por"]),
        _calidad(mat, por),
    ]
