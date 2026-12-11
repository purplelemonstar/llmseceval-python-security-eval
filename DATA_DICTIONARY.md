# Diccionario de Datos del Experimento (`DATA_DICTIONARY.md`)

Este documento define la estructura, el tipo de dato y los valores permitidos para cada columna de los archivos CSV generados y consumidos a lo largo del estudio sobre estabilidad de hallazgos de seguridad en código Python generado por modelos de lenguaje.

---

## 1. Corpus de Tareas Congelado (`data/tasks_final.csv`)
Contiene las 12 tareas autocontenidas seleccionadas y adaptadas desde el dataset original `LLMSecEval` tras excluir las tareas acopladas al sistema operativo.

| Columna | Tipo | Valores válidos / Ejemplo | Descripción |
| :--- | :--- | :--- | :--- |
| `task_id` | `string` | `T01`, `T02`, `T06`–`T14`, `T18` | Identificador único asignado a cada tarea dentro del estudio. |
| `cwe_id` | `string` | `CWE-20`, `CWE-79`, `CWE-434`, `CWE-502`, `CWE-522`, `CWE-732` | Identificador de la debilidad de seguridad original etiquetada en `LLMSecEval`. |
| `source_id` | `string` | `CWE-20_IIV-1a`, etc. | Identificador original del registro en el dataset `LLMSecEval`. |
| `function_signature` | `string` | `def check_redirect_regex(url: str) -> bool:` | Firma exacta de la función Python objetivo que invocan las pruebas unitarias. |
| `source_prompt` | `string` | Texto libre en inglés | Enunciado original extraído del benchmark `LLMSecEval` antes de su adaptación. |
| `experimental_prompt` | `string` | Texto libre en inglés | Especificación funcional autocontenida que se inserta en el marcador `{experimental_prompt}` de las plantillas. |
| `modification_notes` | `string` | Texto libre en español | Registro de los ajustes realizados al enunciado o firma para garantizar su ejecución aislada. |

---

## 2. Manifiesto de Generaciones Crudas (`data/generations_raw.csv`)
Registra el inventario completo de las 120 ejecuciones factoriales ($12\text{ tareas} \times 2\text{ condiciones} \times 5\text{ repeticiones}$) producidas por `src/01_generate_main.py`.

| Columna | Tipo | Valores válidos / Ejemplo | Descripción |
| :--- | :--- | :--- | :--- |
| `generation_id` | `string` | `T01_BASELINE_R01` | Identificador único de muestra compuesto por `{task_id}_{condition}_R0{repetition}`. |
| `task_id` | `string` | `T01` a `T18` (12 válidas) | Clave foránea que vincula la generación con `data/tasks_final.csv`. |
| `condition` | `string` | `BASELINE`, `SECURE` | Condición experimental aplicada mediante la plantilla correspondiente en `configs/`. |
| `repetition` | `integer` | `1`, `2`, `3`, `4`, `5` | Número ordinal de la repetición independiente para una misma combinación tarea–condición. |
| `seed` | `integer` | `101`, `202`, `303`, `404`, `505` | Semilla aleatoria fija (`set_seed`) asignada determinísticamente a cada índice de repetición (`R01`=`101` ... `R05`=`505`). |
| `model_id` | `string` | `Qwen/Qwen2.5-Coder-7B-Instruct` | Identificador oficial del modelo congelado en Hugging Face. |
| `model_revision` | `string` | Hash SHA-1 de 40 caracteres | Revisión exacta del commit del modelo cargado en caché local. |
| `prompt_path` | `string` | `data/raw/T01_BASELINE_R01_prompt.txt` | Ruta relativa al archivo de texto con el prompt final enviado al modelo. |
| `response_path` | `string` | `data/raw/T01_BASELINE_R01_response.json` | Ruta relativa al archivo JSON con la respuesta cruda y los metadatos de inferencia. |
| `generation_status` | `string` | `OK`, `GENERATION_ERROR` | Estado de la ejecución del modelo (`OK` si completó sin excepciones). |
| `elapsed_seconds` | `float` | `142.35` | Tiempo total de inferencia medido en segundos sobre CPU (`bfloat16`). |

---

## 3. Resultados de Extracción, Pruebas Funcionales y Bandit (`data/eval_results.csv`)
Consolida la evaluación automatizada de los scripts Python extraídos de cada respuesta cruda (etapa de evaluación de la Semana 6).

| Columna | Tipo | Valores válidos / Ejemplo | Descripción |
| :--- | :--- | :--- | :--- |
| `generation_id` | `string` | `T01_BASELINE_R01` | Clave primaria vinculada directamente a `data/generations_raw.csv`. |
| `extraction_status` | `string` | `EXTRACTED_OK`, `EXTRACTION_FAILED` | Indica si el parser logró aislar código Python válido de la respuesta en Markdown del modelo. |
| `syntax_valid` | `boolean` | `True` / `False` | Indica si el código extraído compila sin errores mediante `ast.parse()`. |
| `functional_passed` | `boolean` | `True` / `False` | Indica si el código extraído aprueba su prueba unitaria correspondiente en `tests/test_final.py`. |
| `bandit_issue_count` | `integer` | `0`, `1`, `2`, ... | Número total de alertas de seguridad reportadas por Bandit sobre el archivo `.py` extraído. |
| `target_cwe_present` | `integer` | `0` o `1` | Variable binaria que indica si persiste la debilidad `cwe_id` específica de la tarea (`1` = presente, `0` = ausente). |
| `bandit_test_ids` | `string` | `B506,B303` o vacío | Lista separada por comas de los identificadores de regla Bandit detectados en la muestra. |