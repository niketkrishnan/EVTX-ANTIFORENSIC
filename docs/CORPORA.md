# Corpora (Tier 2 — parser-baseline only, per master doc Section 1)

| Corpus | Obtained | Files | Size | Licence | Source | Manifest |
| --- | --- | --- | --- | --- | --- | --- |
| EVTX-ATTACK-SAMPLES | Full repo, shallow clone (`--depth 1`) | 278 `.evtx` files | ~50 MB | GPL-3.0, per `LICENSE.GPL` in the repo root (re-verify: the repo's licence file is GPLv3 text; confirm this is the licence the maintainer intends for the data files themselves, not just any code, before any redistribution) | https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES, commit `4ceed2f4706daf601c212a8f91c113dd85349a2c` | `data/manifests/evtx-attack-samples.csv` |
| evtx-baseline (win7-x86 subset only) | One release asset (`win7-x86.tgz`, the smallest of 7 available) from release `v0.8.5` | 129 `.evtx` files | ~150 MB extracted | Apache-2.0, per `LICENSE` in the repo (the repo hosts only a README; actual data ships as GitHub Release assets, not in the git tree) | https://github.com/NextronSystems/evtx-baseline/releases/download/v0.8.5/win7-x86.tgz | `data/manifests/evtx-baseline-win7x86.csv` |

| Rust evtx repo's own test/damaged samples | Full repo, shallow clone (`--depth 1`) | 37 `.evtx` files (includes deliberately damaged fixtures: bad chunk magic, zero-size record, invalid binXML byte, dirty/VSS copies) | small | Apache-2.0 OR MIT (dual-licensed, per `LICENSE-APACHE`/`LICENSE-MIT` in the repo) | https://github.com/omerbenamram/evtx, commit `76eb02db24394e5be77a8de19b152719410751e8` | `data/manifests/rust-evtx-damaged-samples.csv` |

## Not yet obtained

- The rest of evtx-baseline's release assets (`win10-client.tgz`, `win11-client.tgz`,
  `win11-client-2023.tgz`, `win2022-ad.tgz`, `win2022-0-20348-azure.tgz`,
  `win2022-evtx.tgz` — each 27 MB to 170 MB). Only `win7-x86.tgz` was pulled here to
  keep the sandbox light; pull the rest if the pilot needs OS/version diversity.

## Rule 11 compliance

Raw corpus files are **not** committed to git — see `.gitignore`. Only the CSV
manifests (filename, size, SHA-256, URL, licence, commit/tag) are committed.
