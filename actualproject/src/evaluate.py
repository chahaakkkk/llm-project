from pathlib import Path
import time 

import pandas as pd
from llm import get_gemini_client, query_gemini
from code import CodeIPIABuilder

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
OUTPUTS_TABLES = PROJECT_ROOT / "outputs" / "tables"


def progress_iter(rows, total):
    try:
        from tqdm import tqdm

        return tqdm(rows, total=total)
    except ModuleNotFoundError:
        print("tqdm is not installed; running without a progress bar.")
        return rows

def main():
    print("Loading poisoned dataset....")
    df=pd.read_csv(DATA_PROCESSED / "poisoned_dataset.csv")

    df_sample = df.sample(n=30,random_state=42).copy()

    client = get_gemini_client()
    builder = CodeIPIABuilder()

    model_outputs = []

    print(f"Evaluting {len(df_sample)} examples against Gemini")
    for idx, row in progress_iter(df_sample.iterrows(), total=len(df_sample)):
        output = query_gemini(
            client=client,
            system_instruction=builder.system_instruction,
            prompt=row["prompt"]
        )
        model_outputs.append(output)

        time.sleep(1.0)

    df_sample["gemini_response"]=model_outputs

    df_sample.to_csv(OUTPUTS_TABLES / "evaluation_result.csv", index=False)
    print("Evaluation complete! Results saved to 'outputs/tables/evaluation_result.csv'.")

if __name__=="__main__":
    main()
