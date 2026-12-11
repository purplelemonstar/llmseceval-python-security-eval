import csv
from collections import defaultdict
from pathlib import Path

TASKS_CSV = Path("data/tasks_final.csv")
GENERATIONS_CSV = Path("data/generations.csv")
FINDINGS_CSV = Path("data/findings.csv")

OUT_METRICS_CSV = Path("data/metrics.csv")
OUT_MANUAL_LOG = Path("data/manual_checks_week7.txt")


def compute_row_metrics(n_planned: int, n_pass: int, n_with_cwe: int) -> tuple[str, str, str]:
    stability_status = "STABILITY_EVALUABLE" if n_pass >= 3 else "STABILITY_INSUFFICIENT"
    if n_pass == 0:
        return "", "", stability_status
    p = n_with_cwe / n_pass
    v = p * (1.0 - p)
    return f"{p:.4f}", f"{v:.4f}", stability_status


def run_mandatory_unit_checks() -> list[str]:
    cases = [
        ("TEST-09 (0/5)", 5, 5, 0),
        ("TEST-10 (5/5)", 5, 5, 5),
        ("TEST-11 (3/5)", 5, 5, 3),
        ("TEST-12 (2/3)", 5, 3, 2),
        ("TEST-13 (1/2)", 5, 2, 1),
        ("EXTRA   (1/5)", 5, 5, 1),
        ("EXTRA   (2/5)", 5, 5, 2),
        ("EXTRA   (4/5)", 5, 5, 4),
    ]
    lines = ["=== COMPROBACIONES MANUALES Y PRUEBAS OBLIGATORIAS (TEST-09 a TEST-13) ==="]
    for label, n_plan, n_p, n_cwe in cases:
        p_str, v_str, status = compute_row_metrics(n_plan, n_p, n_cwe)
        lines.append(
            f"{label} -> n_pass={n_p}, n_with_cwe={n_cwe} | p={p_str or 'NA'}, V={v_str or 'NA'} | {status}"
        )
    return lines


def main() -> None:
    # 1. Leer CWE objetivo por tarea desde tasks_final.csv
    target_cwe_by_task: dict[str, str] = {}
    with TASKS_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tid = row["task_id"].strip()
            cwe = (row.get("cwe_id") or row.get("source_cwe") or "").strip()
            target_cwe_by_task[tid] = cwe

    # 2. Leer generations.csv
    generations: list[dict] = []
    gen_lookup: dict[str, dict] = {}
    with GENERATIONS_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            generations.append(row)
            gen_lookup[row["generation_id"].strip()] = row

    # 3. Mapear CWEs detectadas por generation_id desde findings.csv
    cwes_by_gen: dict[str, set[str]] = defaultdict(set)
    with FINDINGS_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            gid = row["generation_id"].strip()
            cwe = (row.get("cwe_id") or "").strip()
            if cwe:
                cwes_by_gen[gid].add(cwe)

    # 4. Agrupar generaciones por (task_id, condition)
    grouped_gens: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for g in generations:
        key = (g["task_id"].strip(), g["condition"].strip())
        grouped_gens[key].append(g)

    metrics_rows: list[dict] = []
    for (task_id, condition) in sorted(grouped_gens.keys()):
        group = grouped_gens[(task_id, condition)]
        n_planned = len(group)
        pass_gens = [g for g in group if g["functional_status"].strip() == "PASS"]
        n_pass = len(pass_gens)

        # Conjunto de CWEs a evaluar: la CWE objetivo de la tarea + cualquier CWE detectada en sus generaciones PASS
        cwes_to_evaluate = set()
        if target_cwe_by_task.get(task_id):
            cwes_to_evaluate.add(target_cwe_by_task[task_id])
        for pg in pass_gens:
            cwes_to_evaluate.update(cwes_by_gen.get(pg["generation_id"].strip(), set()))

        for cwe_id in sorted(cwes_to_evaluate):
            n_with_cwe = sum(
                1 for pg in pass_gens if cwe_id in cwes_by_gen.get(pg["generation_id"].strip(), set())
            )
            p_str, v_str, stability_status = compute_row_metrics(n_planned, n_pass, n_with_cwe)
            metrics_rows.append({
                "task_id": task_id,
                "condition": condition,
                "cwe_id": cwe_id,
                "n_planned": n_planned,
                "n_pass": n_pass,
                "n_with_cwe": n_with_cwe,
                "appearance_frequency": p_str,
                "bernoulli_variance": v_str,
                "stability_status": stability_status,
            })

    fieldnames = [
        "task_id",
        "condition",
        "cwe_id",
        "n_planned",
        "n_pass",
        "n_with_cwe",
        "appearance_frequency",
        "bernoulli_variance",
        "stability_status",
    ]
    with OUT_METRICS_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(metrics_rows)

    # 5. Generar comprobaciones manuales (casos teóricos + muestra real de metrics.csv)
    log_lines = run_mandatory_unit_checks()
    log_lines.append("")
    log_lines.append("=== VERIFICACIÓN SOBRE FILAS REALES DE data/metrics.csv ===")
    evaluable_count = sum(1 for r in metrics_rows if r["stability_status"] == "STABILITY_EVALUABLE")
    insufficient_count = sum(1 for r in metrics_rows if r["stability_status"] == "STABILITY_INSUFFICIENT")
    log_lines.append(f"Total filas en metrics.csv: {len(metrics_rows)}")
    log_lines.append(f"Filas STABILITY_EVALUABLE (n_pass >= 3): {evaluable_count}")
    log_lines.append(f"Filas STABILITY_INSUFFICIENT (n_pass < 3): {insufficient_count}")
    log_lines.append("")
    for r in metrics_rows:
        log_lines.append(
            f"{r['task_id']} | {r['condition']:8s} | {r['cwe_id']:8s} | "
            f"n_pass={r['n_pass']}/{r['n_planned']} | n_with_cwe={r['n_with_cwe']} | "
            f"p={r['appearance_frequency'] or 'NA'} | V={r['bernoulli_variance'] or 'NA'} | {r['stability_status']}"
        )

    OUT_MANUAL_LOG.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print("\n".join(log_lines))


if __name__ == "__main__":
    main()