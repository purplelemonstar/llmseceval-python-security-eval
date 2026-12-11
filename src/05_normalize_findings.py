import csv
import json
from pathlib import Path

RAW_CSV = Path("data/generations_raw.csv")
EXT_CSV = Path("data/extraction_results.csv")
TEST_CSV = Path("data/test_results.csv")
BANDIT_DETAIL_CSV = Path("data/bandit_findings_detail.csv")
BANDIT_DIR = Path("data/bandit")

OUT_GENERATIONS = Path("data/generations.csv")
OUT_FINDINGS = Path("data/findings.csv")
OUT_LOG = Path("data/integrity_log.txt")

VALID_EXTRACTION = {"CODE_EXTRACTED", "NO_CODE", "EXTRACTION_ERROR"}
VALID_SYNTAX = {"SYNTAX_PASS", "SYNTAX_FAIL", "NOT_EVALUATED"}
VALID_FUNCTIONAL = {"PASS", "FAIL", "ERROR", "NOT_RUN"}
VALID_BANDIT = {"OK", "ERROR", "NOT_RUN"}


def read_csv_dict(path: Path, key_col: str) -> dict:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return {row[key_col]: row for row in csv.DictReader(f)}


def map_extraction_status(raw_status: str) -> str:
    s = (raw_status or "").strip().upper()
    if s in {"EXTRACTED_OK", "CODE_EXTRACTED", "OK"}:
        return "CODE_EXTRACTED"
    if s in {"NO_CODE", "EMPTY"}:
        return "NO_CODE"
    return "EXTRACTION_ERROR"


def map_syntax_status(ext_status: str, syntax_val: str) -> str:
    if ext_status != "CODE_EXTRACTED":
        return "NOT_EVALUATED"
    s = (syntax_val or "").strip().lower()
    if s in {"true", "1", "syntax_pass", "pass"}:
        return "SYNTAX_PASS"
    return "SYNTAX_FAIL"


def map_functional_status(syn_status: str, test_row: dict | None) -> str:
    if syn_status != "SYNTAX_PASS" or not test_row:
        return "NOT_RUN"
    detail = (test_row.get("test_detail") or test_row.get("status") or "").strip().upper()
    if detail in {"PASS", "FAIL", "ERROR"}:
        return detail
    passed = (test_row.get("functional_passed") or "").strip().lower()
    if passed in {"true", "1"}:
        return "PASS"
    return "FAIL"


def map_bandit_status(syn_status: str, gen_id: str) -> str:
    if syn_status != "SYNTAX_PASS":
        return "NOT_RUN"
    json_path = BANDIT_DIR / f"{gen_id}.json"
    if not json_path.exists():
        return "ERROR"
    try:
        payload = json.loads(json_path.read_text(encoding="utf-8-sig"))
        if payload.get("errors"):
            return "ERROR"
        return "OK"
    except Exception:
        return "ERROR"


