import requests, pandas as pd
from datetime import datetime, timedelta
import time
from pathlib import Path
import os
from dotenv import load_dotenv

TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {"Authorization": f"token {TOKEN}"}

repos = {
    "LangChain":  "langchain-ai/langchain",
    "CrewAI":     "crewAIInc/crewAI",
    "AutoGen":    "microsoft/autogen",
    "LlamaIndex": "run-llama/llama_index",
    "Dify":       "langgenius/dify"
}



"""def get_commit_activity(repo, max_retries=5):
    url = f"https://api.github.com/repos/{repo}/stats/commit_activity"

    for attempt in range(max_retries):
        r = requests.get(url, headers=HEADERS)

        if r.status_code == 202:
            print(f"{repo}: preparing... retry {attempt+1}")
            time.sleep(5)
            continue

        if r.status_code != 200:
            print(f"{repo}: error {r.status_code}")
            return pd.DataFrame()

        weeks = r.json()
        df = pd.DataFrame(weeks)
        df["date"] = pd.to_datetime(df["week"], unit="s")
        df = df[(df["date"] >= "2026-01-01") & (df["date"] <= "2026-04-26")]
        df["repo"] = repo

        return df[["repo", "date", "total"]]

    print(f"{repo}: failed after retries")
    return pd.DataFrame() """
def get_commits(repo):
    url = f"https://api.github.com/repos/{repo}/commits"
    
    params = {
        "since": "2026-01-01T00:00:00Z",
        "per_page": 100,   # max allowed
        "page": 1
    }

    all_commits = []
    page = 1

    while True:
        params["page"] = page
        
        r = requests.get(url, headers=HEADERS, params=params)

        if r.status_code != 200:
            print(f"{repo}: error {r.status_code}")
            break

        data = r.json()

        if not data:   # no more pages
            break

        all_commits.extend(data)
        page += 1

    return all_commits

def process_commits(repo_name, repo_path):
    commits = get_commits(repo_path)
    
    rows = []
    for c in commits:
        try:
            date = c["commit"]["author"]["date"]
            rows.append({
                "repo": repo_name,
                "date": date
            })
        except:
            continue
    
    df = pd.DataFrame(rows)
    
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df["week"] = df["date"].dt.to_period("W")
        df = df.groupby(["repo", "week"]).size().reset_index(name="commits")
    
    return df
ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT = ROOT / "data" / "raw" / "github_commits_jan_apr_2026.csv"

dfs = []

for name, repo in repos.items():
    print(f"Fetching {name}")
    df = process_commits(name, repo)
    dfs.append(df)

commit_df = pd.concat(dfs)

commit_df.to_csv(OUTPUT, index=False)
