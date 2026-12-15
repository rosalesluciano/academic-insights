# Informe de calidad de datos

Respondido con las funciones de `src/academic_insights/quality.py` sobre los CSV reales; las cifras se recalculan al ejecutar `uv run python scripts/generate_docs.py`.

## Resumen

| Asignatura | Filas × columnas | Observaciones | Variables | Faltantes | Duplicados (fila completa) | Fuera de rango | Nota final 0 (G3 = 0) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Matemática | 395 × 33 | 395 | 33 | 0 | 0 | 0 | 38 |
| Portugués | 649 × 33 | 649 | 33 | 0 | 0 | 0 | 15 |

- **Estudiantes en ambos archivos:** 382 (UCI informa 382; se identifican con la clave de columnas de `student-merge.R`).
- **Conclusión:** no hay valores faltantes, ni filas duplicadas, ni valores fuera de los rangos o categorías documentadas en ninguna de las dos asignaturas.

## Preguntas de exploración

- **¿Cuántas observaciones contiene?** Matemática: **395** filas. Portugués: **649** filas. Total apilado: **1044**.
- **¿Qué variables existen?** **33** columnas en cada archivo (mismas en ambas asignaturas; ver el [diccionario](diccionario.md)).
- **¿Qué variables son numéricas?** Las cantidades reales (`age`, `absences`, `G1`, `G2`, `G3`) y las ordinales codificadas como número (`Medu`, `Fedu`, `traveltime`, `studytime`, `failures`, `famrel`, `freetime`, `goout`, `Dalc`, `Walc`, `health`).
- **¿Cuáles son categóricas?** Las binarias (`school`, `sex`, `address`, `famsize`, `Pstatus`, `schoolsup`, `famsup`, `paid`, `activities`, `nursery`, `higher`, `internet`, `romantic`) y las nominales (`Mjob`, `Fjob`, `reason`, `guardian`).
- **¿Hay valores faltantes?** No: **0** en Matemática y **0** en Portugués.
- **¿Hay registros duplicados?** Ninguna fila completa duplicada (**0** en Matemática, **0** en Portugués).
- **¿Existen valores fuera de los rangos esperados?** No: **0** en Matemática y **0** en Portugués, comparando contra los rangos del diccionario.

## La nota final 0 (G3 = 0)

- Matemática: **38** estudiantes con G3 = 0.
- Portugués: **15** estudiantes con G3 = 0.

En una escala de 0 a 20, un 0 casi siempre indica que el estudiante **no rindió el examen final**, no que obtuvo la peor nota posible: la mayoría de esos registros tiene G1 > 0. Mezclarlos distorsiona promedios y correlaciones (por ejemplo, el grupo «0 ausencias» de Matemática tiene media 8,4 porque concentra a quienes no rindieron el final).

**Decisión:** `data.without_zero_final` permite excluirlos y los análisis de ausencias y tiempo de estudio de `findings.py` los excluyen de forma explícita. Las comparaciones descriptivas de calificaciones se informan con y sin estos registros, en lugar de borrarlos en silencio.

## Calidad por columna — Matemática

| Columna | Nombre | Tipo en el archivo | Tipo según diccionario | Faltantes | Valores distintos | Fuera de rango |
| --- | --- | --- | --- | --- | --- | --- |
| `school` | Escuela | categórica | binaria | 0 | 2 | 0 |
| `sex` | Sexo | categórica | binaria | 0 | 2 | 0 |
| `age` | Edad | numérica | numérica | 0 | 8 | 0 |
| `address` | Domicilio | categórica | binaria | 0 | 2 | 0 |
| `famsize` | Tamaño de la familia | categórica | binaria | 0 | 2 | 0 |
| `Pstatus` | Convivencia de los padres | categórica | binaria | 0 | 2 | 0 |
| `Medu` | Educación de la madre | numérica | ordinal | 0 | 5 | 0 |
| `Fedu` | Educación del padre | numérica | ordinal | 0 | 5 | 0 |
| `Mjob` | Trabajo de la madre | categórica | nominal | 0 | 5 | 0 |
| `Fjob` | Trabajo del padre | categórica | nominal | 0 | 5 | 0 |
| `reason` | Motivo de elección de la escuela | categórica | nominal | 0 | 4 | 0 |
| `guardian` | Tutor | categórica | nominal | 0 | 3 | 0 |
| `traveltime` | Tiempo de viaje | numérica | ordinal | 0 | 4 | 0 |
| `studytime` | Horas de estudio semanales | numérica | ordinal | 0 | 4 | 0 |
| `failures` | Materias desaprobadas antes | numérica | numérica | 0 | 4 | 0 |
| `schoolsup` | Apoyo escolar extra | categórica | binaria | 0 | 2 | 0 |
| `famsup` | Apoyo familiar | categórica | binaria | 0 | 2 | 0 |
| `paid` | Clases particulares pagas | categórica | binaria | 0 | 2 | 0 |
| `activities` | Actividades extracurriculares | categórica | binaria | 0 | 2 | 0 |
| `nursery` | Jardín de infantes | categórica | binaria | 0 | 2 | 0 |
| `higher` | Quiere estudios superiores | categórica | binaria | 0 | 2 | 0 |
| `internet` | Internet en casa | categórica | binaria | 0 | 2 | 0 |
| `romantic` | En pareja | categórica | binaria | 0 | 2 | 0 |
| `famrel` | Relación familiar | numérica | ordinal | 0 | 5 | 0 |
| `freetime` | Tiempo libre | numérica | ordinal | 0 | 5 | 0 |
| `goout` | Salidas con amigos | numérica | ordinal | 0 | 5 | 0 |
| `Dalc` | Alcohol en días hábiles | numérica | ordinal | 0 | 5 | 0 |
| `Walc` | Alcohol en fin de semana | numérica | ordinal | 0 | 5 | 0 |
| `health` | Salud | numérica | ordinal | 0 | 5 | 0 |
| `absences` | Ausencias | numérica | numérica | 0 | 34 | 0 |
| `G1` | Nota del 1.er período | numérica | numérica | 0 | 17 | 0 |
| `G2` | Nota del 2.º período | numérica | numérica | 0 | 17 | 0 |
| `G3` | Nota final | numérica | numérica | 0 | 18 | 0 |

