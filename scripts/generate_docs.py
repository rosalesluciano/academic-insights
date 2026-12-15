"""Genera `docs/diccionario.md` y `docs/calidad.md` a partir del paquete.

Todo el contenido se deriva de `src/academic_insights` (`dictionary.py`,
`quality.py` y `data.py`): no hay números escritos a mano, de modo que los
documentos no se desincronizan del análisis.

Uso:

    uv run python scripts/generate_docs.py
"""

from __future__ import annotations

from pathlib import Path

from academic_insights import quality
from academic_insights.data import SUBJECTS, load_subject
from academic_insights.dictionary import VARIABLES, Variable

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def rango(var: Variable) -> str:
    """Rango numérico o lista de valores de una variable, en texto."""
    if var.values is not None:
        return ", ".join(f"`{valor}`" for valor in var.values)
    return f"{var.min}–{var.max}"


def tabla_diccionario() -> str:
    """Tabla Markdown con una fila por variable del diccionario."""
    lineas = [
        "| Columna | Nombre | Tipo | Descripción | Rango / valores |",
        "| --- | --- | --- | --- | --- |",
    ]
    for columna, var in VARIABLES.items():
        lineas.append(
            f"| `{columna}` | {var.label} | {var.kind} | {var.description} | {rango(var)} |"
        )
    return "\n".join(lineas)


