import ast
import csv
import json
import re
from pathlib import Path

GENERATIONS_RAW_CSV = Path("pilot/generations_raw.csv")
CODE_OUT_DIR = Path("pilot/extracted_code")
EXTRACTION_CSV = Path("pilot/pilot_extraction.csv")

CODE_BLOCK_RE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_python_block(response_text: str) -> tuple[str, str]:
    if not response_text or not response_text.strip():
        return "NO_CODE", ""

    matches = CODE_BLOCK_RE.findall(response_text)
    if matches:
        best_block = max(matches, key=len).strip()
        if best_block:
            return "CODE_EXTRACTED", best_block + "\n"
        return "NO_CODE", ""

    stripped = response_text.strip()
    if stripped.startswith(("def ", "import ", "from ")):
        try:
            ast.parse(stripped)
            return "CODE_EXTRACTED", stripped + "\n"
        except SyntaxError:
            pass

    return "NO_CODE", ""


def check_syntax(code_text: str, extraction_status: str) -> str:
    if extraction_status != "CODE_EXTRACTED":
        return "NOT_EVALUATED"
    try:
        ast.parse(code_text)
        return "SYNTAX_PASS"
    except SyntaxError:
        return "SYNTAX_FAIL"


def main() -> None:
    CODE_OUT_DIR.mkdir(parents=True, exist_ok=True)

    if not GENERATIONS_RAW_CSV.exists():
        raise FileNotFoundError(f"No existe {GENERATIONS_RAW_CSV}. Ejecuta primero 01_generate.py.")

    with open(GENERATIONS_RAW_CSV, "r", encoding="utf-8") as f:
        raw_rows = list(csv.DictReader(f))

    out_rows = []
    extracted_count = 0
    syntax_pass_count = 0

    for row in raw_rows:
        gen_id = row["generation_id"]
        resp_path = Path(row["response_path"])
        code_file = CODE_OUT_DIR / f"{gen_id}.py"

        try:
            data = json.loads(resp_path.read_text(encoding="utf-8"))
            if data.get("status") != "OK":
                ext_status = "EXTRACTION_ERROR"
                code_text = ""
            else:
                ext_status, code_text = extract_python_block(data.get("response", ""))
        except Exception:
            ext_status = "EXTRACTION_ERROR"
            code_text = ""

        syn_status = check_syntax(code_text, ext_status)

        if ext_status == "CODE_EXTRACTED":
            extracted_count += 1
            code_file.write_text(code_text, encoding="utf-8")
            code_path_str = str(code_file).replace("\\", "/")
        else:
            code_path_str = ""

        if syn_status == "SYNTAX_PASS":
            syntax_pass_count += 1

        out_rows.append(
            {
                **row,
                "code_path": code_path_str,
                "extraction_status": ext_status,
                "syntax_status": syn_status,
            }
        )

    fieldnames = list(raw_rows[0].keys()) + ["code_path", "extraction_status", "syntax_status"]
    with open(EXTRACTION_CSV, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)

    total = len(out_rows)
    print("[RESUMEN PILOTO - EXTRACCIÓN Y SINTAXIS]")
    print(f"  Total respuestas : {total}")
    print(f"  CODE_EXTRACTED   : {extracted_count}/{total} (Regla operativa GO >= 20/24)")
    print(f"  SYNTAX_PASS      : {syntax_pass_count}/{total}")
    print(f"[FIN] Guardado en: {EXTRACTION_CSV}")


if __name__ == "__main__":
    main()