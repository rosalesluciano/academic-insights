# Diccionario de variables

Descripción de las 33 columnas del dataset UCI Student Performance, generada automáticamente desde `src/academic_insights/dictionary.py`.

**Cómo leer la columna «Tipo»:**

- **numérica:** cantidad real (edad, ausencias, notas).
- **ordinal:** categoría con orden, codificada como número (por ejemplo, 1 = muy bajo … 5 = muy alto). Para estas conviene Spearman antes que Pearson.
- **binaria / nominal:** categorías sin orden; van codificadas con texto.

Fuente: `data/raw/student.txt` (documentación oficial del dataset). Las descripciones están traducidas al español.

| Columna | Nombre | Tipo | Descripción | Rango / valores |
| --- | --- | --- | --- | --- |
| `school` | Escuela | binaria | GP = Gabriel Pereira, MS = Mousinho da Silveira | `GP`, `MS` |
| `sex` | Sexo | binaria | F = femenino, M = masculino | `F`, `M` |
| `age` | Edad | numérica | Edad del estudiante en años | 15–22 |
| `address` | Domicilio | binaria | U = urbano, R = rural | `R`, `U` |
| `famsize` | Tamaño de la familia | binaria | LE3 = 3 o menos, GT3 = más de 3 | `GT3`, `LE3` |
| `Pstatus` | Convivencia de los padres | binaria | T = juntos, A = separados | `A`, `T` |
| `Medu` | Educación de la madre | ordinal | 0 ninguna, 1 primaria, 2 de 5.º a 9.º grado, 3 secundaria, 4 superior | 0–4 |
| `Fedu` | Educación del padre | ordinal | 0 ninguna, 1 primaria, 2 de 5.º a 9.º grado, 3 secundaria, 4 superior | 0–4 |
| `Mjob` | Trabajo de la madre | nominal | docente, salud, servicios, en el hogar u otro | `at_home`, `health`, `other`, `services`, `teacher` |
| `Fjob` | Trabajo del padre | nominal | docente, salud, servicios, en el hogar u otro | `at_home`, `health`, `other`, `services`, `teacher` |
| `reason` | Motivo de elección de la escuela | nominal | cercanía, reputación, plan de estudios u otro | `course`, `home`, `other`, `reputation` |
| `guardian` | Tutor | nominal | madre, padre u otro | `father`, `mother`, `other` |
| `traveltime` | Tiempo de viaje | ordinal | 1 <15 min, 2 15–30 min, 3 30–60 min, 4 >1 hora | 1–4 |
| `studytime` | Horas de estudio semanales | ordinal | 1 <2 h, 2 2–5 h, 3 5–10 h, 4 >10 h | 1–4 |
| `failures` | Materias desaprobadas antes | numérica | Cantidad de reprobaciones previas (3 = 3 o más) | 0–3 |
| `schoolsup` | Apoyo escolar extra | binaria | Recibe apoyo educativo extra de la escuela | `no`, `yes` |
| `famsup` | Apoyo familiar | binaria | Recibe apoyo educativo de la familia | `no`, `yes` |
| `paid` | Clases particulares pagas | binaria | Toma clases pagas de la materia | `no`, `yes` |
| `activities` | Actividades extracurriculares | binaria | Participa en actividades extracurriculares | `no`, `yes` |
| `nursery` | Jardín de infantes | binaria | Asistió al jardín de infantes | `no`, `yes` |
| `higher` | Quiere estudios superiores | binaria | Quiere seguir estudios superiores | `no`, `yes` |
| `internet` | Internet en casa | binaria | Tiene acceso a internet en su casa | `no`, `yes` |
| `romantic` | En pareja | binaria | Está en una relación de pareja | `no`, `yes` |
| `famrel` | Relación familiar | ordinal | Calidad de la relación familiar, 1 muy mala a 5 excelente | 1–5 |
| `freetime` | Tiempo libre | ordinal | Tiempo libre después de clases, 1 muy poco a 5 mucho | 1–5 |
| `goout` | Salidas con amigos | ordinal | Frecuencia de salidas, 1 muy baja a 5 muy alta | 1–5 |
| `Dalc` | Alcohol en días hábiles | ordinal | Consumo, 1 muy bajo a 5 muy alto | 1–5 |
| `Walc` | Alcohol en fin de semana | ordinal | Consumo, 1 muy bajo a 5 muy alto | 1–5 |
| `health` | Salud | ordinal | Estado de salud actual, 1 muy malo a 5 muy bueno | 1–5 |
| `absences` | Ausencias | numérica | Cantidad de ausencias escolares | 0–93 |
| `G1` | Nota del 1.er período | numérica | Calificación de 0 a 20 | 0–20 |
| `G2` | Nota del 2.º período | numérica | Calificación de 0 a 20 | 0–20 |
| `G3` | Nota final | numérica | Calificación final de 0 a 20 (variable objetivo) | 0–20 |
