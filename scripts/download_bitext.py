"""Download the Bitext customer-support intent dataset from HuggingFace.

Saves the raw data to data/raw/bitext.csv and prints the category/intent
value counts so you can reconcile config/intents.yaml against what's
actually in the dataset.
"""

from __future__ import annotations

from datasets import load_dataset

from acme_support.config import DATA_DIR


def main() -> None:
    raw_dir = DATA_DIR / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    ds = load_dataset(
        "bitext/Bitext-customer-support-llm-chatbot-training-dataset", split="train"
    )
    df = ds.to_pandas()
    out_path = raw_dir / "bitext.csv"
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df)} rows to {out_path}")

    if "category" in df.columns:
        print("\nCategories:")
        print(df["category"].value_counts())
    if "intent" in df.columns:
        print("\nIntents:")
        print(df["intent"].value_counts())


if __name__ == "__main__":
    main()
