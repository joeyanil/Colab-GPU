# Protocol v2 (2026-12-18): jobs and results on the `gpu-mailbox` branch

## Files (branch `gpu-mailbox`)
```
jobs/NNN_name.py            job script (bridge.py numbers them)
jobs/NNN_name.meta.json     {"project", "timeout", "submitted"}   timeout = seconds this job may run (max 10800, default 1800)
results/NNN_name/status.json    state: running | ok | error | timeout | cancelled | worker_error  (+ exit_code, seconds, gpu, large_files_left_on_colab)
results/NNN_name/progress.json  {"pct","msg","elapsed","updated"}  live while running
results/NNN_name/live.txt       last ~120 log lines, live while running (removed at the end)
results/NNN_name/output.txt     log tail (200 KB) when finished
results/NNN_name/files/         whatever the job wrote to $JOB_OUT (files > 25 MB stay on Colab)
status/worker.json          state, time, gpu, worker_version, gpu_util_pct, vram_used_mb, vram_total_mb, temp_c, disk_free_gb, current_job, queue, jobs_done
status/next_job_number      only after `gc` (numbers continue)
control/STOP                create to make the worker exit;  control/cancel/<job>  create to cancel a running job
```
## Worker (worker.py v2.1, always fetched fresh from main by the notebook cell)
- One worker can serve several independent repos at once (env `MAILBOXES` = JSON list built by the cell); one job at a time, repos served in turn; while busy it keeps the other repos' heartbeat alive. `control/STOP` stops only that repo.
- The notebook output is formatted for people: header, ▶ start, progress bar + newest log lines, ✔/✘ result, files sent back.
- Every 2-5 s: `git ls-remote` (cheap); pulls only if the branch moved. Runs pending jobs one at a time, in name order.
- At job start it pushes `status.json` state=running at once; every ~8 s (if something changed) it pushes progress.json, live.txt and worker.json; also pulls so cancels and new jobs are seen.
- Progress: a stdout line `PROGRESS 42% text` or `from gpu_progress import progress`.
- Heartbeat every 120 s. Pushes retry with pull --rebase. If the branch history was reset (`gc`), the worker resets to the remote by itself.
- Env: `MAILBOX_DIR`, `MAILBOX_BRANCH`, `CODE_DIR` (set by the cell), `POLL_BUSY`, `POLL_IDLE`, `PROGRESS_PUSH`, `HEARTBEAT_SECONDS`, `JOB_TIMEOUT`, `MAX_TIMEOUT`.
## Job environment
`python job.py` with the notebook's interpreter; cwd = the mailbox clone; `JOB_OUT`, `JOB_NAME`, `CODE_DIR`, `PYTHONUNBUFFERED=1`; the worker folder is on PYTHONPATH (so `gpu_progress`, `gpu_checks` import); `GITHUB_TOKEN` is removed.
## Big files, re-runs, cleanup
Files over 25 MB are moved to `/content/outputs_big/<job>/` on Colab (not in git). A job runs once: submit a new job to re-run. After fetching what you need, `bridge.py gc --yes` squashes the branch history.
## Latency
Local stand-in test: new job picked up in about 1-2 s; progress visible every 3-8 s. Real Colab numbers: measure on first run and note in VERIFIED.md.

**Runtime choice (2026-12-19):** Colab also serves RAM-heavy work without a GPU (the chat sandbox has only ~2 CPUs and 4-8 GB RAM). Claude asks Joey for "the GPU runtime" or "the CPU-only runtime, no GPU needed". `tools/bridge.py submit/run --gpu|--cpu`; `status --need gpu|cpu` (exit 0 ok, 3 not alive, 4 alive but CPU-only while a GPU is needed). The worker reports runtime, RAM and CPUs in status/worker.json; a job marked `needs_gpu` waits on a CPU runtime while other jobs run. Switch: Runtime > Change runtime type, then run the cell again.
