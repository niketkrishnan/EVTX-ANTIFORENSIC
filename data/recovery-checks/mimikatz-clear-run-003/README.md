# T-4 recovery-check: mimikatz-clear run-003 (M=0)

First real recoverability check: 4 independently-resolved tools (P0-4) run
against the actual tampered `after_Security.evtx` export from T-3's
`mimikatz-clear` run-003 (sha256 `cb20134e...`, see EVIDENCE_LOG E-020/E-024).

Ground truth: the run-003 ledger (`ledger_mimikatz-clear_run-003.json`,
copied alongside the before/after files on the lab VM) recorded 14 markers
across 7 categories before tampering; mimikatz's own output reported
clearing 1793 events down to 1.

- `after_evtxdump.xml` -- current evtx_dump (0.16.1), plain parse: 1 record.
- `after_evtxdump_recover-records.xml` -- same tool, `--recover-records`
  (explicit slack-carving mode): still 1 record, 0 extra recovered.
- `velo_after.jsonl` -- Velociraptor `carve_evtx`: 1 record, 0 extra carved.
- `after_recovered_newlibevtx.txt` -- libevtx (freshly built from source,
  release 20260705, not the stale 2018 Ubuntu package) `evtxexport -m
  recovered`: produces no content despite `evtxinfo` reporting 93
  "recovered records" exist. Confirmed via the `pyevtx` Python API directly
  (bypassing the CLI tool entirely) that all 93 of those candidate records
  fail to parse with the same error: `libfwevt_xml_document_substitute_
  template_value: unable to retrieve template value` -- the binary-XML
  "template" each candidate record needs to decode itself is not
  resolvable from what survives in slack space. 0 of 93 successfully
  reconstruct into readable content, through either the CLI or the API.

See EVIDENCE_LOG E-026 for the full writeup and interpretation.
