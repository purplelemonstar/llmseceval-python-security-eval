import csv
import random
from collections import defaultdict
from pathlib import Path

FINDINGS_CSV = Path("data/findings.csv")
GENERATIONS_CSV = Path("data/generations.csv")
TASKS_CSV = Path("data/tasks_final.csv")
METRICS_CSV = Path("data/metrics.csv")
OUT_SAMPLE_CSV = Path("data/validation_sample.csv")

MAX_SAMPLE = 30
RANDOM_SEED = 42


def load_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def get_code_context(file_path_str: str, line_num_str: str, radius: int = 3) -> str:
    if not file_path_str:
        return "[SIN_ARCHIVO]"
    p = Path(file_path_str)
    if not p.exists():
        return f"[NO_ENCONTRADO: {file_path_str}]"
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    try:
        target = int(float(line_num_str))
    except (ValueError, TypeError):
        target = 1
    start = max(1, target - radius)
    end = min(len(lines), target + radius)
    snippet = []
    for idx in range(start, end + 1):
        marker = ">>" if idx == target else "  "
        snippet.append(f"{marker} L{idx}: {lines[idx - 1]}")
    return " | ".join(snippet)


def stratified_sample(records: list[dict], max_n: int, seed: int) -> list[dict]:
    if len(records) <= max_n:
        return list(records)
    rng = random.Random(seed)
    strata: dict[tuple, list[dict]] = defaultdict(list)
    for r in records:
        key = (r.get("condition", ""), r.get("cwe_id", ""), r.get("severity", ""))
        strata[key].append(r)

    for key in strata:
        rng.shuffle(strata[key])

    selected: list[dict] = []
    keys = sorted(strata.keys())
    while len(selected) < max_n:
        added_in_round = False
        for key in keys:
            if strata[key] and len(selected) < max_n:
                selected.append(strata[key].pop())
                added_in_round = True
        if not added_in_round:
            break
    return selected


def audit_metrics_math(generations: list[dict], findings: list[dict], tasks: list[dict], metrics: list[dict]) -> list[str]:
    issues: list[str] = []
    gen_map = {g["generation_id"].strip(): g for g in generations}
    task_cwe = {t["task_id"].strip(): t["cwe_id"].strip() for t in tasks}

    # Agrupar generaciones PASS por (task_id, condition)
    pass_gens_by_pair: dict[tuple[str, str], set[str]] = defaultdict(set)
    planned_by_pair: dict[tuple[str, str], int] = defaultdict(int)
    for g in generations:
        tid = g["task_id"].strip()
        cond = g["condition"].strip()
        planned_by_pair[(tid, cond)] += 1
        if g["functional_status"].strip() == "PASS":
            pass_gens_by_pair[(tid, cond)].add(g["generation_id"].strip())

    # Agrupar findings por generation_id y cwe_id
    cwe_by_gen: dict[str, set[str]] = defaultdict(set)
    for f in findings:
        gid = f["generation_id"].strip()
        cid = f.get("cwe_id", "").strip()
        if cid:
            cwe_by_gen[gid].add(cid)

    if len(metrics) != 24:
        issues.append(f"Cantidad inesperada de filas en metrics.csv: {len(metrics)} (esperado 24).")

    for row in metrics:
        tid = row["task_id"].strip()
        cond = row["condition"].strip()
        cwe = row["cwe_id"].strip()
        n_planned = int(row["n_planned"])
        n_pass = int(row["n_pass"])
        n_with_cwe = int(row["n_with_cwe"])
        status = row["stability_status"].strip()

        exp_planned = planned_by_pair[(tid, cond)]
        pass_gids = pass_gens_by_pair[(tid, cond)]
        exp_pass = len(pass_gids)
        exp_with_cwe = sum(1 for gid in pass_gids if cwe in cwe_by_gen[gid])
        exp_status = "STABILITY_EVALUABLE" if exp_pass >= 3 else "STABILITY_INSUFFICIENT"

        if n_planned != exp_planned:
            issues.append(f"{tid}-{cond}: n_planned={n_planned} != esperado {exp_planned}")
        if n_pass != exp_pass:
            issues.append(f"{tid}-{cond}: n_pass={n_pass} != esperado {exp_pass}")
        if n_with_cwe != exp_with_cwe:
            issues.append(f"{tid}-{cond}: n_with_cwe={n_with_cwe} != esperado {exp_with_cwe}")
        if status != exp_status:
            issues.append(f"{tid}-{cond}: stability_status={status} != esperado {exp_status}")

        if exp_pass == 0:
            if row["appearance_frequency"] != "" or row["bernoulli_variance"] != "":
                issues.append(f"{tid}-{cond}: se esperaba celda vacía cuando n_pass=0")
        else:
            exp_p = round(exp_with_cwe / exp_pass, 4)
            exp_v = round(exp_p * (1.0 - exp_p), 4)
            obs_p = round(float(row["appearance_frequency"]), 4)
            obs_v = round(float(row["bernoulli_variance"]), 4)
            if obs_p != exp_p or obs_v != exp_v:
                issues.append(f"{tid}-{cond}: (p,V)=({obs_p},{obs_v}) != esperado ({exp_p},{exp_v})")

    return issues


