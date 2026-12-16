# Colab-GPU bridge

A GitHub mailbox between Claude and a Google Colab GPU.

- `jobs/*.py` : scripts Claude writes. The Colab worker runs each one once.
- `results/<job>/output.txt` : the job's printed output.
- `results/<job>/status.json` : state, exit code, timing, GPU.
- `results/<job>/files/` : small output files (under 25 MB). Bigger files stay on Colab in `/content/outputs_big/<job>/`.
- `status/worker.json` : last time the worker reported in.
- `control/STOP` : add this file to the repo to stop the worker.

Keep this repo private. The worker runs any script that lands in `jobs/`.
Never commit tokens. The token lives in Colab Secrets as `GITHUB_TOKEN`.
