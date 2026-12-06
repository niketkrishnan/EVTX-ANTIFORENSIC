# Tools (P0-4)

Status: **partial**. This chat's sandbox has no Windows VM and a restricted network
allowlist, so some rows below are confirmed working, some are blocked, and some
need the student to do on a real machine. Independence notes matter for Phase V
(version drift) -- see master doc Section 5.5.

| Tool | Version | Release date | Source | SHA-256 | Install method | Run command | Independence | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `evtx` (Rust evtx, Python bindings via PyPI wheel) | 0.17.0 | per PyPI | https://pypi.org/project/evtx/ | see `env/requirements.lock.txt` (pip-recorded hash, not independently re-hashed here) | `pip install evtx` | `from evtx import PyEvtxParser` | Same upstream project as `evtx_dump` CLI below but a different packaging path (pip wheel, prebuilt) | **Installed and tested** -- parsed both corpora (see EVIDENCE_LOG E-001) |
| `evtx_dump` (Rust evtx CLI, built from crates.io source) | 0.16.1 (crates.io) | n/a | https://crates.io/crates/evtx | n/a | `cargo install evtx` | n/a | Same project, CLI binary rather than Python bindings | **BLOCKED**: crates.io source requires Cargo `edition2024`; apt's `rustc`/`cargo` 1.75.0 does not support it. No newer Rust toolchain reachable from this sandbox (rustup's download host is not on the network allowlist). Needs a machine with a newer Rust (1.85+) or a precompiled release binary -- GitHub API was rate-limited when checked here; student should re-check `https://github.com/omerbenamram/evtx/releases` directly. |
| `python-evtx` (Williballenthin's classic pure-Python parser) | 0.8.1 | per PyPI | https://pypi.org/project/python-evtx/ | see lockfile | `pip install python-evtx` | Independent implementation (pure Python, not the Rust codebase) | **Installed and tested** -- 31,983 records parsed from a 30-file subset with zero XML serialisation errors (see EVIDENCE_LOG E-001) |
| `libevtx` (joachimmetz's C library) | — | — | https://github.com/libyal/libevtx | — | — | — | Independent C implementation | **NOT YET ATTEMPTED** -- needs apt/source build; not tried in this session |
| EvtxECmd (Eric Zimmerman, .NET) | — | — | https://github.com/EricZimmerman/evtx/releases | — | — | — | Independent .NET implementation | **NOT ATTEMPTED** -- Windows/.NET tool, needs the Windows VM or a .NET runtime; out of scope for this Linux sandbox |
| Velociraptor `carve_evtx` | — | — | https://github.com/Velocidex/velociraptor/pull/5063 | — | — | — | — | **NOT CHECKED** -- GitHub API rate-limited when attempted; student/next session should re-check PR merge status |
| Invoke-Phant0m | — | — | public source (PowerShell) | — | — | — | — | **NOT ATTEMPTED** -- requires the Windows lab VM (P0-5) |
| Mimikatz `event::clear` | — | — | official/public release | — | — | — | — | **NOT ATTEMPTED** -- requires explicit institution-policy confirmation before use (master doc Rule in Section 3 of execution instructions) and the Windows lab VM |

## Known environment constraint (log per Rule 12)

This chat's sandbox cannot reach `static.rust-lang.org` (rustup) or run Docker, and
its GitHub API calls are subject to the standard 60/hour unauthenticated rate limit.
This blocks: building the current `evtx_dump` CLI from source, verifying the
Dockerfile actually builds end-to-end, and checking GitHub release assets when the
limit is hit. None of these block the *Python*-based adapter work (P0-7 onward),
which uses the `evtx` PyPI wheel (same upstream Rust logic, prebuilt) successfully.
