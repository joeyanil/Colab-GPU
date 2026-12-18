# Colab setup (for Joey)

## One-time
1. Colab: **Runtime > Change runtime type > T4 GPU**.
2. Sidebar key icon (**Secrets**): `GITHUB_TOKEN` = fine-grained token, **Contents: Read and write on `joeyanil/Colab-GPU`**, **Notebook access ON**.
3. Replace the cell in your notebook "Claude integration" with the content of `colab_cell.py` (or open `notebooks/claude_integration.ipynb`).
4. Ask Claude to connect once (it creates the `gpu-mailbox` branch). Without it the cell says "Mailbox branch not found".

## Every session
Run the cell, wait for `worker v2.0 online. GPU: Tesla T4 ...`, keep the tab open, tell Claude "the notebook is running".

## What the cell does
Clones `tools/`, `lab/` and the worker files from `main` (always newest) and the `gpu-mailbox` branch (jobs/results), then runs `worker.py`. The old cell (which polled `main`) still works for the archive layout but does NOT see new jobs; replace it.
