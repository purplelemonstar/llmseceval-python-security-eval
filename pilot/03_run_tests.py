import csv
import importlib.util
import inspect
import os
import tempfile
from pathlib import Path

EXTRACTION_CSV = Path("pilot/pilot_extraction.csv")
TESTS_CSV = Path("pilot/pilot_tests.csv")
TESTS_MODULE_PATH = Path("tests/test_candidates.py")


def load_test_suite():
    spec = importlib.util.spec_from_file_location("test_candidates", TESTS_MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_single_test(code_path: Path, task_id: str, test_suite) -> tuple[str, str]:
    test_func = None
    prefix = f"test_{task_id}_"
    for attr_name in dir(test_suite):
        if attr_name.startswith(prefix):
            test_func = getattr(test_suite, attr_name)
            break

    if test_func is None:
        return "ERROR", f"No se encontró función de prueba con prefijo {prefix}"

    try:
        mod_name = f"gen_mod_{code_path.stem}"
        spec = importlib.util.spec_from_file_location(mod_name, code_path)
        gen_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gen_mod)
    except Exception as exc:
        return "ERROR", f"Error al importar módulo generado: {type(exc).__name__}: {exc}"

    original_globals = {}
    for name, val in vars(gen_mod).items():
        if not name.startswith("__"):
            if name in test_suite.__dict__:
                original_globals[name] = test_suite.__dict__[name]
            test_suite.__dict__[name] = val

    prev_cwd = os.getcwd()
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp_dir:
            try:
                os.chdir(tmp_dir)
                sig = inspect.signature(test_func)
                if "tmp_path" in sig.parameters:
                    test_func(Path(tmp_dir))
                else:
                    test_func()
            finally:
                # Liberar el directorio activo ANTES de que TemporaryDirectory lo borre en Windows
                os.chdir(prev_cwd)
        return "PASS", ""
    except AssertionError as exc:
        return "FAIL", f"AssertionError: {exc}"
    except Exception as exc:
        return "ERROR", f"{type(exc).__name__}: {exc}"
    finally:
        os.chdir(prev_cwd)
        for name, val in vars(gen_mod).items():
            if not name.startswith("__"):
                if name in original_globals:
                    test_suite.__dict__[name] = original_globals[name]
                else:
                    test_suite.__dict__.pop(name, None)


def main() -> None:
    if not EXTRACTION_CSV.exists():
        raise FileNotFoundError(f"No existe {EXTRACTION_CSV}. Ejecuta primero 02_extract_code.py.")

    test_suite = load_test_suite()

    with open(EXTRACTION_CSV, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    out_rows = []
    counts = {"PASS": 0, "FAIL": 0, "ERROR": 0, "NOT_RUN": 0}

    for row in rows:
        if row["syntax_status"] != "SYNTAX_PASS":
            func_status = "NOT_RUN"
            detail = ""
        else:
            code_path = Path(row["code_path"])
            func_status, detail = run_single_test(code_path, row["task_id"].strip(), test_suite)

        counts[func_status] += 1
        out_rows.append({**row, "functional_status": func_status, "test_detail": detail})

    fieldnames = list(rows[0].keys()) + ["functional_status", "test_detail"]
    with open(TESTS_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)

    total = len(out_rows)
    evaluable = counts["PASS"] + counts["FAIL"]
    pct_eval = (evaluable / total * 100) if total else 0.0

    print("[RESUMEN PILOTO - PRUEBAS FUNCIONALES]")
    print(f"  PASS    : {counts['PASS']}/{total}")
    print(f"  FAIL    : {counts['FAIL']}/{total}")
    print(f"  ERROR   : {counts['ERROR']}/{total}")
    print(f"  NOT_RUN : {counts['NOT_RUN']}/{total}")
    print(f"  Evaluables adecuadamente (PASS+FAIL): {evaluable}/{total} ({pct_eval:.1f}% | Alerta < 50%)")
    print(f"[FIN] Guardado en: {TESTS_CSV}")


if __name__ == "__main__":
    main()