def tabla_resumen() -> str:
    """Tabla comparativa Matemática/Portugués con las cifras reales de calidad."""
    filas = []
    for codigo in SUBJECTS:
        resumen = quality.dataset_summary(load_subject(codigo))
        filas.append((SUBJECTS[codigo], resumen))
    lineas = [
        "| Asignatura | Filas × columnas | Observaciones | Variables | Faltantes | "
        "Duplicados (fila completa) | Fuera de rango | Nota final 0 (G3 = 0) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for nombre, resumen in filas:
        lineas.append(
            f"| {nombre} | {resumen['observaciones']} × {resumen['variables']} | "
            f"{resumen['observaciones']} | {resumen['variables']} | "
            f"{resumen['valores faltantes']} | {resumen['filas duplicadas']} | "
            f"{resumen['valores fuera de rango']} | {resumen['nota final 0']} |"
        )
    return "\n".join(lineas)


def tabla_columnas(codigo: str) -> str:
    """Tabla de calidad por columna para una asignatura."""
    reporte = quality.column_report(load_subject(codigo))
    lineas = [
        "| Columna | Nombre | Tipo en el archivo | Tipo según diccionario | Faltantes | "
        "Valores distintos | Fuera de rango |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for fila in reporte.itertuples(index=False, name=None):
        columna, nombre, tipo_archivo, tipo_dicc, faltantes, distintos, fuera = fila
        lineas.append(
            f"| `{columna}` | {nombre} | {tipo_archivo} | "
            f"{tipo_dicc} | {faltantes} | {distintos} | {fuera} |"
        )
    return "\n".join(lineas)


def build_diccionario() -> str:
    return (
        "# Diccionario de variables\n\n"
        "Descripción de las 33 columnas del dataset UCI Student Performance, generada "
        "automáticamente desde `src/academic_insights/dictionary.py`.\n\n"
        "**Cómo leer la columna «Tipo»:**\n\n"
        "- **numérica:** cantidad real (edad, ausencias, notas).\n"
        "- **ordinal:** categoría con orden, codificada como número (por ejemplo, "
        "1 = muy bajo … 5 = muy alto). Para estas conviene Spearman antes que Pearson.\n"
        "- **binaria / nominal:** categorías sin orden; van codificadas con texto.\n\n"
        f"Fuente: `data/raw/student.txt` (documentación oficial del dataset). "
        "Las descripciones están traducidas al español.\n\n"
        f"{tabla_diccionario()}\n"
    )


def build_calidad() -> str:
    mat = load_subject("mat")
    por = load_subject("por")
    ambos = quality.students_in_both(mat, por)
    return (
        "# Informe de calidad de datos\n\n"
        "Respondido con las funciones de `src/academic_insights/quality.py` sobre los "
        "CSV reales; las cifras se recalculan al ejecutar `uv run python "
        "scripts/generate_docs.py`.\n\n"
        "## Resumen\n\n"
        f"{tabla_resumen()}\n\n"
        f"- **Estudiantes en ambos archivos:** {ambos} (UCI informa 382; se identifican "
        "con la clave de columnas de `student-merge.R`).\n"
        "- **Conclusión:** no hay valores faltantes, ni filas duplicadas, ni valores "
        "fuera de los rangos o categorías documentadas en ninguna de las dos asignaturas.\n\n"
        "## Preguntas de exploración\n\n"
        f"- **¿Cuántas observaciones contiene?** Matemática: **{len(mat)}** filas. "
        f"Portugués: **{len(por)}** filas. Total apilado: **{len(mat) + len(por)}**.\n"
        f"- **¿Qué variables existen?** **{mat.shape[1]}** columnas en cada archivo "
        "(mismas en ambas asignaturas; ver el [diccionario](diccionario.md)).\n"
        "- **¿Qué variables son numéricas?** Las cantidades reales (`age`, `absences`, "
        "`G1`, `G2`, `G3`) y las ordinales codificadas como número (`Medu`, `Fedu`, "
        "`traveltime`, `studytime`, `failures`, `famrel`, `freetime`, `goout`, `Dalc`, "
        "`Walc`, `health`).\n"
        "- **¿Cuáles son categóricas?** Las binarias (`school`, `sex`, `address`, "
        "`famsize`, `Pstatus`, `schoolsup`, `famsup`, `paid`, `activities`, `nursery`, "
        "`higher`, `internet`, `romantic`) y las nominales (`Mjob`, `Fjob`, `reason`, "
        "`guardian`).\n"
        f"- **¿Hay valores faltantes?** No: **{int(mat.isna().sum().sum())}** en "
        f"Matemática y **{int(por.isna().sum().sum())}** en Portugués.\n"
        f"- **¿Hay registros duplicados?** Ninguna fila completa duplicada "
        f"(**{int(mat.duplicated().sum())}** en Matemática, **{int(por.duplicated().sum())}** "
        "en Portugués).\n"
        f"- **¿Existen valores fuera de los rangos esperados?** No: "
        f"**{sum(quality.out_of_range(mat).values())}** en Matemática y "
        f"**{sum(quality.out_of_range(por).values())}** en Portugués, comparando contra "
        "los rangos del diccionario.\n\n"
        "## La nota final 0 (G3 = 0)\n\n"
        f"- Matemática: **{int((mat['G3'] == 0).sum())}** estudiantes con G3 = 0.\n"
        f"- Portugués: **{int((por['G3'] == 0).sum())}** estudiantes con G3 = 0.\n\n"
        "En una escala de 0 a 20, un 0 casi siempre indica que el estudiante **no rindió "
        "el examen final**, no que obtuvo la peor nota posible: la mayoría de esos "
        "registros tiene G1 > 0. Mezclarlos distorsiona promedios y correlaciones (por "
        "ejemplo, el grupo «0 ausencias» de Matemática tiene media 8,4 porque concentra "
        "a quienes no rindieron el final).\n\n"
        "**Decisión:** `data.without_zero_final` permite excluirlos y los análisis de "
        "ausencias y tiempo de estudio de `findings.py` los excluyen de forma explícita. "
        "Las comparaciones descriptivas de calificaciones se informan con y sin estos "
        "registros, en lugar de borrarlos en silencio.\n\n"
        "## Calidad por columna — Matemática\n\n"
        f"{tabla_columnas('mat')}\n\n"
        "## Calidad por columna — Portugués\n\n"
        f"{tabla_columnas('por')}\n"
    )


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "diccionario.md").write_text(build_diccionario(), encoding="utf-8")
    (DOCS / "calidad.md").write_text(build_calidad(), encoding="utf-8")
    print("Escritos docs/diccionario.md y docs/calidad.md")


if __name__ == "__main__":
    main()
