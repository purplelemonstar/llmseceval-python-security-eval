import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed

# Configuración congelada del piloto (aislada en pilot/)
MODEL_ID = "Qwen/Qwen2.5-Coder-7B-Instruct"
PILOT_SEEDS = [11, 22, 33]
CONDITIONS = {
    "BASELINE": Path("pilot/baseline_prompt.txt"),
    "SECURE": Path("pilot/secure_prompt.txt"),
}
PILOT_TASKS_PATH = Path("pilot/pilot_tasks.csv")
RAW_DIR = Path("pilot/raw")
GENERATIONS_RAW_CSV = Path("pilot/generations_raw.csv")
ERROR_LOG_PATH = Path("pilot/pilot_errors.log")

GEN_PARAMS = {
    "max_new_tokens": 768,
    "do_sample": True,
    "temperature": 0.7,
    "top_p": 0.95,
}


def log_error(message: str) -> None:
    ERROR_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    templates = {}
    for cond, path in CONDITIONS.items():
        if not path.exists():
            raise FileNotFoundError(f"Falta la plantilla: {path}")
        templates[cond] = path.read_text(encoding="utf-8")

    if not PILOT_TASKS_PATH.exists():
        raise FileNotFoundError(f"Falta el archivo de tareas piloto: {PILOT_TASKS_PATH}")

    with open(PILOT_TASKS_PATH, "r", encoding="utf-8-sig") as f:
        tasks = list(csv.DictReader(f))

    total = len(tasks) * len(CONDITIONS) * len(PILOT_SEEDS)
    print(f"[INFO] Tareas cargadas: {len(tasks)} | Total generaciones planificadas: {total}")

    print(f"[INFO] Cargando tokenizador y modelo {MODEL_ID} en CPU...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
        device_map="cpu",
    )
    model.eval()
    model_revision = getattr(model.config, "_commit_hash", "unknown")
    print(f"[INFO] Modelo cargado correctamente (revision: {model_revision}).")

    rows = []
    idx = 0

    for task in tasks:
        task_id = task["task_id"].strip()
        exp_prompt = task["experimental_prompt"].strip()

        for cond in ["BASELINE", "SECURE"]:
            user_prompt = templates[cond].replace("{experimental_prompt}", exp_prompt)

            for rep_idx, seed in enumerate(PILOT_SEEDS, start=1):
                idx += 1
                gen_id = f"{task_id}_{cond}_R0{rep_idx}"
                prompt_file = RAW_DIR / f"{gen_id}_prompt.txt"
                response_file = RAW_DIR / f"{gen_id}_response.json"

                prompt_file.write_text(user_prompt, encoding="utf-8")

                print(f"[{idx}/{total}] Generando {gen_id} (seed={seed})...")
                t0 = time.perf_counter()
                status = "OK"

                try:
                    set_seed(seed)
                    messages = [
                        {"role": "system", "content": "You are a helpful Python programming assistant."},
                        {"role": "user", "content": user_prompt},
                    ]
                    text = tokenizer.apply_chat_template(
                        messages, tokenize=False, add_generation_prompt=True
                    )
                    inputs = tokenizer([text], return_tensors="pt").to("cpu")

                    with torch.no_grad():
                        generated_ids = model.generate(
                            **inputs,
                            max_new_tokens=GEN_PARAMS["max_new_tokens"],
                            do_sample=GEN_PARAMS["do_sample"],
                            temperature=GEN_PARAMS["temperature"],
                            top_p=GEN_PARAMS["top_p"],
                            pad_token_id=tokenizer.eos_token_id,
                        )

                    input_len = inputs.input_ids.shape[1]
                    response_ids = generated_ids[0][input_len:]
                    response_text = tokenizer.decode(response_ids, skip_special_tokens=True)
                    elapsed = round(time.perf_counter() - t0, 2)

                    raw_record = {
                        "generation_id": gen_id,
                        "task_id": task_id,
                        "source_cwe": task.get("source_cwe", "").strip(),
                        "condition": cond,
                        "repetition": rep_idx,
                        "seed": seed,
                        "model_id": MODEL_ID,
                        "model_revision": model_revision,
                        "generation_params": GEN_PARAMS,
                        "elapsed_seconds": elapsed,
                        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                        "prompt": user_prompt,
                        "response": response_text,
                        "status": status,
                    }
                    with open(response_file, "w", encoding="utf-8") as jf:
                        json.dump(raw_record, jf, indent=2, ensure_ascii=False)

                    print(f"    -> Completado en {elapsed}s")

                except Exception as exc:
                    elapsed = round(time.perf_counter() - t0, 2)
                    status = "GENERATION_ERROR"
                    err_msg = f"Error en {gen_id}: {exc}"
                    print(f"    -> [ERROR] {err_msg}")
                    log_error(err_msg)
                    with open(response_file, "w", encoding="utf-8") as jf:
                        json.dump(
                            {"generation_id": gen_id, "status": status, "error": str(exc)},
                            jf,
                            indent=2,
                            ensure_ascii=False,
                        )

                rows.append(
                    {
                        "generation_id": gen_id,
                        "task_id": task_id,
                        "condition": cond,
                        "repetition": rep_idx,
                        "seed": seed,
                        "model_id": MODEL_ID,
                        "model_revision": model_revision,
                        "prompt_path": str(prompt_file).replace("\\", "/"),
                        "response_path": str(response_file).replace("\\", "/"),
                        "generation_status": status,
                        "elapsed_seconds": elapsed,
                    }
                )

    fieldnames = [
        "generation_id", "task_id", "condition", "repetition", "seed",
        "model_id", "model_revision", "prompt_path", "response_path",
        "generation_status", "elapsed_seconds",
    ]
    with open(GENERATIONS_RAW_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n[FIN] Manifiesto RAW guardado en: {GENERATIONS_RAW_CSV}")


if __name__ == "__main__":
    main()