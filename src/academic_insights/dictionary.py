"""Diccionario de variables del dataset UCI Student Performance.

Fuente: data/raw/student.txt (documentación oficial). Las descripciones están traducidas.
`kind` indica cómo tratar la variable:
- numérica: cantidad real (edad, ausencias, notas).
- ordinal: categorías con orden, codificadas como números (1 = muy bajo ... 5 = muy alto).
  Para estas conviene Spearman antes que Pearson.
- binaria / nominal: categorías sin orden.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Variable:
    label: str
    kind: str
    description: str
    min: int | None = None
    max: int | None = None
    values: tuple[str, ...] | None = None


def _num(label, description, lo, hi):
    return Variable(label, "numérica", description, lo, hi)


def _ord(label, description, lo, hi):
    return Variable(label, "ordinal", description, lo, hi)


def _bin(label, description, values=("no", "yes")):
    return Variable(label, "binaria", description, values=values)


def _nom(label, description, values):
    return Variable(label, "nominal", description, values=values)


JOBS = ("at_home", "health", "other", "services", "teacher")
EDU = "0 ninguna, 1 primaria, 2 de 5.º a 9.º grado, 3 secundaria, 4 superior"

VARIABLES: dict[str, Variable] = {
    "school": _bin("Escuela", "GP = Gabriel Pereira, MS = Mousinho da Silveira", ("GP", "MS")),
    "sex": _bin("Sexo", "F = femenino, M = masculino", ("F", "M")),
    "age": _num("Edad", "Edad del estudiante en años", 15, 22),
    "address": _bin("Domicilio", "U = urbano, R = rural", ("R", "U")),
    "famsize": _bin("Tamaño de la familia", "LE3 = 3 o menos, GT3 = más de 3", ("GT3", "LE3")),
    "Pstatus": _bin("Convivencia de los padres", "T = juntos, A = separados", ("A", "T")),
    "Medu": _ord("Educación de la madre", EDU, 0, 4),
    "Fedu": _ord("Educación del padre", EDU, 0, 4),
    "Mjob": _nom("Trabajo de la madre", "docente, salud, servicios, en el hogar u otro", JOBS),
    "Fjob": _nom("Trabajo del padre", "docente, salud, servicios, en el hogar u otro", JOBS),
    "reason": _nom("Motivo de elección de la escuela", "cercanía, reputación, plan de estudios u otro",
                   ("course", "home", "other", "reputation")),
    "guardian": _nom("Tutor", "madre, padre u otro", ("father", "mother", "other")),
    "traveltime": _ord("Tiempo de viaje", "1 <15 min, 2 15–30 min, 3 30–60 min, 4 >1 hora", 1, 4),
    "studytime": _ord("Horas de estudio semanales", "1 <2 h, 2 2–5 h, 3 5–10 h, 4 >10 h", 1, 4),
    "failures": _num("Materias desaprobadas antes", "Cantidad de reprobaciones previas (3 = 3 o más)", 0, 3),
    "schoolsup": _bin("Apoyo escolar extra", "Recibe apoyo educativo extra de la escuela"),
    "famsup": _bin("Apoyo familiar", "Recibe apoyo educativo de la familia"),
    "paid": _bin("Clases particulares pagas", "Toma clases pagas de la materia"),
    "activities": _bin("Actividades extracurriculares", "Participa en actividades extracurriculares"),
    "nursery": _bin("Jardín de infantes", "Asistió al jardín de infantes"),
    "higher": _bin("Quiere estudios superiores", "Quiere seguir estudios superiores"),
    "internet": _bin("Internet en casa", "Tiene acceso a internet en su casa"),
    "romantic": _bin("En pareja", "Está en una relación de pareja"),
    "famrel": _ord("Relación familiar", "Calidad de la relación familiar, 1 muy mala a 5 excelente", 1, 5),
    "freetime": _ord("Tiempo libre", "Tiempo libre después de clases, 1 muy poco a 5 mucho", 1, 5),
    "goout": _ord("Salidas con amigos", "Frecuencia de salidas, 1 muy baja a 5 muy alta", 1, 5),
    "Dalc": _ord("Alcohol en días hábiles", "Consumo, 1 muy bajo a 5 muy alto", 1, 5),
    "Walc": _ord("Alcohol en fin de semana", "Consumo, 1 muy bajo a 5 muy alto", 1, 5),
    "health": _ord("Salud", "Estado de salud actual, 1 muy malo a 5 muy bueno", 1, 5),
    "absences": _num("Ausencias", "Cantidad de ausencias escolares", 0, 93),
    "G1": _num("Nota del 1.er período", "Calificación de 0 a 20", 0, 20),
    "G2": _num("Nota del 2.º período", "Calificación de 0 a 20", 0, 20),
    "G3": _num("Nota final", "Calificación final de 0 a 20 (variable objetivo)", 0, 20),
}


def label(column: str) -> str:
    """Nombre en español de una columna (o la columna misma si no está en el diccionario)."""
    return VARIABLES[column].label if column in VARIABLES else column
