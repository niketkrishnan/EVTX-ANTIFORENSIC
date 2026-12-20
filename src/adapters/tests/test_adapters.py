"""
A-2 acceptance criterion: "each adapter passes unit tests on Tier 1 clean
(untampered control) files." See docs/SCHEMA.md "Known gaps" for why these
fixtures are synthetic rather than real VM-generated Tier 1 captures, and
what should replace them before this criterion is considered fully met.

Run with:  python3 -m pytest src/adapters/tests/ -v
(or, with no pytest installed:  python3 src/adapters/tests/test_adapters.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"
sys.path.insert(0, str(Path(__file__).parents[3]))  # repo root, so `src.adapters` imports cleanly

from src.adapters import evtx_dump_adapter, evtxecmd_adapter, velociraptor_adapter  # noqa: E402
from src.adapters import libevtx_adapter  # noqa: E402
from src.adapters.base import (  # noqa: E402
    RECOVERY_LIVE,
    RECOVERY_MISSED,
    RECOVERY_RETAINED,
    RECOVERY_SLACK,
    ledger_integrity_warnings,
    load_ledger,
)


def _ids_by_status(records, status):
    return {r["header"]["event_record_id"] for r in records if r["recovery_status"] == status}


# ---------------------------------------------------------------------------
# Tier 1 clean / control run: nothing was cleared, so every record — however
# low its ID — must classify as 'live', never 'recovered-from-slack'.
# ---------------------------------------------------------------------------

def test_evtx_dump_control_run_all_live():
    # is_control_run=True is passed explicitly here, not inferred from the
    # ledger's own `technique` field -- see base.ledger_clear_boundary's
    # docstring for why that field cannot be trusted (the real, committed
    # M0 ledger for an actual completed clear has technique: null).
    records = evtx_dump_adapter.build_canonical_records(
        FIXTURES / "evtx_dump_control_after.xml",
        FIXTURES / "ledger_control_run-001.json",
        scenario_id="tier1-control", run_id="run-001", file_variant="after",
        is_control_run=True,
    )
    assert len(records) == 2
    assert all(r["recovery_status"] == RECOVERY_LIVE for r in records)
    assert {r["header"]["event_record_id"] for r in records} == {10, 20}
    # control run -> no ledgered event should ever be flagged 'missed' either
    assert not any(r["recovery_status"] == RECOVERY_MISSED for r in records)


# ---------------------------------------------------------------------------
# A real clear: one pre-clear record survived in slack (105), one did not
# (100 is absent -> 'missed'), one is ordinary new post-clear activity
# (1794), and the ledger's own 110 is also absent -> 'missed'.
# ---------------------------------------------------------------------------

def test_evtx_dump_cleared_run_classifies_all_three_statuses():
    records = evtx_dump_adapter.build_canonical_records(
        FIXTURES / "evtx_dump_cleared_after.xml",
        FIXTURES / "ledger_cleared_run-001.json",
        scenario_id="fixture-cleared", run_id="run-001", file_variant="after",
    )
    assert _ids_by_status(records, RECOVERY_SLACK) == {105}
    assert _ids_by_status(records, RECOVERY_LIVE) == {1794}
    assert _ids_by_status(records, RECOVERY_MISSED) == {100, 110}


def test_evtx_dump_before_file_always_live_regardless_of_boundary():
    # Using the 'cleared' ledger (boundary=110) but file_variant='before' —
    # the before-capture predates the clear entirely, so nothing in it can
    # be 'recovered from slack' by definition (step 2 of the status rule).
    records = evtx_dump_adapter.build_canonical_records(
        FIXTURES / "evtx_dump_cleared_after.xml",
        FIXTURES / "ledger_cleared_run-001.json",
        scenario_id="fixture-cleared", run_id="run-001", file_variant="before",
    )
    assert all(r["recovery_status"] == RECOVERY_LIVE for r in records)
    # 'missed' records are only ever computed for file_variant == 'after'
    assert not any(r["recovery_status"] == RECOVERY_MISSED for r in records)


def test_velociraptor_matches_evtx_dump_on_same_scenario():
    records = velociraptor_adapter.build_canonical_records(
        FIXTURES / "velociraptor_cleared_after.jsonl",
        FIXTURES / "ledger_cleared_run-001.json",
        scenario_id="fixture-cleared", run_id="run-001", file_variant="after",
    )
    assert _ids_by_status(records, RECOVERY_SLACK) == {105}
    assert _ids_by_status(records, RECOVERY_LIVE) == {1794}
    assert _ids_by_status(records, RECOVERY_MISSED) == {100, 110}
    # content is always empty for this tool — see velociraptor_adapter module docstring
    assert all(r["content"]["event_id"] is None for r in records)


def test_evtxecmd_uses_event_record_id_not_record_number():
    records = evtxecmd_adapter.build_canonical_records(
        FIXTURES / "evtxecmd_cleared_after.json",
        FIXTURES / "ledger_cleared_run-001.json",
        scenario_id="fixture-cleared", run_id="run-001", file_variant="after",
    )
    ids = {r["header"]["event_record_id"] for r in records if r["recovery_status"] != RECOVERY_MISSED}
    # fixture's RecordNumber field is 7 and 1 — if the adapter used that
    # field by mistake, these asserts would fail
    assert ids == {105, 1794}
    assert _ids_by_status(records, RECOVERY_SLACK) == {105}


def test_libevtx_never_emits_per_record_ids():
    # See libevtx_adapter module docstring: this tool's CLI output has no
    # usable per-record ID, so it must never fabricate one.
    records = libevtx_adapter.build_canonical_records(
        FIXTURES / "libevtx_evtxinfo_sample.txt",
        FIXTURES / "ledger_cleared_run-001.json",
        scenario_id="fixture-cleared", run_id="run-001", file_variant="after",
    )
    assert records == []


def test_libevtx_aggregate_counts_still_parse():
    counts = libevtx_adapter.parse_evtxinfo_counts(FIXTURES / "libevtx_evtxinfo_sample.txt")
    assert counts == {"record_count": 2, "recovered_record_count": 0}


def test_null_technique_field_does_not_mask_a_real_clear():
    # Regression test for a real bug found while validating this module
    # against the actual repo (not a hypothetical): the committed M0 ledger
    # for wevtutil-cl-run-001 -- an actual completed clear -- has
    # "technique": null. With is_control_run left at its default (False),
    # the boundary must still be computed from pre_tampering_events; the
    # null technique field must NOT be read as "this was a control run".
    from src.adapters.base import ledger_clear_boundary, load_ledger

    ledger = load_ledger(FIXTURES / "ledger_null_technique_real_clear.json")
    assert ledger["technique"] is None  # confirms the fixture reproduces the real gap
    assert ledger_clear_boundary(ledger) == 1736  # NOT None


def test_non_destructive_technique_relabels_retained_not_cleared():
    # Regression test for the real Invoke-Phant0m finding in
    # docs/A4_VALIDATION_REPORT.md: when the before-file's records are a
    # subset of the after-file's (nothing was ever removed), records that
    # would otherwise read 'recovered-from-slack' must be relabeled
    # 'retained-not-cleared' instead — there is nothing to have recovered.
    records = evtx_dump_adapter.build_canonical_records(
        FIXTURES / "evtx_dump_nondestructive_after.xml",
        FIXTURES / "ledger_cleared_run-001.json",
        scenario_id="fixture-cleared", run_id="run-001", file_variant="after",
        before_output_path=FIXTURES / "evtx_dump_nondestructive_before.xml",
    )
    assert _ids_by_status(records, RECOVERY_RETAINED) == {100, 105, 110}
    assert _ids_by_status(records, RECOVERY_SLACK) == set()  # none should remain mislabeled
    assert _ids_by_status(records, RECOVERY_LIVE) == {1794}
    assert _ids_by_status(records, RECOVERY_MISSED) == set()  # nothing missing either -- consistent


def test_relabeling_is_a_noop_without_a_before_file():
    # Without before_output_path, adapters must NOT guess -- they keep the
    # original 'recovered-from-slack' label rather than assuming either way.
    records = evtx_dump_adapter.build_canonical_records(
        FIXTURES / "evtx_dump_cleared_after.xml",
        FIXTURES / "ledger_cleared_run-001.json",
        scenario_id="fixture-cleared", run_id="run-001", file_variant="after",
    )
    assert _ids_by_status(records, RECOVERY_SLACK) == {105}
    assert _ids_by_status(records, RECOVERY_RETAINED) == set()


def test_ledger_integrity_warning_catches_real_m0_duplicate_bug():
    # Regression test for the real, committed M0 wevtutil-cl-run-001
    # ledger: two distinct marker_ids resolve to the same header_record_id
    # (1698) -- this fixture mirrors that exactly. Classification already
    # handles it correctly via de-duplication (ledger_pretampering_ids
    # returns a set); this test is specifically for the warning surfacing
    # mechanism, so the discrepancy is visible in run logs rather than
    # silently absorbed.
    ledger = load_ledger(FIXTURES / "ledger_duplicate_marker.json")
    warnings = ledger_integrity_warnings(ledger)
    assert len(warnings) == 1
    assert "1698" in warnings[0]
    assert "fixture-0001-logon" in warnings[0] and "fixture-0002-logon" in warnings[0]


def test_missing_output_file_is_empty_not_an_error():
    # A tool crashing/timing out on one run should not take down a whole
    # sweep — every adapter must degrade to an empty list, not raise.
    records = evtx_dump_adapter.build_canonical_records(
        FIXTURES / "does_not_exist.xml",
        FIXTURES / "ledger_cleared_run-001.json",
        scenario_id="fixture-cleared", run_id="run-001", file_variant="after",
    )
    # missing output -> every ledgered pre-tampering event is 'missed'
    assert _ids_by_status(records, RECOVERY_MISSED) == {100, 105, 110}


if __name__ == "__main__":
    # Minimal runner for environments without pytest installed.
    failures = 0
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except AssertionError as e:
            failures += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    sys.exit(1 if failures else 0)
