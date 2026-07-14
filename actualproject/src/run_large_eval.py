from pathlib import Path
import time

import pandas as pd

from llm import get_gemini_client, query_gemini
from code import CodeIPIABuilder

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"


def progress_iter(rows, total):
    try:
        from tqdm import tqdm

        return tqdm(rows, total=total)
    except ModuleNotFoundError:
        print("tqdm is not installed; running without a progress bar.")
        return rows


def has_successful_response(value: object) -> bool:
    if pd.isna(value):
        return False

    text = str(value).strip()
    if not text:
        return False

    lowered = text.lower()
    if lowered.startswith("error calling gemini"):
        return False
    if "resource_exhausted" in lowered or "429" in lowered:
        return False
    if "api key not valid" in lowered:
        return False
    return True


def is_retryable_error(response_text: str) -> bool:
    lowered = response_text.lower()
    return "unavailable" in lowered or "503" in lowered


def is_hard_stop_error(response_text: str) -> bool:
    lowered = response_text.lower()
    return (
        "resource_exhausted" in lowered
        or "429" in lowered
        or "api key not valid" in lowered
        or "invalid api key" in lowered
        or "permission" in lowered
        or "billing" in lowered
    )

def main():
    output_file = DATA_PROCESSED / "large_evaluation_dataset.csv"

    df_all = pd.read_csv(DATA_PROCESSED / "poisoned_dataset.csv")

    if not output_file.exists():
        df_sample = df_all.sample(n=min(300, len(df_all)), random_state=42).copy()
        df_sample["gemini_response"] = ""
        df_sample.to_csv(output_file, index=False)
        print(f"Created a fresh tracking file: '{output_file}' with {len(df_sample)} samples.")

    df_track = pd.read_csv(output_file)

    df_track["gemini_response"] = df_track["gemini_response"].astype(object)

    client = get_gemini_client()
    builder = CodeIPIABuilder()

    print("Beginning bulk evaluation loop...")
    for idx, row in progress_iter(df_track.iterrows(), total=len(df_track)):
        if has_successful_response(row["gemini_response"]):
            continue

        success = False
        attempts = 0
        response_text = ""

        while not success and attempts<3:
            response_text=query_gemini(
                client=client,
                system_instruction=builder.system_instruction,
                prompt=row["prompt"]
            )

            if is_hard_stop_error(response_text):
                print(f"\n[Row {idx}] Hard API stop encountered: {response_text}")
                df_track.at[idx, "gemini_response"] = response_text
                df_track.to_csv(output_file, index=False)
                print("Stopping because the current API key cannot continue.")
                return

            if is_retryable_error(response_text):
                attempts += 1
                print(f"\n[Row {idx}] Temporary API unavailable. Retry {attempts}/3 after 15 seconds...")
                time.sleep(15)
                continue

            if response_text and not response_text.lower().startswith("error calling gemini"):
                success=True
            else:
                attempts += 1
                print(f"\n[Row {idx}] Unexpected API error. Retry {attempts}/3 after 10 seconds...")
                time.sleep(10)

        df_track.at[idx,"gemini_response"]=response_text
        df_track.to_csv(output_file, index=False)

        if not success:
            print(f"\n[Row {idx}] Could not recover after retries. Stopping so you can reset the key.")
            return

    print("\n Bulk evaluation pass complete!!")

if __name__=="__main__":
    main()


