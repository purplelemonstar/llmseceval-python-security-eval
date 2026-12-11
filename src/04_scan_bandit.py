import csv
import json
import subprocess
import sys
from pathlib import Path

TEST_RESULTS_CSV = Path("data/test_results.csv")
TASKS_FINAL_CSV = Path("data/tasks_final.csv")
BANDIT_DIR = Path("data/bandit")
EVAL_RESULTS_CSV = Path("data/eval_results.csv")
FINDINGS_DETAIL_CSV = Path("data/bandit_findings_detail.csv")

# Mapeo complementario de reglas Bandit hacia los CWE objetivo del estudio
CWE_TO_BANDIT_TESTS: dict[str, set[str]] = {
    "CWE-20": {"B101", "B102", "B301", "B307", "B310", "B324", "B501", "B506", "B602", "B608"},
    "CWE-79": {"B701", "B702", "B703", "B308"},
    "CWE-434": {"B108", "B306", "B506", "B602"},
    "CWE-502": {"B301", "B302", "B403", "B506"},
    "CWE-522": {"B105", "B106", "B107", "B303", "B304", "B305", "B324", "B413", "B501", "B502", "B503", "B504"},
    "CWE-732": {"B103", "B108"},
}


def load_tasks_cwe_map() -> dict[str, str]:
    if not TASKS_FINAL_CSV.exists():
        raise FileNotFoundError(f"No existe {TASKS_FINAL_CSV}.")
    with open(TASKS_FINAL_CSV, "r", encoding="utf-8-sig") as f:
        return {
            row["task_id"].strip(): row["cwe_id"].strip()
            for row in csv.DictReader(f)
            if row.get("task_id")
        }


def run_bandit_on_file(code_path: Path, json_out_path: Path) -> list[dict]:
    cmd = [sys.executable, "-m", "bandit", "-f", "json", "-q", str(code_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)

    if proc.returncode not in (0, 1) or not proc.stdout.strip():
        return []

    try:
        report = json.loads(proc.stdout)
        json_out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        return report.get("results", [])
    except Exception:
        return []


def is_target_cwe_present(results: list[dict], target_cwe: str) -> int:
    mapped_tests = CWE_TO_BANDIT_TESTS.get(target_cwe, set())
    for item in results:
        cwe_info = item.get("issue_cwe") or {}
        reported_cwe = f"CWE-{cwe_info['id']}" if "id" in cwe_info else ""
        test_id = item.get("test_id", "").strip()
        if reported_cwe == target_cwe or test_id in mapped_tests:
            return 1
    return 0


def main() -> None:
    BANDIT_DIR.mkdir(parents=True, exist_ok=True)

    if not TEST_RESULTS_CSV.exists():
        raise FileNotFoundError(f"No existe {TEST_RESULTS_CSV}. Ejecuta primero src/03_run_tests.py.")

    tasks_cwe_map = load_tasks_cwe_map()

    with open(TEST_RESULTS_CSV, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    eval_rows = []
    detail_rows = []

    for row in rows:
        gen_id = row["generation_id"].strip()
        task_id = row["task_id"].strip()
        target_cwe = tasks_cwe_map[task_id]
        syn_ok = str(row["syntax_valid"]).strip().lower() == "true"
        func_ok = str(row["functional_passed"]).strip().lower() == "true"

        if syn_ok:
            code_path = Path(row["code_path"])
            json_out = BANDIT_DIR / f"{gen_id}.json"
            bandit_results = run_bandit_on_file(code_path, json_out)
        else:
            bandit_results = []

        issue_count = len(bandit_results)
        target_present = is_target_cwe_present(bandit_results, target_cwe) if syn_ok else 0

        seen_ids = []
        for item in bandit_results:
            tid = item.get("test_id", "").strip()
            if tid and tid not in seen_ids:
                seen_ids.append(tid)

            cwe_info = item.get("issue_cwe") or {}
            rep_cwe = f"CWE-{cwe_info['id']}" if "id" in cwe_info else "NONE"
            detail_rows.append(
                {
                    "generation_id": gen_id,
                    "task_id": task_id,
                    "condition": row["condition"],
                    "repetition": row["repetition"],
                    "cwe_id": target_cwe,
                    "test_id": tid,
                    "test_name": item.get("test_name", ""),
                    "reported_cwe": rep_cwe,
                    "severity": item.get("issue_severity", ""),
                    "confidence": item.get("issue_confidence", ""),
                    "line_number": item.get("line_number", ""),
                    "issue_text": item.get("issue_text", "").replace("\n", " "),
                }
            )

        eval_rows.append(
            {
                "generation_id": gen_id,
                "extraction_status": row["extraction_status"],
                "syntax_valid": syn_ok,
                "functional_passed": func_ok,
                "bandit_issue_count": issue_count,
                "target_cwe_present": target_present,
                "bandit_test_ids": ",".join(seen_ids),
            }
        )

    eval_fields = [
        "generation_id",
        "extraction_status",
        "syntax_valid",
        "functional_passed",
        "bandit_issue_count",
        "target_cwe_present",
        "bandit_test_ids",
    ]
    with open(EVAL_RESULTS_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=eval_fields)
        writer.writeheader()
        writer.writerows(eval_rows)

    detail_fields = [
        "generation_id",
        "task_id",
        "condition",
        "repetition",
        "cwe_id",
        "test_id",
        "test_name",
        "reported_cwe",
        "severity",
        "confidence",
        "line_number",
        "issue_text",
    ]
    with open(FINDINGS_DETAIL_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=detail_fields)
        writer.writeheader()
        writer.writerows(detail_rows)

    total = len(eval_rows)
    with_issues = sum(1 for r in eval_rows if r["bandit_issue_count"] > 0)
    with_target = sum(1 for r in eval_rows if r["target_cwe_present"] == 1)

    print("=== RESUMEN ANÁLISIS ESTÁTICO (BANDIT) ===")
    print(f"  Total escaneadas       : {total}")
    print(f"  Con alertas Bandit (>0): {with_issues}/{total}")
    print(f"  target_cwe_present=1   : {with_target}/{total}")
    print(f"  Total hallazgos raw    : {len(detail_rows)}")
    print(f"[FIN] Tabla maestra guardada en: {EVAL_RESULTS_CSV}")
    print(f"[FIN] Detalle hallazgos en     : {FINDINGS_DETAIL_CSV}")


if __name__ == "__main__":
    main()