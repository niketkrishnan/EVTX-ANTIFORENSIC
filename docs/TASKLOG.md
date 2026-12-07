# Task Log

| Task ID | Account | Started | Finished | Status | Commit | Evidence IDs | Summary and problems |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P0-1 | ExecutorB (Claude, chat) | 2026-12-06 | 2026-12-06 | DONE (sandbox) | 74fb762 | | Repo skeleton + docs built in sandbox, bundled for NK to push to a fresh GitHub repo (no repo existed). Pending: NK push + confirm. |
| P0-2 | — | | | NOT STARTED | | | Windows lab VM status unknown as of 2026-12-06 — student to confirm. Blocks T phase entirely. |
| P0-3 | ExecutorB (Claude, chat) | 2026-12-06 | 2026-12-06 | DONE (sandbox, Docker build untested) | 74fb762 | | venv + pip installs verified in sandbox; `cargo install evtx` (current release) blocked by apt rustc 1.75 lacking edition2024 — see TOOLS.md. Dockerfile written but not build-tested (no Docker in sandbox). NK to reproduce per SETUP_LOCAL_VERIFICATION.md and test the Dockerfile for real. |
| P0-4 | ExecutorB (Claude, chat) | 2026-12-06 | | IN PROGRESS | | E-002 | `evtx_dump` CLI resolved via precompiled binary (see TOOLS.md). `libevtx`, EvtxECmd, Velociraptor, Invoke-Phant0m, Mimikatz still not attempted -- most need the Windows VM. |
| P0-6 | ExecutorB (Claude, chat) | 2026-12-06 | 2026-12-06 | DONE (sandbox) | 74fb762 | | 3 manifests built with real SHA-256 hashes: EVTX-ATTACK-SAMPLES (278 files), evtx-baseline win7-x86 (129 files, 1 of 7 release assets), Rust-evtx damaged samples (37 files). Rest of evtx-baseline assets not pulled. NK to independently re-hash per SETUP_LOCAL_VERIFICATION.md. |
| P0-7 | ExecutorB (Claude, chat) | 2026-12-06 | 2026-12-06 | DONE (sandbox, pending independent reproduction) | 74fb762 | E-001 | Pilot run twice in sandbox, identical both times (37,364 + 130,028 + 100,429 records; 5 stream errors + 1 illegal-char record, all in the deliberately-damaged corpus). NOT yet independently reproduced on NK's own machine — required before calling this fully verified. |