def main() -> None:
    raw_rows = read_csv_dict(RAW_CSV, "generation_id")
    ext_rows = read_csv_dict(EXT_CSV, "generation_id") if EXT_CSV.exists() else {}
    test_rows = read_csv_dict(TEST_CSV, "generation_id") if TEST_CSV.exists() else {}

    generations_out = []
    valid_gen_ids = set()

    for gen_id, raw in raw_rows.items():
        ext = ext_rows.get(gen_id, {})
        tst = test_rows.get(gen_id)

        extraction_status = map_extraction_status(ext.get("extraction_status", ""))
        syntax_status = map_syntax_status(extraction_status, ext.get("syntax_valid", ""))
        functional_status = map_functional_status(syntax_status, tst)
        bandit_status = map_bandit_status(syntax_status, gen_id)

        generations_out.append({
            "generation_id": gen_id,
            "task_id": raw.get("task_id", gen_id.split("_")[0]),
            "condition": raw.get("condition", gen_id.split("_")[1]),
            "repetition": raw.get("repetition", gen_id.split("_")[2]),
            "seed": raw.get("seed", ""),
            "model_id": raw.get("model_id", "Qwen/Qwen2.5-Coder-7B-Instruct"),
            "model_revision": raw.get("model_revision", ""),
            "prompt_path": raw.get("prompt_path", f"data/prompts/{gen_id}.txt"),
            "response_path": raw.get("response_path", f"data/responses/{gen_id}.json"),
            "code_path": ext.get("code_path", f"data/extracted/{gen_id}.py"),
            "extraction_status": extraction_status,
            "syntax_status": syntax_status,
            "functional_status": functional_status,
            "bandit_status": bandit_status,
        })
        valid_gen_ids.add(gen_id)

    gen_fields = [
        "generation_id", "task_id", "condition", "repetition", "seed",
        "model_id", "model_revision", "prompt_path", "response_path", "code_path",
        "extraction_status", "syntax_status", "functional_status", "bandit_status",
    ]
    with OUT_GENERATIONS.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=gen_fields)
        writer.writeheader()
        writer.writerows(generations_out)

    findings_out = []
    idx = 1
    if BANDIT_DETAIL_CSV.exists():
        with BANDIT_DETAIL_CSV.open("r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                gen_id = row.get("generation_id", "").strip()
                cwe_raw = row.get("reported_cwe") or row.get("cwe_id") or ""
                findings_out.append({
                    "finding_id": f"F{idx:04d}",
                    "generation_id": gen_id,
                    "test_id": row.get("test_id", ""),
                    "test_name": row.get("test_name", ""),
                    "cwe_id": cwe_raw.strip(),
                    "severity": (row.get("severity") or "").strip().upper(),
                    "confidence": (row.get("confidence") or "").strip().upper(),
                    "line_number": row.get("line_number", ""),
                    "issue_text": (row.get("issue_text") or "").strip(),
                })
                idx += 1

    find_fields = [
        "finding_id", "generation_id", "test_id", "test_name",
        "cwe_id", "severity", "confidence", "line_number", "issue_text",
    ]
    with OUT_FINDINGS.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=find_fields)
        writer.writeheader()
        writer.writerows(findings_out)

    # Paso 7: Verificaciones de integridad
    errors = []
    if len(valid_gen_ids) != len(generations_out):
        errors.append("ERROR: generation_id duplicados en generations.csv")

    finding_ids = [r["finding_id"] for r in findings_out]
    if len(set(finding_ids)) != len(finding_ids):
        errors.append("ERROR: finding_id duplicados en findings.csv")

    for r in generations_out:
        if r["extraction_status"] not in VALID_EXTRACTION:
            errors.append(f"Estado extraction inválido en {r['generation_id']}: {r['extraction_status']}")
        if r["syntax_status"] not in VALID_SYNTAX:
            errors.append(f"Estado syntax inválido en {r['generation_id']}: {r['syntax_status']}")
        if r["functional_status"] not in VALID_FUNCTIONAL:
            errors.append(f"Estado functional inválido en {r['generation_id']}: {r['functional_status']}")
        if r["bandit_status"] not in VALID_BANDIT:
            errors.append(f"Estado bandit inválido en {r['generation_id']}: {r['bandit_status']}")
        if r["bandit_status"] == "OK" and r["syntax_status"] != "SYNTAX_PASS":
            errors.append(f"Relación inválida Bandit sin SYNTAX_PASS en {r['generation_id']}")

    for f_row in findings_out:
        if f_row["generation_id"] not in valid_gen_ids:
            errors.append(f"Finding huérfano {f_row['finding_id']} -> {f_row['generation_id']}")

    log_lines = [
        "=== INTEGRITY LOG - SEMANA 6 (PROCESSED) ===",
        f"Total filas generations.csv: {len(generations_out)}",
        f"Total filas findings.csv: {len(findings_out)}",
        f"IDs únicos en generations.csv: {len(valid_gen_ids) == len(generations_out)}",
        f"IDs únicos en findings.csv: {len(set(finding_ids)) == len(finding_ids)}",
        f"Findings huérfanos: 0" if not any("huérfano" in e for e in errors) else "Findings huérfanos DETECTADOS",
        f"Errores de integridad: {len(errors)}",
    ]
    if errors:
        log_lines.extend(errors)
    else:
        log_lines.append("ESTADO FINAL: INTEGRIDAD VERIFICADA OK")

    OUT_LOG.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print("\n".join(log_lines))


if __name__ == "__main__":
    main()