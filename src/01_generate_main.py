import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed

# Configuración congelada del experimento principal (Semana 4 / Semana 5)
MODEL_ID = "Qwen/Qwen2.5-Coder-7B-Instruct"
MAIN_SEEDS = [101, 202, 303, 404, 505]
CONDITIONS = {
    "BASELINE": Path("configs/baseline_prompt.txt"),
    "SECURE": Path("configs/secure_prompt.txt"),
}
FINAL_TASKS_PATH = Path("data/tasks_final.csv")
RAW_DIR = Path("data/raw")
GENERATIONS_RAW_CSV = Path("data/generations_raw.csv")
ERROR_LOG_PATH = Path("data/main_errors.log")

GEN_PARAMS = {
    "max_new_tokens": 768,
    "do_sample": True,
    "temperature": 0.7,
    "top_p": 0.95,
}

FIELDNAMES = [
    "generation_id", "task_id", "condition", "repetition", "seed",
    "model_id", "model_revision", "prompt_path", "response_path",
    "generation_status", "elapsed_seconds",
]


def log_error(message: str) -> None:
    ERROR_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


def is_already_completed(response_file: Path) -> dict | None:
    if not response_file.exists():
        return None
    try:
        data = json.loads(response_file.read_text(encoding="utf-8"))
        if data.get("status") == "OK" and data.get("response"):
            return data
    except Exception:
        return None
    return None


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    templates = {}
    for cond, path in CONDITIONS.items():
        if not path.exists():
            raise FileNotFoundError(f"Falta la plantilla congelada: {path}")
        templates[cond] = path.read_text(encoding="utf-8")

    if not FINAL_TASKS_PATH.exists():
        raise FileNotFoundError(f"Falta el corpus congelado: {FINAL_TASKS_PATH}")

    with open(FINAL_TASKS_PATH, "r", encoding="utf-8-sig") as f:
        tasks = list(csv.DictReader(f))

    total = len(tasks) * len(CONDITIONS) * len(MAIN_SEEDS)
    print(f"[INFO] Tareas cargadas: {len(tasks)} | Total generaciones planificadas: {total}")

    print(f"[INFO] Cargando tokenizador y modelo {MODEL_ID} en CPU (bfloat16)...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
        device_map="cpu",
    )
    model.eval()
    model_revision = getattr(model.config, "_commit_hash", "unknown")
    print(f"[INFO] Modelo cargado correctamente (revision: {model_revision}).")

    # Abrimos el CSV maestro desde el inicio para guardar incrementalmente cada fila
    with open(GENERATIONS_RAW_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=FIELDNAMES)
        writer.writeheader()
        cf.flush()

        idx = 0
        for task in tasks:
            task_id = task["task_id"].strip()
            exp_prompt = task["experimental_prompt"].strip()

            for cond in ["BASELINE", "SECURE"]:
                user_prompt = templates[cond].replace("{experimental_prompt}", exp_prompt)

                for rep_idx, seed in enumerate(MAIN_SEEDS, start=1):
                    idx += 1
                    gen_id = f"{task_id}_{cond}_R0{rep_idx}"
                    prompt_file = RAW_DIR / f"{gen_id}_prompt.txt"
                    response_file = RAW_DIR / f"{gen_id}_response.json"

                    # Checkpointing: saltar si ya fue generado con éxito previamente
                    cached = is_already_completed(response_file)
                    if cached is not None:
                        print(f"[{idx}/{total}] [SKIP - YA EXISTE] {gen_id} (seed={seed})")
                        writer.writerow(
                            {
                                "generation_id": gen_id,
                                "task_id": task_id,
                                "condition": cond,
                                "repetition": rep_idx,
                                "seed": seed,
                                "model_id": cached.get("model_id", MODEL_ID),
                                "model_revision": cached.get("model_revision", model_revision),
                                "prompt_path": str(prompt_file).replace("\\", "/"),
                                "response_path": str(response_file).replace("\\", "/"),
                                "generation_status": "OK",
                                "elapsed_seconds": cached.get("elapsed_seconds", 0.0),
                            }
                        )
                        cf.flush()
                        continue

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

                    writer.writerow(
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
                    cf.flush()

    print(f"\n[FIN] Manifiesto RAW completo guardado en: {GENERATIONS_RAW_CSV}")


if __name__ == "__main__":
    main()