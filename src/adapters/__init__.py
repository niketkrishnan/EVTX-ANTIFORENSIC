"""
A-2: one adapter per recovery tool (master doc Section 5.4 / Phase R, A-2 in
docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md). Each adapter emits
data/schema/record.schema.json records and classifies each ledgered record's
status against the run's ledger. See docs/SCHEMA.md for the shared rules
(ID spaces, status classification, known gaps) before reading any one
adapter in isolation.

    from src.adapters import evtx_dump_adapter
    records = evtx_dump_adapter.build_canonical_records(
        output_path, ledger_path, scenario_id="wevtutil-cl-M1",
        run_id="run-001", file_variant="after",
    )
"""
from . import evtx_dump_adapter, evtxecmd_adapter, libevtx_adapter, velociraptor_adapter

ADAPTERS = {
    "evtx_dump": evtx_dump_adapter,
    "velociraptor": velociraptor_adapter,
    "evtxecmd": evtxecmd_adapter,
    "libevtx": libevtx_adapter,  # build_canonical_records() always returns [] — see libevtx_adapter docstring
}

__all__ = ["ADAPTERS", "evtx_dump_adapter", "velociraptor_adapter", "evtxecmd_adapter", "libevtx_adapter"]