## Calidad por columna — Portugués

| Columna | Nombre | Tipo en el archivo | Tipo según diccionario | Faltantes | Valores distintos | Fuera de rango |
| --- | --- | --- | --- | --- | --- | --- |
| `school` | Escuela | categórica | binaria | 0 | 2 | 0 |
| `sex` | Sexo | categórica | binaria | 0 | 2 | 0 |
| `age` | Edad | numérica | numérica | 0 | 8 | 0 |
| `address` | Domicilio | categórica | binaria | 0 | 2 | 0 |
| `famsize` | Tamaño de la familia | categórica | binaria | 0 | 2 | 0 |
| `Pstatus` | Convivencia de los padres | categórica | binaria | 0 | 2 | 0 |
| `Medu` | Educación de la madre | numérica | ordinal | 0 | 5 | 0 |
| `Fedu` | Educación del padre | numérica | ordinal | 0 | 5 | 0 |
| `Mjob` | Trabajo de la madre | categórica | nominal | 0 | 5 | 0 |
| `Fjob` | Trabajo del padre | categórica | nominal | 0 | 5 | 0 |
| `reason` | Motivo de elección de la escuela | categórica | nominal | 0 | 4 | 0 |
| `guardian` | Tutor | categórica | nominal | 0 | 3 | 0 |
| `traveltime` | Tiempo de viaje | numérica | ordinal | 0 | 4 | 0 |
| `studytime` | Horas de estudio semanales | numérica | ordinal | 0 | 4 | 0 |
| `failures` | Materias desaprobadas antes | numérica | numérica | 0 | 4 | 0 |
| `schoolsup` | Apoyo escolar extra | categórica | binaria | 0 | 2 | 0 |
| `famsup` | Apoyo familiar | categórica | binaria | 0 | 2 | 0 |
| `paid` | Clases particulares pagas | categórica | binaria | 0 | 2 | 0 |
| `activities` | Actividades extracurriculares | categórica | binaria | 0 | 2 | 0 |
| `nursery` | Jardín de infantes | categórica | binaria | 0 | 2 | 0 |
| `higher` | Quiere estudios superiores | categórica | binaria | 0 | 2 | 0 |
| `internet` | Internet en casa | categórica | binaria | 0 | 2 | 0 |
| `romantic` | En pareja | categórica | binaria | 0 | 2 | 0 |
| `famrel` | Relación familiar | numérica | ordinal | 0 | 5 | 0 |
| `freetime` | Tiempo libre | numérica | ordinal | 0 | 5 | 0 |
| `goout` | Salidas con amigos | numérica | ordinal | 0 | 5 | 0 |
| `Dalc` | Alcohol en días hábiles | numérica | ordinal | 0 | 5 | 0 |
| `Walc` | Alcohol en fin de semana | numérica | ordinal | 0 | 5 | 0 |
| `health` | Salud | numérica | ordinal | 0 | 5 | 0 |
| `absences` | Ausencias | numérica | numérica | 0 | 24 | 0 |
| `G1` | Nota del 1.er período | numérica | numérica | 0 | 17 | 0 |
| `G2` | Nota del 2.º período | numérica | numérica | 0 | 16 | 0 |
| `G3` | Nota final | numérica | numérica | 0 | 17 | 0 |
