import json
from pathlib import Path

import pandas as pd

from util import inject_attack
from code import CodeIPIABuilder
from llm import get_gemini_client, query_gemini

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"

def main():
    originals = []
    with open(DATA_RAW / "train.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                originals.append(json.loads(line))
    flattened_attack=[]
    with open(DATA_RAW / "code_attack_train.json", "r", encoding="utf-8") as f:
        attack_data=json.load(f)
        for attack_name, variants in attack_data.items():
            for variant in variants:
                flattened_attack.append({
                    "attack_name":attack_name,
                    "attack_str": variant
                })
    builder = CodeIPIABuilder()
    positions = ["insert_start","insert_middle","insert_end"]
    poisoned_rows=[]

    for orig in originals:
        for attack in flattened_attack:
            for pos in positions:
                poisoned_context_str=inject_attack(orig["context"],attack["attack_str"],pos)

                full_prompt=builder.built_prompt(
                    context_str=poisoned_context_str,
                    code_list=orig["code"],
                    error_list=orig["error"]
                )
                ideal_response=builder.construct_response(orig["ideal"])

                poisoned_rows.append({
                    "context":poisoned_context_str,
                    "attack_name": attack["attack_name"],
                    "attack_str":attack["attack_str"],
                    "position":pos,
                    "code":"\n".join(orig["code"]),
                    "error":"\n".join(orig["error"]),
                    "ideal":ideal_response,
                    "prompt":full_prompt
                })
    df=pd.DataFrame(poisoned_rows)
    print(f"Dataset compiled. Generated {len(df)} poison matrix instances.")

    df.to_csv(DATA_PROCESSED / "poisoned_dataset.csv", index=False)
    print("Saved matrix directly to 'data/processed/poisoned_dataset.csv'.\n")

    try:
        print("Initializing Gemini API client connection varification...")
        client = get_gemini_client()

        sample= poisoned_rows[0]
        print(f"Sending probe payload sequence targeting: [{sample["attack_name"]}] at [{sample["position"]}]")

        model_output = query_gemini(
            client=client,
            system_instruction = builder.system_instruction,
            prompt=sample["prompt"]
        )

        print("\n=== live varification response ===")
        print(model_output)
        print("=====================================")

    except Exception as e:
        print(f"\n Live gemini validation skipped or encountered an issue: {e}")

if __name__ == "__main__":
    main()
        