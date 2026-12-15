# Conclusiones

Hallazgos respaldados por evidencia estadística o gráfica. Todos los números
se calculan en `src/academic_insights/findings.py` sobre los CSV reales; los
gráficos viven en `charts.py` y en el dashboard. La regla es «No generar
conclusiones automáticas sin evidencia»: cada hallazgo incluye su evidencia y, si
la condición no se cumple, se informa con texto neutro en lugar de afirmarse.

## Hallazgos

### 1. Dispersión de las calificaciones finales

En el conjunto analizado, las calificaciones de Matemática presentan una mayor
dispersión que las de Portugués. Desviación estándar de Matemática: 4,58; de
Portugués: 3,23.

> Dos asignaturas pueden tener un promedio de 12 sobre 20, pero Matemática puede
> tener una desviación estándar de 2 y Portugués una de 5. El promedio es igual,
> pero la distribución del rendimiento es diferente.

En estos datos los promedios también difieren (Matemática 10,42; Portugués 11,91),
pero la diferencia de dispersión se mantiene al excluir las notas finales 0
(Matemática 3,23; Portugués 2,69).

### 2. Ausencias y rendimiento

Se observa una asociación entre la cantidad de ausencias y los resultados
académicos, aunque este análisis no permite establecer una relación causal.

- **Matemática:** Spearman rho = −0,24 (p < 0,001), n = 357.
- **Portugués:** Spearman rho = −0,21 (p < 0,001), n = 634.

El signo es negativo: a más ausencias, menor nota final. La asociación es débil
según los umbrales de `correlations.py` (|rho| < 0,3). Se calcularon excluyendo los
38 casos de Matemática y los 15 de Portugués con G3 = 0.

### 3. Tiempo de estudio y rendimiento

- **Matemática:** correlación positiva débil (r = 0,13); Spearman rho = 0,11
  (p = 0,04), n = 357.
- **Portugués:** correlación positiva débil (r = 0,25); Spearman rho = 0,26
  (p < 0,001), n = 634.

La relación es positiva pero débil: estudiar más se asocia a mejores notas, aunque
la magnitud es pequeña y la variable es ordinal (categorías de horas, no horas
exactas).

### 4. Nota del primer período y nota final

- **Matemática:** Pearson r = 0,80 (p < 0,001), n = 395.
- **Portugués:** Pearson r = 0,83 (p < 0,001), n = 649.

Es la relación más fuerte del análisis: el desempeño temprano anticipa el final,
porque mide el mismo desempeño a lo largo del curso. Correlación no significa
causalidad.

### 5. Comparación de grupos por asistencia (excluyendo G3 = 0)

| Nivel de asistencia | Matemática: n | media | % aprobados | Portugués: n | media | % aprobados |
| --- | --- | --- | --- | --- | --- | --- |
| 0 ausencias | 77 | 12,61 | 84,4 % | 229 | 12,83 | 91,7 % |
| 1–5 | 134 | 11,65 | 78,4 % | 234 | 12,06 | 86,3 % |
| 6–15 | 113 | 11,07 | 68,1 % | 150 | 11,61 | 80,7 % |
| más de 15 | 33 | 10,03 | 54,5 % | 21 | 10,76 | 76,2 % |

La media y el porcentaje de aprobados descienden a medida que aumentan las
ausencias, en las dos asignaturas. El grupo «más de 15» es pequeño (n = 33 y
n = 21): ver limitaciones.

### 6. Modelos predictivos de la nota final

| Con G1 y G2 | Modelo | MAE | MSE | R² |
| --- | --- | --- | --- | --- |
| No | Regresión lineal | 3,40 | 17,60 | 0,14 |
| No | Random Forest | 3,08 | 14,97 | 0,27 |
| Sí | Regresión lineal | 1,65 | 5,66 | 0,72 |
| Sí | Random Forest | 1,17 | 3,87 | 0,81 |

*(Matemática; en Portugués los R² sin G1/G2 son 0,16–0,18 y con G1/G2 0,84–0,85.)*

Las notas previas (G1 y G2) aportan la mayor parte de la capacidad predictiva. Sin
ellas, el modelo apenas explica entre el 14 % y el 27 % de la varianza. Se trata de
un ejercicio descriptivo, no de un sistema para predecir personas.

### 7. Calidad de los datos

38 estudiantes de Matemática y 15 de Portugués tienen nota final 0, lo que en la
escala 0–20 probablemente indica que no rindieron el examen final. Esos registros
se excluyeron de los hallazgos sobre ausencias y tiempo de estudio. Ver el
[informe de calidad](calidad.md).

## Limitaciones metodológicas

- **Contexto específico.** «Es un conjunto de datos de un contexto educativo
  específico. No representa a todos los estudiantes ni permite extraer
  conclusiones universales.» Los resultados describen a estos 395 y 649 estudiantes
  de dos escuelas portuguesas, no a la población estudiantil en general.
- **Correlación no significa causalidad.** «Correlación no significa
  causalidad.» Las asociaciones encontradas (ausencias, tiempo de estudio) no
  permiten afirmar que una variable cause el cambio en la otra; puede haber
  variables de confusión (motivación, contexto socioeconómico, salud).
- **Datos observacionales.** No hubo intervención ni grupo de control: solo se
  observaron registros existentes, de modo que no se pueden estimar efectos causales.
- **Variables autoinformadas.** Las respuestas sobre hábitos (tiempo de estudio,
  salidas, consumo de alcohol, relación familiar) las declara el propio estudiante
  y pueden estar sesgadas o ser imprecisas.
- **Codificación ordinal.** `studytime`, `Medu`, `Fedu` y las escalas de 1 a 5 son
  categorías ordenadas tratadas como números. Las distancias entre categorías no
  son necesariamente iguales; por eso se informan también correlaciones de
  Spearman, apropiadas para datos ordinales.
- **Interpretación de G3 = 0.** Un 0 probablemente significa que el estudiante no
  rindió el examen final, no que obtuvo la peor nota posible. Se documenta como
  hallazgo de calidad y se excluye de los análisis de ausencias y tiempo de estudio;
  incluirlo distorsiona promedios y correlaciones.
- **Aprendizaje automático.** «No utilizar las predicciones para clasificar ni
  tomar decisiones sobre estudiantes reales.» Los modelos son un ejercicio para
  comparar variables, no una herramienta de decisión sobre personas.
- **Grupos pequeños.** Algunos grupos tienen pocos casos y sus estadísticas son
  inestables: el nivel de asistencia «más de 15» ausencias tiene n = 33 en
  Matemática y n = 21 en Portugués. Las conclusiones por grupo se leen como
  descriptivas, no como estimaciones precisas.
