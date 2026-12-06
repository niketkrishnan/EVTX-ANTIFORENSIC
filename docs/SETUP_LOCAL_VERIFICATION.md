# Setup & local verification

Everything in this repo so far (Phase 0: P0-1, P0-3, P0-6, P0-7) was built and run in
a Claude sandbox, not on your machine (see DECISIONS.md D-003). Per the project's
own rules, sandbox results are **preliminary** until you reproduce them yourself.
This doc is the exact sequence to do that in WSL, get your own numbers, and compare
them against `results/pilot_summary.json` (already committed).

## 0. Create the GitHub repo and push this history

You were given a file `evtx-antiforensics-mtech.bundle` (a git bundle — it carries
the full commit history without any of the large/ignored files).

```bash
# In WSL, wherever you keep repos (e.g. ~/projects)
git clone evtx-antiforensics-mtech.bundle evtx-antiforensics-mtech
cd evtx-antiforensics-mtech
git log --oneline          # should show one commit: "Phase 0 scaffold: ..."
```

Then create an empty repo on GitHub (web UI: github.com -> New repository -> do
**not** initialise with a README/.gitignore, so there's no conflict) or via the
`gh` CLI if you have it:

```bash
gh repo create evtx-antiforensics-mtech --private --source=. --remote=origin
```

If you used the web UI instead, wire up the remote yourself:

```bash
git remote add origin https://github.com/<your-username>/evtx-antiforensics-mtech.git
git branch -M main
git push -u origin main
```

Send me the repo URL once it's up — from then on I can read it back (via git
clone over the network, or you can paste file contents) instead of working blind.

## 1. WSL environment (mirrors P0-3 — reproduce, don't trust my numbers)

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip cargo rustc git curl build-essential

cd evtx-antiforensics-mtech
python3 -m venv env/venv
source env/venv/bin/activate
pip install --upgrade pip
pip install -r env/requirements.lock.txt

python3 -c "import evtx; print('evtx bindings OK')"
python3 -c "import Evtx.Evtx; print('python-evtx OK')"
```

**Known issue from my side** (log whether you hit the same thing): `cargo install evtx`
(the current crates.io release, for the `evtx_dump` CLI) failed in my sandbox because
it needs Cargo's `edition2024` feature, and Ubuntu's packaged `cargo`/`rustc` is 1.75.0
which doesn't support it. If you hit the same error, either:
- install a newer Rust via `rustup` (https://rustup.rs) instead of apt, or
- skip the CLI for now — the Python `evtx` package (already installed above) wraps
  the same Rust library and is what the pilot script actually uses.

Record whatever happens (works / same error / different error) in `docs/TOOLS.md`
under the `evtx_dump` row — that's a real data point either way.

## 2. Pull the same three corpora I used (P0-6 — reproduce)

```bash
mkdir -p data
cd data
git clone --depth 1 https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES.git evtx-attack-samples
git clone --depth 1 https://github.com/omerbenamram/evtx.git rust-evtx-repo

mkdir -p corpora_raw/evtx-baseline
curl -L -o corpora_raw/evtx-baseline/win7-x86.tgz \
  "https://github.com/NextronSystems/evtx-baseline/releases/download/v0.8.5/win7-x86.tgz"
cd corpora_raw/evtx-baseline && tar xzf win7-x86.tgz && cd ../../..
```

Check your SHA-256 hashes match the manifests already in the repo (this is the
actual point of the manifest — provenance you can verify independently):

```bash
sha256sum data/evtx-attack-samples/AutomatedTestingTools/Malware/*.evtx | head -3
# compare against data/manifests/evtx-attack-samples.csv
```

If any hash disagrees with the manifest, that's a D-level decision item (log it in
DECISIONS.md) — it would mean either my clone or yours got a different commit/asset.

## 3. Re-run the baseline pilot (P0-7 — this is the real double-check)

```bash
source env/venv/bin/activate
python3 scripts/make_manifest.py evtx-attack-samples data/evtx-attack-samples \
  https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES "GPL-3.0 (per LICENSE.GPL in repo)" \
  "$(cd data/evtx-attack-samples && git rev-parse HEAD)"

python3 scripts/make_manifest.py evtx-baseline-win7x86 data/corpora_raw/evtx-baseline/win7-x86 \
  https://github.com/NextronSystems/evtx-baseline/releases/download/v0.8.5/win7-x86.tgz \
  "Apache-2.0 (per LICENSE in repo; asset itself carries no separate licence file)" "v0.8.5"

python3 scripts/make_manifest.py rust-evtx-damaged-samples data/rust-evtx-repo/samples \
  https://github.com/omerbenamram/evtx "Apache-2.0 OR MIT (dual-licensed, per LICENSE-APACHE / LICENSE-MIT)" \
  "$(cd data/rust-evtx-repo && git rev-parse HEAD)"

python3 src/pilot/normalize.py
cat results/pilot_summary.json
```

**Compare your `results/pilot_summary.json` against the one already committed in
this repo.** Expected (from my sandbox, run twice, identical both times):

```json
[
  {"corpus": "evtx-attack-samples", "files_total": 278, "files_failed_to_open": 0,
   "records_total": 37364, "records_with_illegal_chars": 0, "records_parse_error": 0},
  {"corpus": "evtx-baseline-win7x86", "files_total": 129, "files_failed_to_open": 0,
   "records_total": 130028, "records_with_illegal_chars": 0, "records_parse_error": 0},
  {"corpus": "rust-evtx-damaged-samples", "files_total": 37, "files_failed_to_open": 0,
   "records_total": 100429, "records_with_illegal_chars": 1, "records_parse_error": 5}
]
```

- **Matches exactly** -> log E-001 as independently verified (update EVIDENCE_LOG.md
  status from "verified (sandbox, re-run twice)" to "verified (sandbox + NK's WSL,
  identical)"), commit your run, push.
- **Doesn't match** -> don't just overwrite my numbers. Log it as a new DECISIONS.md
  entry (what differed, your package versions via `pip freeze`, your corpus hashes)
  and send it back to me — a mismatch here is exactly the kind of result this whole
  project is about, so it's worth chasing down, not smoothing over.

## 4. What's still outside this doc

- Building/testing the `Dockerfile` itself (needs Docker, which I don't have
  either — if you have Docker on this machine or elsewhere, that's the other
  half of P0-3's "done-when" condition).
- Everything Windows-side (P0-2, P0-5, Phase T) — separate doc once VM status is known.
