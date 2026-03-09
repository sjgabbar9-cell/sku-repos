
# ⚙️ SKU Production Sequencer — Hugging Face Space (Gradio)

Upload **SKU Cost Matrix.csv** and **Monthly SKU.csv** to generate the **optimized production sequence** (preview + downloadable CSV).

## Files in this ZIP
- `app.py` — Gradio UI + sequencing logic
- `requirements.txt` — dependencies installed by the Space build

## Deploy on Hugging Face Spaces (permanent link)
1. Create a Space → SDK: **Gradio** → Visibility: Public or Private (paid).
2. Upload `app.py` and `requirements.txt` (drag-and-drop works).
3. The Space auto-installs from `requirements.txt` and launches your app with a permanent URL.

Hugging Face Spaces **natively hosts Gradio apps** and **installs deps from requirements.txt**; it provides a stable URL for your app. See Gradio's guidance on sharing apps and using Spaces for permanent hosting, and Gradio Interface docs for `launch()` behavior.  

