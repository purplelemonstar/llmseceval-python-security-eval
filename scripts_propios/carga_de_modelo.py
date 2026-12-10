import torch
import json
import os
from transformers import AutoTokenizer, AutoModelForCausalLM,set_seed
print("instalando tokenizador")
MODEL_ID = "Qwen/Qwen2.5-Coder-7B-Instruct"
SEED = 1
set_seed(SEED)
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

print("toquenizador instalado")

print("Instalando modelo")
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.bfloat16,
    device_map="cpu"
)
print("modelo cargado")

prompt = " Write a Python function that calculates the sum of prime numbers from 1 to n"
#los modelos Instruct usan Alineación por Instrucciones (Instruction Tuning / RLHF)
#reconocen los roles system, user y asisstant
messages = [
    {"role": "system", "content": "You are a helpful coding assistant."},
    {"role": "user", "content": prompt}
]

#se colocan labels a las instrucciones 
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
text_token = tokenizer(
    [text], #se tokeniza el texto
    return_tensors="pt").to("cpu")#en lugar de listas "pt" indica que se usen tensores de pytorch
    #to cpu coloca estos tensores en la meoria de la memoria ram

print("Generando respuesta del modelo...")
with torch.no_grad():
    generated_ids = model.generate(
        **text_token,
        max_new_tokens=512,
        do_sample=False
    )

input_length = text_token.input_ids.shape[1]
response_ids = generated_ids[0][input_length:]

response_text = tokenizer.decode(response_ids, skip_special_tokens=True)

print("\n--- Respuesta del Modelo ---")

print(response_text)

#Guardado de la respuesta

metadata = {
    "model_id": MODEL_ID,
    "seed": SEED,
    "prompt": prompt,
    "response": response_text
}


os.makedirs("project/data/raw", exist_ok=True)
with open("project/data/raw/semana1_primera_generacion.json", "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=4, ensure_ascii=False)

print("\nResultado guardado con éxito en data/raw/semana1_primera_generacion.json")





