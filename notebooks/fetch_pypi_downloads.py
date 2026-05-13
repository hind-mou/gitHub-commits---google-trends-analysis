import requests
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import os

pypi_packages = {
    "LangChain":  "langchain",
    "CrewAI":     "crewai",
    "LlamaIndex": "llama-index",
    # "AutoGen":  "autogen",  
}

all_data = []

for repo_name, pkg in pypi_packages.items():
    try:
        url = f"https://pypistats.org/api/packages/{pkg}/overall"
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        pkg_df = pd.DataFrame(r.json()["data"])
        pkg_df["repo"] = repo_name
        pkg_df["package"] = pkg
        pkg_df["fetched_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        all_data.append(pkg_df)
        print(f"✓ {repo_name} ({pkg}): {len(pkg_df)} rows fetched")

    except Exception as e:
        print(f"✗ {repo_name}: failed — {e}")

# Dify  no PyPI package, logged explicitly so the record exists
all_data.append(pd.DataFrame([{
    "repo": "Dify",
    "package": None,
    "category": None,
    "date": None,
    "downloads": None,
    "without_mirrors": None,
    "fetched_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
}]))

# Save 
ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "data" / "raw" / "pypi_downloads_raw.csv"
raw_df = pd.concat(all_data, ignore_index=True)
raw_df.to_csv(OUTPUT, index=False)
print(f"\n✓ Saved to {OUTPUT} ({len(raw_df)} rows)")
print(f"  Fetched at: {datetime.now().strftime('%Y-%m-%d %H:%M')}")