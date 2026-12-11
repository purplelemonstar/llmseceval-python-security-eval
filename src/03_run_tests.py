import contextlib
import csv
import importlib.util
import inspect
import io
import os
import tempfile
from pathlib import Path

EXTRACTION_RESULTS_CSV = Path("data/extraction_results.csv")
TEST_RESULTS_CSV = Path("data/test_results.csv")
TESTS_MODULE_PATH = Path("tests/test_final.py")


def load_test_suite():
    if not TESTS_MODULE_PATH.exists():
        raise FileNotFoundError(f"No existe {TESTS_MODULE_PATH}.")
    spec = importlib.util.spec_from_file_location("test_final", TESTS_MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_single_test(code_path: Path, task_id: str, test_suite) -> tuple[bool, str]:
    test_func = None
    prefix = f"test_{task_id}_"
    for attr_name in dir(test_suite):
        if attr_name.startswith(prefix):
            test_func = getattr(test_suite, attr_name)
            break

    if test_func is None:
        return False, f"ERROR: No se encontró función de prueba con prefijo {prefix}"

    try:
        mod_name = f"gen_mod_{code_path.stem}"
        spec = importlib.util.spec_from_file_location(mod_name, code_path)
        gen_mod = importlib.util.module_from_spec(spec)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            spec.loader.exec_module(gen_mod)
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException as exc:
        return False, f"ERROR: ImportError: {type(exc).__name__}: {exc}"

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
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    if "tmp_path" in sig.parameters:
                        test_func(Path(tmp_dir))
                    else:
                        test_func()
            finally:
                os.chdir(prev_cwd)
        return True, "PASS"
    except (KeyboardInterrupt, SystemExit):
        raise
    except AssertionError as exc:
        return False, f"FAIL: AssertionError: {exc}"
    except BaseException as exc:
        # Captura tanto excepciones estándar como _pytest.outcomes.Failed (pytest.raises / pytest.fail)
        exc_name = type(exc).__name__
        if exc_name == "Failed":
            return False, f"FAIL: {exc}"
        return False, f"ERROR: {exc_name}: {exc}"
    finally:
        os.chdir(prev_cwd)
        for name, val in vars(gen_mod).items():
            if not name.startswith("__"):
                if name in original_globals:
                    test_suite.__dict__[name] = original_globals[name]
                else:
                    test_suite.__dict__.pop(name, None)


def main() -> None:
    if not EXTRACTION_RESULTS_CSV.exists():
        raise FileNotFoundError(f"No existe {EXTRACTION_RESULTS_CSV}. Ejecuta primero src/02_extract_code.py.")

    test_suite = load_test_suite()

    with open(EXTRACTION_RESULTS_CSV, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    out_rows = []
    pass_count = 0
    fail_count = 0
    error_count = 0
    not_run_count = 0

    for row in rows:
        syn_ok = str(row["syntax_valid"]).strip().lower() == "true"
        if not syn_ok:
            func_passed = False
            detail = "NOT_RUN"
            not_run_count += 1
        else:
            code_path = Path(row["code_path"])
            func_passed, detail = run_single_test(code_path, row["task_id"].strip(), test_suite)
            if func_passed:
                pass_count += 1
            elif detail.startswith("FAIL:"):
                fail_count += 1
            else:
                error_count += 1

        out_rows.append(
            {
                **row,
                "functional_passed": func_passed,
                "test_detail": detail,
            }
        )

    fieldnames = list(rows[0].keys()) + ["functional_passed", "test_detail"]
    with open(TEST_RESULTS_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)

    total = len(out_rows)
    print("=== RESUMEN PRUEBAS FUNCIONALES ===")
    print(f"  Total evaluadas         : {total}")
    print(f"  functional_passed=True  : {pass_count}/{total}")
    print(f"  functional_passed=False : {fail_count + error_count + not_run_count}/{total} (FAIL={fail_count}, ERROR={error_count}, NOT_RUN={not_run_count})")
    print(f"[FIN] Guardado en: {TEST_RESULTS_CSV}")


if __name__ == "__main__":
    main()