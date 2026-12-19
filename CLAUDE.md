# CLAUDE.md - START HERE (any Claude session)

Joey (joeyanil) uses his **free Google Colab T4 GPU** through you. This repo is the working bridge (upgraded 2026-12-18, same design as his shorts-studio repo). It is for **general GPU tasks** (experiments, models, data, anything); videos are made in his separate `shorts-studio` repo.
Do not re-test things listed in `docs/VERIFIED.md`. Do not try other ways to reach Colab (tunnels, other hosts): the sandbox allowlist is deliberate.

## How it works (one repo, GitHub is the mailbox)
```
Claude sandbox --pushes job--> branch `gpu-mailbox` of THIS repo <--checks every 2-5 s-- Colab notebook (T4)
Claude sandbox <--reads live progress + results-- same branch <--pushes them-- worker.py runs the job
```
- **Code is on `main`** (`worker.py`, `tools/bridge.py`, `gpu_progress.py`, `gpu_checks.py`, `lab/`). The Colab cell fetches the newest worker from `main` every time it runs, so nothing is copied by hand.
- **Jobs and results live on the branch `gpu-mailbox`** (disposable; created by `bridge.py init` the first time). `jobs/` and `results/` on `main` are only the archive of experiments done before 2026-12-18 (`docs/ARCHIVE.md`).
- A job = one Python script. Round trip is a few seconds; while a job runs you see progress and the newest log lines every ~8 s.

## Start (do exactly this)
```bash
export GITHUB_TOKEN='<token Joey pasted>'        # env var only; never in a file, URL, git config, commit or job; do not repeat it back
H="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GITHUB_TOKEN" | base64 -w0)"
git -c "http.extraheader=$H" clone -q --depth 1 --filter=blob:none --sparse https://github.com/joeyanil/Colab-GPU.git
cd Colab-GPU && git sparse-checkout set tools docs lab        # skips the 160 MB results archive
python3 tools/bridge.py status                   # creates the mailbox branch if missing; exit 0 alive, 3 not confirmed
```
If git shows TLS/proxy errors read `/root/.ccr/README.md`; never disable TLS verification. If `status` says NOT CONFIRMED, ask Joey: **"Please run the Colab notebook now."** (steps: `docs/COLAB_SETUP.md`). Nothing else is needed from him.

## Work in three phases (Joey's rule: use the GPU once, in order)
1. **In the chat, no GPU:** write and check everything that needs no GPU (code, data prep, small CPU tests). Whatever needs the GPU to be sure, collect into ONE checks script (`from gpu_checks import check, summary`).
2. **Ask Joey ONCE to run the notebook, then run all the checks in that one session:** `python3 tools/bridge.py run checks.py --name checks --project NAME`. Fix failures in the chat and re-run only what failed. The notebook stays on; do not ask again.
3. **Only when every check passes**, run the real job(s) in the same session.
Never use the GPU for the real work before the checks pass, and never ask for the notebook while Phase 1 is unfinished. If something looks like it cannot work in the sandbox, run a tiny probe first (seconds, small output) before saying so.

## Commands (`tools/bridge.py`; env MAILBOX_DIR defaults to /tmp/gpu-mailbox)
| command | does |
|---|---|
| `status` | worker alive? GPU load, VRAM, disk, running job + progress, last jobs |
| `run FILE --name N [--project P] [--timeout S]` | submit then watch live until done (timeout up to 10800 s, default 1800) |
| `submit FILE` / `watch JOB` / `show JOB` | the parts of `run` |
| `fetch JOB DEST` | copy the job's returned files |
| `cancel JOB` / `stop` | stop a running job / ask the worker to exit |
| `gc --yes` | squash the mailbox to one commit after you fetched what you need (only force-push we ever do, only on `gpu-mailbox`) |
Exit codes: 0 ok, 1 job failed, 2 wait timed out, 3 worker not confirmed.

## Job rules (details `docs/PROTOCOL.md`)
- cwd = the mailbox clone on Colab; `$JOB_OUT` = where to write outputs; `$JOB_NAME`; `$CODE_DIR` = code from main (e.g. `sys.path.insert(0, os.path.join(os.environ["CODE_DIR"], "lab"))`). The token is not visible to jobs.
- Report progress: `from gpu_progress import progress; progress(42, "step 3/7")` or `print("PROGRESS 42% step 3/7")`.
- Files over **25 MB stay on Colab** (`/content/outputs_big/<job>/`, listed in status.json): split them in the job if you need them back, or keep them in Colab.
- Colab has internet: `pip install`, `apt-get`, Hugging Face downloads work inside jobs. `/content` is wiped when the session ends.
- Never delete a result to re-run; submit a new job. Keep this repo free of big files and secrets.

## Machine (verified; see docs/VERIFIED.md)
Tesla T4 15 GB, torch 2.14 CUDA, Python 3.13, Ubuntu 24.04, ffmpeg, 2 CPUs, ~13 GB RAM, ~120 GB disk. Free sessions end after idle time or at most ~12 h.

## When something goes wrong
| Symptom | Do |
|---|---|
| status not confirmed | ask Joey to run the notebook; a job queued meanwhile runs automatically after |
| run times out | `status`, then `watch JOB` again; the job may still be running |
| state `error` | read the traceback, fix, submit a new job |
| state `timeout` | split into resumable chunks or raise `--timeout` |
| mailbox branch missing | `bridge.py init` creates it (Joey's notebook cell tells him to ask you) |

## Keeping this repo useful
New verified facts go to `docs/VERIFIED.md` plus a dated line in `docs/LOG.md`. If you change `worker.py` or the protocol, update `docs/PROTOCOL.md` and this file; Joey only has to re-run the notebook cell. Commit messages end with `Co-Authored-By: Claude <noreply@anthropic.com>`. Joey: casual, short, phone-friendly replies; plain English (not a native English speaker).

**Runtime choice (2026-12-19):** Colab also serves RAM-heavy work without a GPU (the chat sandbox has only ~2 CPUs and 4-8 GB RAM). Claude asks Joey for "the GPU runtime" or "the CPU-only runtime, no GPU needed". `tools/bridge.py submit/run --gpu|--cpu`; `status --need gpu|cpu` (exit 0 ok, 3 not alive, 4 alive but CPU-only while a GPU is needed). The worker reports runtime, RAM and CPUs in status/worker.json; a job marked `needs_gpu` waits on a CPU runtime while other jobs run. Switch: Runtime > Change runtime type, then run the cell again.
