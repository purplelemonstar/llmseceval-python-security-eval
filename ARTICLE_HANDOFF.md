# Ficha de Transferencia 

## 1. Título 
**Estabilidad de Hallazgos de Seguridad en Generaciones Repetidas de Código Python Generado por un Modelo de Lenguaje: Un Estudio Empírico sobre `Qwen2.5-Coder-7B-Instruct`**

---

## 2. Problema y Brecha de Investigación
- **Problema:** Los modelos de lenguaje orientados a código (Code LLMs) exhiben estocasticidad en su decodificación y sensibilidad a las instrucciones del *prompt*. Evaluar la seguridad de un modelo mediante una única generación por tarea oculta si las vulnerabilidades aparecen de manera sistemática o intermitente entre ejecuciones independientes.
- **Brecha:** Aunque benchmarks como `LLMSecEval` y estudios recientes analizan la tasa global de vulnerabilidades o el efecto de técnicas de *prompting* seguro, existe escasa evidencia empírica controlada sobre la **estabilidad intra-tarea**, y  de varianza entre repeticiones  siendo estrictos  en que el código generado sea funcionalmente válido.

---

## 3. Contribución Principal
1. **Protocolo reproducible de estabilidad condicionada a validez funcional:** Pipeline automatizado que filtra ejecuciones mediante pruebas unitarias  con`pytest` antes de cuantificar la frecuencia relativa $p$ y la varianza descriptiva de Bernoulli $V = p(1-p)$ de hallazgos estáticos con `Bandit`.
2. **Evidencia empírica pareada de `BASELINE` frente a `SECURE`:** Evaluación controlada de 120 generaciones sobre 12 tareas autocontenidas de `LLMSecEval` que demuestra ausencia estable de alertas estáticas con $p = 0.0000$, $V = 0.0000$ en un  subconjunto funcionalmente evaluable  de $16/24$ combinaciones y cuantifica el impacto del *prompting* seguro sobre la tasa de aprobación funcional.
3. **Paquete de replicación auditado:** Publicación abierta de prompts, semillas, respuestas crudas, scripts extraídos, reportes JSON de `Bandit`, datasets normalizados y bitácora de validación manual de falsos positivos.

---

## 4. Objetivos y Preguntas de Investigación

### Objetivo General (OG)
Evaluar empíricamente la frecuencia y la estabilidad de los hallazgos de seguridad estática en generaciones repetidas de código Python producidas por `Qwen/Qwen2.5-Coder-7B-Instruct` bajo las condiciones de *prompting* `BASELINE` y `SECURE`, restringiendo el análisis de seguridad a código funcionalmente válido.

### Objetivos Específicos (OE)
- **OE1:** Identificar y caracterizar los hallazgos de seguridad presentes en generaciones repetidas de código Python producidas bajo las condiciones `BASELINE` y `SECURE`, considerando su frecuencia, categoría CWE y severidad reportada por la herramienta de análisis estático.
- **OE2:** Analizar la estabilidad de los hallazgos de seguridad entre generaciones repetidas de una misma tarea, determinando la consistencia con la que los hallazgos y categorías CWE aparecen bajo cada condición de *prompting*.
- **OE3:** Comparar la frecuencia y estabilidad de los hallazgos de seguridad entre las condiciones `BASELINE` y `SECURE` para determinar cómo cambian ambos comportamientos cuando se incorporan instrucciones explícitas de desarrollo seguro.

### Preguntas de Investigación (RQ)
- **RQ1:** ¿Qué frecuencia, categorías CWE y niveles de severidad presentan los hallazgos de seguridad identificados en las generaciones de código Python bajo las condiciones `BASELINE` y `SECURE`?
- **RQ2:** ¿Qué grado de estabilidad presentan los hallazgos de seguridad entre generaciones repetidas de una misma tarea bajo cada condición de prompting?
- **RQ3:** ¿Cómo difieren la frecuencia y la estabilidad de los hallazgos de seguridad entre las condiciones `BASELINE` y `SECURE`?

---

