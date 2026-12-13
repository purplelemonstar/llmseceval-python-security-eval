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