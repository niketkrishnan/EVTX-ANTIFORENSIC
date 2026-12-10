# Version-drift comparison data (E-023/E-024)

Raw output from comparing Rust evtx `evtx_dump` old (v0.8.5, 2019) vs current
(v0.16.1) against the evtx crate's own 37 deliberately-damaged test fixtures
(`evtx-crate-src/samples/`, commit `b8f839c0e655d7b8235c846ca2e442c48e346abe`).

- `evtx_dump_0.8.5_vs_0.16.1_edge_cases.csv` -- per-file exit code, stderr line
  count, and record count for both versions, plus a match/diff flag.
- `edge_case_filemap.txt` -- maps the flattened `edge_N.evtx` indices used in
  the CSV back to the fixtures' real filenames (flattened to avoid shell
  quoting issues with `%` and spaces in the original names).
- `file2_*_stderr.log` / `file26_*_stderr.log` -- full stderr text for the two
  most significant divergences (see EVIDENCE_LOG E-024): a crash-vs-recovery
  case and a silent-miss case.

Both binaries' own SHA-256 hashes are recorded in `docs/TOOLS.md` and
`docs/EVIDENCE_LOG.md` E-023, not duplicated here.
