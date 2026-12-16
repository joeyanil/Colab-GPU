# Can Colab start automatically? (research, 2026-12-16)

## Short answer
- **There is no simple API key for Colab.** The route Google provides is the official **Colab CLI** (`colab new --gpu T4`, `colab exec`, ...), which signs in with your Google account through OAuth, not with a key.
- **GitHub cannot start Colab by itself.** Something has to run the CLI: your computer, a server, or a GitHub Actions job holding your Google credentials as a secret. The sources I read do not cover CI use, so that is unverified.
- **Unattended sign-in** is described in a community runbook (not Google's docs): log in once with `gcloud auth application-default login` using the Colab scopes, then run `colab --auth=adc ...`. Tokens refresh on their own (about one hour lifetime).
- **Scheduling:** the Colab FAQ mentions background execution only on higher paid plans. Google Cloud's **Colab Enterprise** can schedule notebooks, but needs a Google Cloud project with billing enabled and a Cloud Storage bucket (new customers get $300 in credits). There is no free scheduler.
- **Rules to respect:** the Colab FAQ says free-tier runtimes can be terminated without warning for "remote control such as SSH shells, remote desktops", for bypassing the notebook UI to interact primarily via a web UI, and for connecting to remote proxies. It also bans using multiple accounts to evade limits. It does not name bots or automation. Whether CLI-started free runtimes fall under those rules is **not addressed** in what I could read.
- **Limits apply either way:** free sessions last at most 12 hours and time out when idle; GPU availability is not guaranteed.

## Options
| Option | Cost | Effort for the user | Status |
|---|---|---|---|
| A. One tap: open the notebook link, run the worker cell | Free | Open link + tap run | Works today (the cell itself is verified; the GitHub link is untested) |
| B. Colab CLI from a computer or GitHub Actions (headless ADC login), runs `colab new --gpu T4` then starts the worker | Free tier GPU, if Colab allows it | One-time Google auth setup; Google credentials stored as a secret | Not tested. Terms are unclear (see above). Orphaned VMs can waste compute units. |
| C. Colab Enterprise scheduled notebooks | Paid (Google Cloud billing) | Cloud project, bucket, service account | Not tested |

## Recommendation
Stay on **A** while it is free and reliable. Try **B** only if the user wants it and accepts the terms risk; start with a local computer before GitHub Actions. If B is ever built, put the CLI wrapper in `tools/` and document it here.

## Open details if B is attempted
- The notebook cell reads the token from Colab Secrets (`userdata`), which exists only in the notebook UI. A CLI-started worker would need the token passed another way.
- A detached process can leave the kernel idle and the VM may be reclaimed early (community runbook warning).
- Killing the CLI abruptly can leave orphaned VMs that keep using compute units.

## Sources
- Colab FAQ: https://research.google.com/colaboratory/faq.html
- Official CLI: https://github.com/googlecolab/google-colab-cli (the docs pages for plans/GPUs could not be loaded during this research)
- Community headless runbook: https://github.com/Zer0Echo/google-colab-cli-skill
- Colab Enterprise scheduling: https://docs.cloud.google.com/colab/docs/schedule-notebook-run
