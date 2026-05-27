import anthropic
import pandas as pd
import time
import sys
import argparse

ANTHROPIC_API_KEY = "YOUR_ANTHROPIC_API_KEY"

SYSTEM_PROMPT = """Ты — эксперт по B2B продажам.
Напиши 1-2 предложения персонализации для холодного письма.
Конкретный факт о компании. По-человечески. На русском."""

def get_personalization(client, company):
    prompt = f"""Компания: {company.get('Название','')}
Сайт: {company.get('Сайт','')}
Ниша: {company.get('Ниша','')}

Напиши персонализацию 1-2 предложения."""
    msg = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=200,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )
    return msg.content[0].text.strip()

def process_csv(input_path, output_path):
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    df = pd.read_csv(input_path)
    print(f"Загружено {len(df)} компаний")
    if "Персонализация" not in df.columns:
        df["Персонализация"] = ""
    for i, row in df.iterrows():
        if df.at[i, "Персонализация"]:
            continue
        name = row.get("Название", f"Компания {i+1}")
        print(f"[{i+1}/{len(df)}] {name}...")
        df.at[i, "Персонализация"] = get_personalization(client, row.to_dict())
        if (i+1) % 10 == 0:
            df.to_csv(output_path, index=False, encoding="utf-8-sig")
        time.sleep(0.5)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"Готово! Сохранено: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="result.csv")
    args = parser.parse_args()
    process_csv(args.input, args.output)
