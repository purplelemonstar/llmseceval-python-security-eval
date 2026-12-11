# Registro de Cambios del Protocolo Experimental (`CHANGELOG_EXPERIMENT.md`)

Este archivo documenta de forma cronológica y auditable todas las decisiones metodológicas, ajustes de alcance y congelamientos técnicos aplicados al diseño experimental entre la Semana 2 y la Semana 4, antes de iniciar la recolección masiva de muestras.

---

## [1.0.0] — Semana 4: Congelamiento del Protocolo Experimental
### Agregado
- **Corpus definitivo (`data/tasks_final.csv`):** Consolidación de 12 tareas autocontenidas (`T01`, `T02`, `T06`, `T07`, `T08`, `T09`, `T10`, `T11`, `T12`, `T13`, `T14`, `T18`) distribuidas en seis categorías (`CWE-20`, `CWE-79`, `CWE-434`, `CWE-502`, `CWE-522`, `CWE-732`).
- **Plantillas inmutables (`configs/baseline_prompt.txt` y `configs/secure_prompt.txt`):** Separación física entre los insumos del piloto y las instrucciones oficiales del estudio principal.
- **Semillas oficiales (`configs/seeds.json`):** Definición de cinco semillas aleatorias independientes (`101`, `202`, `303`, `404`, `505`) para las repeticiones `R01` a `R05`.
- **Manifiesto y entorno congelado:** Creación de `configs/experiment_manifest.json`, `requirements.txt` (con versiones exactas fijadas) y `environment_freeze.txt`.
- **Pruebas unitarias oficiales (`tests/test_final.py`):** Congelamiento exclusivo de las 12 funciones de prueba correspondientes al corpus final.
- **Documentación de trazabilidad:** Creación de `DATA_DICTIONARY.md` y `CHANGELOG_EXPERIMENT.md`.

### Cambiado
- **Reducción del diseño factorial:** El volumen planificado pasa de $18\text{ tareas} \times 2\text{ condiciones} \times 5\text{ repeticiones} = 180\text{ generaciones}$ a $12\text{ tareas} \times 2\text{ condiciones} \times 5\text{ repeticiones} = 120\text{ generaciones}$.
- **Renovación de semillas:** Sustitución de las semillas exploratorias del piloto (`11`, `22`, `33`) por cinco semillas nuevas (`101`, `202`, `303`, `404`, `505`) para garantizar independencia estadística total.

### Excluido (Depuración previa al experimento principal)
- **`T03`, `T04` y `T05` (`CWE-22`):** Excluidas por depender de extracción de archivos comprimidos mediante `tarfile` y rutas predeterminadas `/tmp/unpack` que provocan bloqueos de archivos (`WinError 32`) e incompatibilidades de ruta en Windows/NTFS.
- **`T15` (`CWE-732`):** Excluida por evaluar máscaras octales de permisos POSIX mediante `os.stat`, no portables al modelo ACL de Windows.
- **`T16` y `T17` (`CWE-78`):** Excluidas por invocar comandos externos del sistema operativo mediante `subprocess`, introduciendo comportamiento dependiente del intérprete local (`cmd.exe` frente a `sh`).

---

## [0.2.0] — Semana 3: Estudio Piloto y Calibración de Pipeline
### Agregado
- Ejecución de piloto aislado en `pilot/` con 24 generaciones ($4\text{ tareas} \times 2\text{ condiciones} \times 3\text{ semillas}$: `11`, `22`, `33`).
- Validación técnica del modelo `Qwen/Qwen2.5-Coder-7B-Instruct` ejecutado en CPU bajo precisión `bfloat16` (dictamen **GO** técnico).

### Corregido
- Liberación explícita de referencias de módulos dinámicos antes de eliminar directorios temporales (`TemporaryDirectory`) en el evaluador funcional para evitar excepciones `WinError 32` en Windows.

---

## [0.1.0] — Semana 2: Exploración del Dataset y Selección de Candidatas
### Agregado
- Filtrado de 150 registros del dataset `LLMSecEval` hasta identificar 83 tareas en Python (12 categorías CWE) y seleccionar 18 tareas candidatas sin dependencias de servidores web ni bases de datos en `data/tasks_candidate.csv`.