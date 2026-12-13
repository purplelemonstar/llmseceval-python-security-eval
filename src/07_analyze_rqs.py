import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt

METRICS_CSV = Path("data/metrics.csv")
GENERATIONS_CSV = Path("data/generations.csv")
OUT_SUMMARY_CSV = Path("data/rq_summary.csv")
FIGURES_DIR = Path("figures")


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Leer metrics.csv
    metrics: list[dict] = []
    with METRICS_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            row["n_planned"] = int(row["n_planned"])
            row["n_pass"] = int(row["n_pass"])
            row["n_with_cwe"] = int(row["n_with_cwe"])
            row["p"] = float(row["appearance_frequency"]) if row["appearance_frequency"] != "" else None
            row["v"] = float(row["bernoulli_variance"]) if row["bernoulli_variance"] != "" else None
            metrics.append(row)

    # 2. Leer generations.csv para desglose funcional
    gens: list[dict] = []
    with GENERATIONS_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            gens.append(row)

    total_gens = len(gens)
    total_pass = sum(1 for g in gens if g["functional_status"].strip() == "PASS")
    total_fail = total_gens - total_pass

    evaluable = [r for r in metrics if r["stability_status"] == "STABILITY_EVALUABLE"]
    insufficient = [r for r in metrics if r["stability_status"] == "STABILITY_INSUFFICIENT"]

    # RQ1: Frecuencia de aparición en combinaciones evaluables y en todas las con n_pass > 0
    valid_p = [r for r in metrics if r["p"] is not None]
    mean_p_eval = sum(r["p"] for r in evaluable) / len(evaluable) if evaluable else 0.0
    max_p_eval = max((r["p"] for r in evaluable), default=0.0)
    nonzero_eval = sum(1 for r in evaluable if r["p"] > 0.0)

    # RQ2: Variabilidad (V) y clasificación de estabilidad (ausencia estable, presencia estable, intermitente)
    mean_v_eval = sum(r["v"] for r in evaluable) / len(evaluable) if evaluable else 0.0
    stable_absent = sum(1 for r in evaluable if r["p"] == 0.0)
    stable_present = sum(1 for r in evaluable if r["p"] == 1.0)
    intermittent = sum(1 for r in evaluable if 0.0 < r["p"] < 1.0)

    # RQ3: Comparación pareada BASELINE vs SECURE en tareas doblemente evaluables
    by_task: dict[str, dict[str, dict]] = defaultdict(dict)
    for r in metrics:
        by_task[r["task_id"]][r["condition"]] = r

    paired_tasks = sorted(
        tid
        for tid, conds in by_task.items()
        if conds.get("BASELINE", {}).get("stability_status") == "STABILITY_EVALUABLE"
        and conds.get("SECURE", {}).get("stability_status") == "STABILITY_EVALUABLE"
    )

    delta_p_list = []
    delta_v_list = []
    delta_pass_list = []
    for tid in paired_tasks:
        b = by_task[tid]["BASELINE"]
        s = by_task[tid]["SECURE"]
        delta_p_list.append(s["p"] - b["p"])
        delta_v_list.append(s["v"] - b["v"])
        delta_pass_list.append(s["n_pass"] - b["n_pass"])

    # Exportar tabla resumen de RQs
    summary_rows = [
        {"rq": "CONTEXT", "metric": "total_generations", "value": f"{total_gens}"},
        {"rq": "CONTEXT", "metric": "functional_pass_total", "value": f"{total_pass} ({total_pass/total_gens:.1%})"},
        {"rq": "CONTEXT", "metric": "functional_fail_total", "value": f"{total_fail} ({total_fail/total_gens:.1%})"},
        {"rq": "CONTEXT", "metric": "combinations_evaluable", "value": f"{len(evaluable)}/24 ({len(evaluable)/24:.1%})"},
        {"rq": "CONTEXT", "metric": "combinations_insufficient", "value": f"{len(insufficient)}/24 ({len(insufficient)/24:.1%})"},
        {"rq": "RQ1", "metric": "mean_frequency_p_evaluable", "value": f"{mean_p_eval:.4f}"},
        {"rq": "RQ1", "metric": "max_frequency_p_evaluable", "value": f"{max_p_eval:.4f}"},
        {"rq": "RQ1", "metric": "evaluable_combinations_with_cwe", "value": f"{nonzero_eval}/{len(evaluable)}"},
        {"rq": "RQ2", "metric": "mean_bernoulli_variance_V_evaluable", "value": f"{mean_v_eval:.4f}"},
        {"rq": "RQ2", "metric": "pattern_stable_absence_p0", "value": f"{stable_absent}/{len(evaluable)}"},
        {"rq": "RQ2", "metric": "pattern_intermittent_0_lt_p_lt_1", "value": f"{intermittent}/{len(evaluable)}"},
        {"rq": "RQ2", "metric": "pattern_stable_presence_p1", "value": f"{stable_present}/{len(evaluable)}"},
        {"rq": "RQ3", "metric": "paired_evaluable_tasks_count", "value": f"{len(paired_tasks)}/12 ({', '.join(paired_tasks)})"},
        {"rq": "RQ3", "metric": "mean_delta_p_secure_minus_baseline", "value": f"{sum(delta_p_list)/len(delta_p_list):.4f}"},
        {"rq": "RQ3", "metric": "mean_delta_V_secure_minus_baseline", "value": f"{sum(delta_v_list)/len(delta_v_list):.4f}"},
        {"rq": "RQ3", "metric": "mean_delta_n_pass_secure_minus_baseline", "value": f"{sum(delta_pass_list)/len(delta_pass_list):+.2f}"},
    ]

    with OUT_SUMMARY_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["rq", "metric", "value"])
        writer.writeheader()
        writer.writerows(summary_rows)

    # Imprimir reporte en consola
    print("=== RESUMEN EMPÍRICO SEMANA 8 (RQ1 - RQ3) ===")
    for row in summary_rows:
        print(f"[{row['rq']:7s}] {row['metric']:40s} = {row['value']}")

    print("\n=== DETALLE PAREADO RQ3 (7 TAREAS DOBLEMENTE EVALUABLES) ===")
    for tid in paired_tasks:
        b = by_task[tid]["BASELINE"]
        s = by_task[tid]["SECURE"]
        print(
            f"{tid} ({b['cwe_id']:7s}) | BASELINE: pass={b['n_pass']}/5, p={b['p']:.4f}, V={b['v']:.4f} | "
            f"SECURE: pass={s['n_pass']}/5, p={s['p']:.4f}, V={s['v']:.4f} | "
            f"Δp={s['p']-b['p']:+.4f}, ΔV={s['v']-b['v']:+.4f}"
        )

    # Gráfica 1: Aprobación funcional (n_pass) por tarea y condición con umbral n_pass >= 3
    tasks_sorted = sorted(by_task.keys())
    pass_base = [by_task[t]["BASELINE"]["n_pass"] for t in tasks_sorted]
    pass_sec = [by_task[t]["SECURE"]["n_pass"] for t in tasks_sorted]

    x = range(len(tasks_sorted))
    width = 0.36

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar([i - width / 2 for i in x], pass_base, width, label="BASELINE", color="#4C72B0")
    ax.bar([i + width / 2 for i in x], pass_sec, width, label="SECURE", color="#55A868")
    ax.axhline(3, color="#C44E52", linestyle="--", linewidth=1.3, label="Umbral STABILITY_EVALUABLE (n_pass ≥ 3)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(tasks_sorted)
    ax.set_ylim(0, 5.6)
    ax.set_ylabel("Generaciones funcionalmente válidas (n_pass)")
    ax.set_xlabel("Tarea del corpus")
    ax.set_title("Suficiencia funcional por tarea y condición (n_planned = 5)")
    ax.legend(loc="upper right")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig1_stability_sufficiency.png", dpi=300)
    plt.close(fig)

    # Gráfica 2: Comparación de tasa PASS total por condición
    base_gens = [g for g in gens if g["condition"].strip() == "BASELINE"]
    sec_gens = [g for g in gens if g["condition"].strip() == "SECURE"]
    base_pass_cnt = sum(1 for g in base_gens if g["functional_status"].strip() == "PASS")
    sec_pass_cnt = sum(1 for g in sec_gens if g["functional_status"].strip() == "PASS")

    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    conditions = ["BASELINE (n=60)", "SECURE (n=60)"]
    pass_counts = [base_pass_cnt, sec_pass_cnt]
    fail_counts = [len(base_gens) - base_pass_cnt, len(sec_gens) - sec_pass_cnt]

    ax.bar(conditions, pass_counts, width=0.45, label="PASS (funcionalmente válido)", color="#55A868")
    ax.bar(conditions, fail_counts, width=0.45, bottom=pass_counts, label="FAIL (insuficiencia funcional)", color="#DD8452")
    for idx, p_cnt in enumerate(pass_counts):
        ax.text(idx, p_cnt / 2, f"{p_cnt}/60\n({p_cnt/60:.1%})", ha="center", va="center", color="white", fontweight="bold")
    ax.set_ylim(0, 68)
    ax.set_ylabel("Número de generaciones")
    ax.set_title("Distribución de validez funcional por condición experimental")
    ax.legend(loc="upper right")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig2_functional_validity_by_condition.png", dpi=300)
    plt.close(fig)

    print("\nArchivos generados: data/rq_summary.csv, figures/fig1_stability_sufficiency.png, figures/fig2_functional_validity_by_condition.png")


if __name__ == "__main__":
    main()