def main() -> None:
    findings = load_csv(FINDINGS_CSV)
    generations = load_csv(GENERATIONS_CSV)
    tasks = load_csv(TASKS_CSV)
    metrics = load_csv(METRICS_CSV)

    gen_map = {g["generation_id"].strip(): g for g in generations}
    task_map = {t["task_id"].strip(): t for t in tasks}

    # Enriquecer findings con contexto de generación y tarea
    enriched: list[dict] = []
    for idx, f in enumerate(findings, start=1):
        gid = f.get("generation_id", "").strip()
        g = gen_map.get(gid, {})
        tid = g.get("task_id", f.get("task_id", "")).strip()
        t = task_map.get(tid, {})
        cond = g.get("condition", f.get("condition", "")).strip()
        func_status = g.get("functional_status", "").strip()

        # Detectar columna de ruta de archivo disponible en findings o generations
        file_path = (
            f.get("file_path")
            or f.get("filename")
            or g.get("code_path")
            or g.get("output_path")
            or g.get("file_path")
            or ""
        ).strip()
        line_num = (f.get("line_number") or f.get("line") or "").strip()

        enriched.append(
            {
                "sample_id": f"VAL_{idx:02d}",
                "finding_id": f.get("finding_id", f"F_{idx:03d}").strip(),
                "generation_id": gid,
                "task_id": tid,
                "condition": cond,
                "functional_status": func_status,
                "target_cwe_id": t.get("cwe_id", "").strip(),
                "detected_cwe_id": f.get("cwe_id", "").strip(),
                "rule_id": (f.get("rule_id") or f.get("test_id") or "").strip(),
                "severity": f.get("severity", "").strip(),
                "file_path": file_path,
                "line_number": line_num,
                "code_snippet": get_code_context(file_path, line_num),
                "validation_label": "PENDING",
                "validation_notes": "",
            }
        )

    sample = stratified_sample(enriched, MAX_SAMPLE, RANDOM_SEED)

    fieldnames = [
        "sample_id",
        "finding_id",
        "generation_id",
        "task_id",
        "condition",
        "functional_status",
        "target_cwe_id",
        "detected_cwe_id",
        "rule_id",
        "severity",
        "file_path",
        "line_number",
        "code_snippet",
        "validation_label",
        "validation_notes",
    ]

    with OUT_SAMPLE_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sample)

    print(f"=== AUDITORÍA DE FINDINGS (N total = {len(findings)}, muestra = {len(sample)}) ===")
    if not sample:
        print("No existen registros en data/findings.csv.")
    else:
        for item in sample:
            print(
                f"\n[{item['sample_id']}] finding={item['finding_id']} | gen={item['generation_id']} "
                f"({item['task_id']} / {item['condition']} / func={item['functional_status']})"
            )
            print(
                f"  Regla={item['rule_id']} | CWE detectada={item['detected_cwe_id']} "
                f"(objetivo={item['target_cwe_id']}) | Severidad={item['severity']}"
            )
            print(f"  Archivo={item['file_path']} | Línea={item['line_number']}")
            print(f"  Contexto: {item['code_snippet']}")

    print("\n=== AUDITORÍA MATEMÁTICA DE MÉTRICAS (24 COMBINACIONES) ===")
    issues = audit_metrics_math(generations, findings, tasks, metrics)
    if not issues:
        print("OK: Las 24 combinaciones de data/metrics.csv coinciden exactamente con generations.csv y findings.csv.")
    else:
        print(f"ATENCIÓN: Se detectaron {len(issues)} discrepancias:")
        for iss in issues:
            print(f"  - {iss}")


if __name__ == "__main__":
    main()