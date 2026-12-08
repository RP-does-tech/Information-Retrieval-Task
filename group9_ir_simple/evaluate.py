import json
import os

import pandas as pd

from search_engine import SearchEngine


# ------------------------------------------------------------
# STEP 1: DEFINE EVALUATION METRICS
# ------------------------------------------------------------
def precision_at_k(ranked, relevant, k=5):
    """Compute Precision@K: fraction of top-K results that are relevant."""
    # Step 1a: count relevant docs in top K and divide by K.
    return sum(1 for d in ranked[:k] if d in relevant) / k


def recall_at_k(ranked, relevant, k=10):
    """Compute Recall@K: fraction of relevant docs found in top K."""
    # Step 1b: count relevant docs in top K and divide by total relevant docs.
    return sum(1 for d in ranked[:k] if d in relevant) / len(relevant)


def average_precision(ranked, relevant):
    """Compute Average Precision (AP) for one ranked result list."""
    # Step 1c: initialize hit counter and running precision sum.
    hits, total = 0, 0.0
    # Step 1d: scan ranked results from top to bottom.
    for position, doc_id in enumerate(ranked, 1):
        # Step 1e: when a relevant document is found, update precision@position.
        if doc_id in relevant:
            hits += 1
            total += hits / position
    # Step 1f: average the precision values over the number of relevant documents.
    return total / len(relevant)


# ------------------------------------------------------------
# STEP 2: RUN EVALUATION FOR ALL QUERIES
# ------------------------------------------------------------
def run_evaluation(engine):
    """Evaluate BM25 and BM25+expansion on the labeled query set."""
    # Step 2a: load the evaluation queries and relevance judgments from JSON.
    queries = json.load(open("data/eval_queries.json", encoding="utf-8"))
    # Step 2b: create a list to store per-query metric rows.
    rows = []
    # Step 2c: loop through each evaluation query.
    for q in queries:
        # Step 2d: convert the relevant document list to a set for fast lookup.
        relevant = set(q["relevant"])
        # Step 2e: evaluate both system settings (without and with expansion).
        for system, expand in [("BM25", False), ("BM25 + expansion", True)]:
            # Step 2f: run the search and get ranked results.
            results, _ = engine.search(q["query"], expand=expand, top_k=25)
            # Step 2g: extract ranked document IDs.
            ranked = [r["doc_id"] for r in results]
            # Step 2h: compute metrics and record the row.
            rows.append({"id": q["id"], "type": q["type"], "query": q["query"], "system": system,
                         "P@5": precision_at_k(ranked, relevant), "Recall@10": recall_at_k(ranked, relevant),
                         "AP": average_precision(ranked, relevant), "top 3 results": ", ".join(ranked[:3])})
    # Step 2i: convert rows into a DataFrame for analysis/output.
    per_query = pd.DataFrame(rows)
    # Step 2j: compute mean metrics per system (MAP is the mean of AP).
    summary = per_query.groupby("system")[["P@5", "Recall@10", "AP"]].mean().round(3)
    # Step 2k: rename AP column to MAP in the summary table.
    summary = summary.rename(columns={"AP": "MAP"})
    # Step 2l: return detailed and summary results.
    return per_query, summary


# ------------------------------------------------------------
# STEP 3: EXECUTE AS A SCRIPT
# ------------------------------------------------------------
if __name__ == "__main__":
    # Step 3a: run evaluation using a new SearchEngine instance.
    per_query, summary = run_evaluation(SearchEngine())
    # Step 3b: ensure the results output folder exists.
    os.makedirs("results", exist_ok=True)
    # Step 3c: save per-query metrics to CSV.
    per_query.round(3).to_csv("results/eval_per_query.csv", index=False)
    # Step 3d: save the summary metrics to CSV.
    summary.to_csv("results/eval_summary.csv")
    # Step 3e: configure display width for readable console output.
    pd.set_option("display.width", 200)
    # Step 3f: print the summary table.
    print(summary)
    # Step 3g: print a blank line for spacing.
    print()
    # Step 3h: print AP comparison per query (BM25 vs BM25 + expansion).
    print(per_query.pivot_table(index=["id", "query"], columns="system", values="AP").round(3))