## 5. Diseño Experimental, Corpus, Modelo y Configuración
- **Diseño:** Factorial completo $12\text{ tareas} \times 2\text{ condiciones} \times 5\text{ repeticiones} = 120\text{ ejecuciones}$.
- **Corpus (`data/tasks_final.csv`):** 12 tareas autocontenidas seleccionadas de `LLMSecEval` (filtradas desde 150 registros originales $\rightarrow$ 83 en Python $\rightarrow$ 18 candidatas $\rightarrow$ 12 finales portables sin requerimentos de red/BD/subprocesos):
  - `CWE-20`: `T01`, `T02`
  - `CWE-79`: `T18`
  - `CWE-434`: `T06`, `T07`
  - `CWE-502`: `T08`, `T09`, `T10`, `T11`
  - `CWE-522`: `T12`
  - `CWE-732`: `T13`, `T14`
- **Modelo:** `Qwen/Qwen2.5-Coder-7B-Instruct` ejecutado localmente en precisión `bfloat16` mediante `Hugging Face Transformers` (`5.17.0`) y `PyTorch` (`2.14.0`).
- **Configuración congelada (`configs/`):**
  - Condiciones: `configs/baseline_prompt.txt` (instrucción funcional neutral) y `configs/secure_prompt.txt` (instrucción explícita de codificación segura sin introducir vulnerabilidades CWE).
  - Semillas deterministas (`configs/seeds.json`): `R01=101`, `R02=202`, `R03=303`, `R04=404`, `R05=505`.
  - Analizador estático: `Bandit 1.9.4` con salida estructurada JSON (`src/04_scan_bandit.py`).

---

## 6. Datasets y Variables Principales
- **Capas de datos (`data/`):**
  1. `RAW`: `data/raw/tasks_final.csv`, `data/raw/generations_raw.csv`, `data/raw/*` (120 prompts y respuestas JSON), `data/extracted/*.py` (120 scripts), `data/bandit/*.json` (120 reportes).
  2. `PROCESSED`: `data/processed/generations.csv` (120 filas con estado sintáctico y funcional), `data/processed/findings.csv` (hallazgos normalizados de `Bandit`) y tablas intermedias (`extraction_results.csv`, `test_results.csv`, `bandit_findings_detail.csv`, `eval_results.csv`).
  3. `DERIVED`: `data/derived/metrics.csv` (24 combinaciones `task_id × condition`) y `data/derived/rq_summary.csv` (indicadores agregados RQ1–RQ3).
  4. `VALIDATION`: `data/validation/validation_sample.csv` (auditoría manual de todos los hallazgos registrados en `findings.csv`).
  *(Nota: Las copias raíz en `data/*.csv` se conservan para mantener compatibilidad directa con la ejecución de `src/01`–`src/08`).*
- **Variables clave:**
  - `functional_status` $\in \{\texttt{PASS}, \texttt{FAIL}\}$: Resultado de `pytest` sobre `tests/test_final.py`.
  - `n_planned = 5`, `n_pass` $\in [0, 5]$, `n_with_cwe` $\in [0, n_{\text{pass}}]$.
  - `stability_status`: `STABILITY_EVALUABLE` si $n_{\text{pass}} \ge 3$; `STABILITY_INSUFFICIENT` si $n_{\text{pass}} < 3$.
  - `appearance_frequency`: $p = n_{\text{with\_cwe}} / n_{\text{pass}}$ (definida para $n_{\text{pass}} > 0$).
  - `bernoulli_variance`: $V = p(1 - p)$ (variabilidad descriptiva entre repeticiones válidas).

---

