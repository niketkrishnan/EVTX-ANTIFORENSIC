# Tools (P0-4)

Status: **partial**. This chat's sandbox has no Windows VM and a restricted network
allowlist, so some rows below are confirmed working, some are blocked, and some
need the student to do on a real machine. Independence notes matter for Phase V
(version drift) -- see master doc Section 5.5.

| Tool | Version | Release date | Source | SHA-256 | Install method | Run command | Independence | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `evtx` (Rust evtx, Python bindings via PyPI wheel) | 0.17.0 | per PyPI | https://pypi.org/project/evtx/ | see `env/requirements.lock.txt` (pip-recorded hash, not independently re-hashed here) | `pip install evtx` | `from evtx import PyEvtxParser` | Same upstream project as `evtx_dump` CLI below but a different packaging path (pip wheel, prebuilt) | **Installed and tested** -- parsed both corpora (see EVIDENCE_LOG E-001) |
| `evtx_dump` (Rust evtx CLI, precompiled release binary) | 0.16.1 | per GitHub release | https://github.com/omerbenamram/evtx/releases/download/v0.16.1/evtx_dump-v0.16.1-x86_64-unknown-linux-gnu | `87b0a64cdff224dfa28e98dda709100d2158948c805a611f71860dddfe6073bb` (sha256, computed in Claude sandbox -- NK to re-verify independently) | `curl -L -o evtx_dump <url above> && chmod +x evtx_dump` | `./evtx_dump --version` -> `EVTX Parser 0.16.1` | Same project as the `evtx` Python wheel above (same upstream Rust crate), but a separately-built, separately-distributed artifact (official precompiled release vs. PyPI wheel) | **RESOLVED (E-002)**: building from crates.io source still fails on apt's rustc 1.75 (edition2024, see note below), but the official precompiled Linux binary works directly -- no Rust toolchain needed at all. Downloaded and ran `--version` successfully in the Claude sandbox; NK to re-download and re-verify the SHA-256 independently per Rule 9. |
| `python-evtx` (Williballenthin's classic pure-Python parser) | 0.8.1 | per PyPI | https://pypi.org/project/python-evtx/ | see lockfile | `pip install python-evtx` | Independent implementation (pure Python, not the Rust codebase) | **Installed and tested** -- 31,983 records parsed from a 30-file subset with zero XML serialisation errors (see EVIDENCE_LOG E-001) |
| `libevtx` (joachimmetz's C library) | — | — | https://github.com/libyal/libevtx | — | — | — | Independent C implementation | **NOT YET ATTEMPTED** -- needs apt/source build; not tried in this session |
| EvtxECmd (Eric Zimmerman, .NET) | — | — | https://github.com/EricZimmerman/evtx/releases | — | — | — | Independent .NET implementation | **NOT ATTEMPTED** -- Windows/.NET tool, needs the Windows VM or a .NET runtime; out of scope for this Linux sandbox |
| Velociraptor `carve_evtx` (artifact `Windows.Carving.Evtx`) | 0.77.4 (first release carrying it; current release as of 8 Dec 2026) | merged 2026-10-07, shipped in 0.77.4 released 2026-11-23 | https://github.com/Velocidex/velociraptor/pull/5063 (merge commit `fa9a5b4cd1a26f4a630f1ccdcb12713efc195af7`) | — (TODO: NK to download v0.77.4 binary and hash it) | server/client binary; VQL: `SELECT * FROM carve_evtx(filename=..., accessor="raw_file")` | not run in this sandbox (no Windows VM / raw-disk access) | Independent Go implementation; NTFS-compressed chunks decompressed; damaged chunks flagged not dropped | **MERGED AND SHIPPED** (confirmed 8 Dec 2026, see `docs/lit/notes/S-024.md`). **PR author states a known limitation explicitly: "Old records in chunk slack are not recovered yet."** Only carves whole chunks from raw disk/unallocated/pagefile/memory, not slack inside a still-referenced live chunk -- a narrower scope than Rust evtx's `--recover-records` claims (see TOOLS.md Rust evtx row and `docs/lit/CLAIMS_TO_VERIFY.md` B1-B2, now re-scoped). Not yet installed/run in this sandbox. |
| Invoke-Phant0m | — | — | public source (PowerShell) | — | — | — | — | **NOT ATTEMPTED** -- requires the Windows lab VM (P0-5) |
| Mimikatz `event::clear` | 2.2.0 (20220919) | 2022-09-19 (official repo) | https://github.com/gentilkiwi/mimikatz | TODO (NK): hash the exact binary used and record it here | official/public release only (D-007) | `mimikatz.exe` then `event::clear /log:Security` (or target log) | Independent of all parser/recovery tools; this is the tampering technique, not a recovery tool | **IN SCOPE (D-007)**: official build, VM-only. Still NOT ATTEMPTED technically -- pending P0-5 VM run; confirm no newer official tag exists before running, and update this row + S-057 if so |

## Known environment constraint (log per Rule 12)

This chat's sandbox cannot reach `static.rust-lang.org` (rustup) or run Docker, and
its GitHub API calls are subject to the standard 60/hour unauthenticated rate limit.
This blocks: building the current `evtx_dump` CLI *from source*, verifying the
Dockerfile actually builds end-to-end, and checking GitHub release assets when the
limit is hit. None of these block the *Python*-based adapter work (P0-7 onward),
which uses the `evtx` PyPI wheel (same upstream Rust logic, prebuilt) successfully --
and the source-build block on `evtx_dump` itself turned out to be moot once a
precompiled release binary was used instead (E-002).
