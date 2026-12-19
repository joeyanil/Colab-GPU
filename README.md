# Colab-GPU: Joey's free Colab T4 for Claude, through GitHub (one repo)

Claude's sandbox cannot reach Colab directly, so this repo is the mailbox: **code on `main`, jobs/results on the `gpu-mailbox` branch** (disposable). The Colab notebook fetches the newest worker from `main` every run and polls the branch every 2-5 s; Claude sees live progress while jobs run.

## Use it in a new Claude chat
1. Run the Colab notebook (`docs/COLAB_SETUP.md`); keep the cell running.
2. Send: "Use my Colab GPU bridge. Repo: https://github.com/joeyanil/Colab-GPU (read CLAUDE.md first). Token: `<token>`".

## Layout
| Path | What |
|---|---|
| `CLAUDE.md` | instructions for any Claude session (start here) |
| `worker.py` | runs in Colab: checks the branch, runs jobs, pushes live progress and results |
| `tools/bridge.py`, `tools/config.json` | Claude's helper (status, run, watch, fetch, cancel, gc) |
| `gpu_progress.py`, `gpu_checks.py` | helpers a job can import (live progress; many checks in one job with a PASS/FAIL report) |
| `colab_cell.py`, `notebooks/claude_integration.ipynb` | the one Colab cell / notebook |
| `lab/` | interpretability experiments project |
| `docs/` | setup, protocol, verified facts, video notes, automation research, log, archive |
| `jobs/`, `results/` | ARCHIVE of the experiments before 2026-12-18 (live ones are on the `gpu-mailbox` branch) |

Safety: keep the repo private; fine-grained token (Contents read+write on this repo) stored only in Colab Secrets as `GITHUB_TOKEN`. Videos are made in the separate `shorts-studio` repo.

**Runtime choice (2026-12-19):** Colab also serves RAM-heavy work without a GPU (the chat sandbox has only ~2 CPUs and 4-8 GB RAM). Claude asks Joey for "the GPU runtime" or "the CPU-only runtime, no GPU needed". `tools/bridge.py submit/run --gpu|--cpu`; `status --need gpu|cpu` (exit 0 ok, 3 not alive, 4 alive but CPU-only while a GPU is needed). The worker reports runtime, RAM and CPUs in status/worker.json; a job marked `needs_gpu` waits on a CPU runtime while other jobs run. Switch: Runtime > Change runtime type, then run the cell again.