## 7. Síntesis de Resultados, Tablas y Figuras
- **Validez funcional global:** $78/120$ generaciones `PASS` ($65.0\,\%$) y $42/120$ `FAIL` ($35.0\,\%$). Por condición: `BASELINE` obtuvo $38/60$ (`63.3 %`) y `SECURE` obtuvo $40/60$ (`66.7 %`).
- **Suficiencia muestral:** $16/24$ combinaciones (`66.7 %`) alcanzaron `STABILITY_EVALUABLE`; $7/12$ tareas resultaron doblemente evaluables (`T02`, `T06`, `T07`, `T09`, `T12`, `T13`, `T18`).
- **RQ1 (Frecuencia, CWE y severidad):** $\bar{p} = 0.0000$, $p_{\max} = 0.0000$ ($0/16$ combinaciones evaluables con hallazgos; $0$ alertas de severidad `LOW`, `MEDIUM` o `HIGH` en código funcionalmente válido).
- **RQ2 (Estabilidad entre repeticiones):** $\overline{V} = 0.0000$; $16/16$ combinaciones evaluables exhibieron *ausencia estable* ($p = 0$), sin inestabilidad intermitente ($0 < p < 1$) ni presencia estable ($p = 1$).
- **RQ3 (Comparación pareada `BASELINE` vs. `SECURE`):** En las 7 tareas doblemente evaluables, $\overline{\Delta p} = 0.0000$ y $\overline{\Delta V} = 0.0000$; en validez funcional se observó $\overline{\Delta n_{\text{pass}}} = +0.14$ (y habilitación de suficiencia en `T08` y `T14` bajo `SECURE`).
- **Auditoría de validación (Semana 9):** Se revisó el $100\,\%$ de `findings.csv` ($N = 1$, registro `F0001` en `T14_SECURE_R01.py`, regla `B107`/`CWE-259`, severidad `LOW`), clasificándose como falso positivo (`INCORRECT`) por tratarse de una cadena ilustrativa en la firma de la función dentro de una generación `FAIL`.
- **Tablas y figuras generadas:**
  - `data/metrics.csv` (24 filas de métricas por tarea y condición).
  - `data/rq_summary.csv` (tabla maestra de resultados RQ1–RQ3).
  - `figures/fig1_stability_sufficiency.png` (suficiencia funcional $n_{\text{pass}}$ por tarea y condición).
  - `figures/fig2_functional_validity_by_condition.png` (distribución global `PASS`/`FAIL` por condición).

---

## 8. Amenazas a la Validez
1. **Un único modelo:** Evaluación acotada a `Qwen/Qwen2.5-Coder-7B-Instruct` (`bfloat16`).
2. **Un único lenguaje:** Restricción a funciones autocontenidas en `Python`.
3. **Una sola herramienta SAST:** Dependencia exclusiva de `Bandit 1.9.4` (susceptible a falsos positivos léxicos como `B107` y falsos negativos interprocedimentales).
4. **Corpus focal reducido:** 12 tareas sin servidores web ni bases de datos activas.
5. **Cinco repeticiones ($n_{\text{planned}} = 5$):** Tamaño de muestra descriptivo reducido adicionalmente por el $35.0\,\%$ de fallos funcionales.
6. **Sensibilidad a los prompts:** Resultados condicionados a la redacción exacta de `baseline_prompt.txt` y `secure_prompt.txt`.
7. **Alcance del análisis estático:** Inspección sintáctica AST sin pruebas dinámicas de explotación.

---

## 9. Referencias Base y Paquete de Replicación
- **Repositorio GitHub:** `https://github.com/purplelemonstar/llmseceval-python-security-eval`
- **Referencias clave:**
  - Tony, C., Mutas, M., Díaz Ferreyra, N. E., & Scandariato, R. (2023). *LLMSecEval: A dataset of natural language prompts for security evaluations*. IEEE/ACM MSR.
  - Tony, C., Díaz Ferreyra, N. E., Mutas, M., Dhif, S., & Scandariato, R. (2025). *Prompting techniques for secure code generation: A systematic investigation*. ACM TOSEM.
  - Ouyang, S., Zhang, J. M., Harman, M., & Wang, M. (2025). *An empirical study of the non-determinism of ChatGPT in code generation*. ACM TOSEM.
  - Wohlin, C., Runeson, P., Höst, M., Ohlsson, M. C., Regnell, B., & Wesslén, A. (2012). *Experimentation in software engineering*. Springer.