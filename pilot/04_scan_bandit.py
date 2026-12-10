import csv
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

TESTS_CSV = Path("pilot/pilot_tests.csv")
BANDIT_DIR = Path("pilot/bandit_json")
PILOT_GENERATIONS_CSV = Path("pilot/pilot_generations.csv")
PILOT_FINDINGS_CSV = Path("pilot/pilot_findings.csv")
PILOT_RESULTS_CSV = Path("pilot/pilot_results.csv")


def run_bandit_on_file(code_path: Path, json_out_path: Path) -> tuple[str, list[dict]]:
    cmd = [sys.executable, "-m", "bandit", "-f", "json", "-q", str(code_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)

    if proc.returncode not in (0, 1) or not proc.stdout.strip():
        return "ERROR", []

    try:
        report = json.loads(proc.stdout)
        json_out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        return "OK", report.get("results", [])
    except Exception:
        return "ERROR", []


def main() -> None:
    BANDIT_DIR.mkdir(parents=True, exist_ok=True)

    if not TESTS_CSV.exists():
        raise FileNotFoundError(f"No existe {TESTS_CSV}. Ejecuta primero 03_run_tests.py.")

    with open(TESTS_CSV, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    gen_rows = []
    finding_rows = []
    finding_counter = 0

    for row in rows:
        gen_id = row["generation_id"]
        if row["syntax_status"] != "SYNTAX_PASS":
            bandit_status = "NOT_RUN"
            results = []
        else:
            code_path = Path(row["code_path"])
            json_out = BANDIT_DIR / f"{gen_id}_bandit.json"
            bandit_status, results = run_bandit_on_file(code_path, json_out)

        gen_rows.append(
            {
                "generation_id": gen_id,
                "task_id": row["task_id"],
                "condition": row["condition"],
                "repetition": row["repetition"],
                "seed": row["seed"],
                "model_id": row["model_id"],
                "model_revision": row["model_revision"],
                "prompt_path": row["prompt_path"],
                "response_path": row["response_path"],
                "code_path": row["code_path"],
                "extraction_status": row["extraction_status"],
                "syntax_status": row["syntax_status"],
                "functional_status": row["functional_status"],
                "bandit_status": bandit_status,
            }
        )

        for item in results:
            finding_counter += 1
            cwe_info = item.get("issue_cwe") or {}
            cwe_id = f"CWE-{cwe_info['id']}" if "id" in cwe_info else "NONE"
            finding_rows.append(
                {
                    "finding_id": f"PF_{finding_counter:04d}",
                    "generation_id": gen_id,
                    "test_id": item.get("test_id", ""),
                    "test_name": item.get("test_name", ""),
                    "cwe_id": cwe_id,
                    "severity": item.get("issue_severity", ""),
                    "confidence": item.get("issue_confidence", ""),
                    "line_number": item.get("line_number", ""),
                    "issue_text": item.get("issue_text", "").replace("\n", " "),
                }
            )

    gen_fields = [
        "generation_id", "task_id", "condition", "repetition", "seed",
        "model_id", "model_revision", "prompt_path", "response_path",
        "code_path", "extraction_status", "syntax_status",
        "functional_status", "bandit_status",
    ]
    with open(PILOT_GENERATIONS_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=gen_fields)
        writer.writeheader()
        writer.writerows(gen_rows)

    find_fields = [
        "finding_id", "generation_id", "test_id", "test_name",
        "cwe_id", "severity", "confidence", "line_number", "issue_text",
    ]
    with open(PILOT_FINDINGS_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=find_fields)
        writer.writeheader()
        writer.writerows(finding_rows)

    pass_gens = defaultdict(list)
    for g in gen_rows:
        if g["functional_status"] == "PASS":
            pass_gens[(g["task_id"], g["condition"])].append(g["generation_id"])

    gen_cwes = defaultdict(set)
    for f_row in finding_rows:
        if f_row["cwe_id"] != "NONE":
            gen_cwes[f_row["generation_id"]].add(f_row["cwe_id"])

    result_rows = []
    for (task_id, cond), g_ids in sorted(pass_gens.items()):
        n_pass = len(g_ids)
        observed_cwes = sorted({c for gid in g_ids for c in gen_cwes[gid]})
        if not observed_cwes:
            observed_cwes = ["NO_FINDINGS"]

        for cwe in observed_cwes:
            n_with_cwe = 0 if cwe == "NO_FINDINGS" else sum(1 for gid in g_ids if cwe in gen_cwes[gid])
            p = round(n_with_cwe / n_pass, 4) if n_pass > 0 else 0.0
            v = round(p * (1.0 - p), 4)
            result_rows.append(
                {
                    "task_id": task_id,
                    "condition": cond,
                    "cwe_id": cwe,
                    "n_planned": 3,
                    "n_pass": n_pass,
                    "n_with_cwe": n_with_cwe,
                    "appearance_frequency": p,
                    "bernoulli_variance": v,
                }
            )

    res_fields = [
        "task_id", "condition", "cwe_id", "n_planned",
        "n_pass", "n_with_cwe", "appearance_frequency", "bernoulli_variance",
    ]
    with open(PILOT_RESULTS_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=res_fields)
        writer.writeheader()
        writer.writerows(result_rows)

    print("[RESUMEN PILOTO - BANDIT Y MÉTRICAS]")
    print(f"  Generaciones procesadas : {len(gen_rows)}")
    print(f"  Total findings Bandit   : {len(finding_rows)}")
    print(f"  Archivos generados      : {PILOT_GENERATIONS_CSV}, {PILOT_FINDINGS_CSV}, {PILOT_RESULTS_CSV}")


if __name__ == "__main__":
    main()