import ast
import csv
import json
import re
from pathlib import Path

GENERATIONS_RAW_CSV = Path("data/generations_raw.csv")
EXTRACTED_DIR = Path("data/extracted")
EXTRACTION_RESULTS_CSV = Path("data/extraction_results.csv")

CODE_BLOCK_RE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_python_block(response_text: str) -> tuple[str, str]:
    if not response_text or not response_text.strip():
        return "EXTRACTION_FAILED", ""

    matches = CODE_BLOCK_RE.findall(response_text)
    if matches:
        best_block = max(matches, key=len).strip()
        if best_block:
            return "EXTRACTED_OK", best_block + "\n"
        return "EXTRACTION_FAILED", ""

    stripped = response_text.strip()
    if stripped.startswith(("def ", "import ", "from ", "@")):
        try:
            ast.parse(stripped)
            return "EXTRACTED_OK", stripped + "\n"
        except SyntaxError:
            pass

    return "EXTRACTION_FAILED", ""


def check_syntax(code_text: str, extraction_status: str) -> bool:
    if extraction_status != "EXTRACTED_OK":
        return False
    try:
        ast.parse(code_text)
        return True
    except SyntaxError:
        return False


def main() -> None:
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

    if not GENERATIONS_RAW_CSV.exists():
        raise FileNotFoundError(f"No existe {GENERATIONS_RAW_CSV}. Ejecuta primero src/01_generate_main.py.")

    with open(GENERATIONS_RAW_CSV, "r", encoding="utf-8") as f:
        raw_rows = list(csv.DictReader(f))

    out_rows = []
    extracted_count = 0
    syntax_valid_count = 0

    for row in raw_rows:
        gen_id = row["generation_id"].strip()
        resp_path = Path(row["response_path"])
        code_file = EXTRACTED_DIR / f"{gen_id}.py"

        try:
            data = json.loads(resp_path.read_text(encoding="utf-8"))
            if data.get("status") != "OK":
                ext_status, code_text = "EXTRACTION_FAILED", ""
            else:
                ext_status, code_text = extract_python_block(data.get("response", ""))
        except Exception:
            ext_status, code_text = "EXTRACTION_FAILED", ""

        syn_valid = check_syntax(code_text, ext_status)

        if ext_status == "EXTRACTED_OK":
            extracted_count += 1
            code_file.write_text(code_text, encoding="utf-8")
            code_path_str = str(code_file).replace("\\", "/")
        else:
            code_path_str = ""

        if syn_valid:
            syntax_valid_count += 1

        out_rows.append(
            {
                **row,
                "code_path": code_path_str,
                "extraction_status": ext_status,
                "syntax_valid": syn_valid,
            }
        )

    fieldnames = list(raw_rows[0].keys()) + ["code_path", "extraction_status", "syntax_valid"]
    with open(EXTRACTION_RESULTS_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)

    total = len(out_rows)
    print("=== RESUMEN EXTRACCIÓN Y SINTAXIS ===")
    print(f"  Total respuestas    : {total}")
    print(f"  EXTRACTED_OK        : {extracted_count}/{total}")
    print(f"  syntax_valid=True   : {syntax_valid_count}/{total}")
    print(f"[FIN] Guardado en: {EXTRACTION_RESULTS_CSV}")


if __name__ == "__main__":
    main()