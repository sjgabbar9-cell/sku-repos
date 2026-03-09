import gradio as gr
import pandas as pd
import numpy as np

PRIORITY_COLS = [
    "Size",
    "Surface_Series",
    "Punch",
    "Body",
    "Body Colour (MIS)",
    "Product Hierarchy De",
]

def priority_score(base_row: pd.Series, candidate_row: pd.Series) -> int:
    score = 0
    for col in PRIORITY_COLS:
        if str(base_row.get(col, "")).strip() != "" and base_row.get(col, "") == candidate_row.get(col, ""):
            score += 1
    return score

def optimize_sequence(monthly_df: pd.DataFrame, cost_df: pd.DataFrame) -> pd.DataFrame:
    sap_candidates = [c for c in monthly_df.columns if "SAP" in c.upper()]
    if not sap_candidates:
        raise ValueError("Could not find a column containing 'SAP' in Monthly SKU file.")
    sap_col = sap_candidates[0]

    # Ensure priority columns exist
    for col in PRIORITY_COLS:
        if col not in monthly_df.columns:
            monthly_df[col] = ""

    # Normalize types
    monthly_df[sap_col] = monthly_df[sap_col].astype(str)
    cost_df.index = cost_df.index.astype(str)
    cost_df.columns = cost_df.columns.astype(str)

    # Intersect SKUs
    common_skus = sorted(set(monthly_df[sap_col]).intersection(cost_df.index))
    if len(common_skus) < 2:
        raise ValueError("Less than 2 common SKUs found between Monthly and Cost Matrix.")

    monthly_df = monthly_df[monthly_df[sap_col].isin(common_skus)].reset_index(drop=True)
    cost_df = cost_df.loc[common_skus, common_skus]

    # Greedy sequence with tie-break on PRIORITY_COLS
    remaining = monthly_df.copy()
    sequence_rows = []

    current = remaining.iloc[0]
    sequence_rows.append(current)
    remaining = remaining.iloc[1:].reset_index(drop=True)

    while not remaining.empty:
        current_sku = current[sap_col]
        costs = pd.to_numeric(cost_df.loc[current_sku, remaining[sap_col]], errors="coerce").astype(float)
        min_cost = costs.min()
        min_skus = costs[costs == min_cost].index.tolist()
        tied = remaining[remaining[sap_col].isin(min_skus)].copy()

        if len(tied) > 1:
            tied["priority"] = tied.apply(lambda r: priority_score(current, r), axis=1)
            next_row = tied.sort_values("priority", ascending=False).iloc[0]
        else:
            next_row = tied.iloc[0]

        sequence_rows.append(next_row)
        remaining = remaining[remaining[sap_col] != next_row[sap_col]].reset_index(drop=True)
        current = next_row

    final_df = pd.DataFrame(sequence_rows)
    final_df.insert(0, "Sequence_No", range(1, len(final_df) + 1))
    return final_df

def run(cost_csv_path: str, monthly_csv_path: str):
    if not cost_csv_path or not monthly_csv_path:
        return None, None, "Please upload BOTH files: SKU Cost Matrix.csv and Monthly SKU.csv"

    # Read
    monthly_df = pd.read_csv(monthly_csv_path)
    cost_df = pd.read_csv(cost_csv_path, index_col=0)

    # Optimize
    result = optimize_sequence(monthly_df, cost_df)

    # Save to CSV for download
    out_path = "FINAL_OPTIMIZED_SEQUENCE.csv"
    result.to_csv(out_path, index=False)

    return result, out_path, f"✅ Done. Rows: {len(result)}"

with gr.Blocks(title="SKU Production Sequencer") as demo:
    gr.Markdown("## ⚙️ SKU Production Sequencer (Hugging Face Spaces)")
    gr.Markdown("Upload **SKU Cost Matrix.csv** (wide matrix with SKUs as index & columns) and **Monthly SKU.csv** (must contain a column with 'SAP').")
    with gr.Row():
        cost_file = gr.File(label="SKU Cost Matrix.csv", file_types=[".csv"], type="filepath")
        monthly_file = gr.File(label="Monthly SKU.csv", file_types=[".csv"], type="filepath")
    run_btn = gr.Button("Run Sequencer", variant="primary")
    with gr.Row():
        out_df = gr.Dataframe(label="Optimized Sequence (preview)", wrap=True, interactive=False)
        out_file = gr.File(label="Download CSV")
    status = gr.Markdown("Waiting for files…")
    run_btn.click(run, inputs=[cost_file, monthly_file], outputs=[out_df, out_file, status])

if __name__ == "__main__":
    demo.launch()
