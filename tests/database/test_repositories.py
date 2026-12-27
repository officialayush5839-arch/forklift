"""PH-06 MOD-REPO repository tests (TEST-UNIT-REPO-01)."""

from pathlib import Path

import numpy as np
import pytest

from app.database import DatabaseError, EventRepo, OperatorRepo, SQLiteDatabase, TemplateRepo


def _vec_bytes(seed: int) -> bytes:
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(128,)).astype(np.float32)
    v = (v / np.linalg.norm(v)).astype(np.float32)
    return v.tobytes()


def test_unbounded_operators_and_permanent_id_non_reuse(tmp_path: Path) -> None:
    """Verify > 4 operators (25), Removed template purge, idempotent removal, and ID non-reuse."""
    db = SQLiteDatabase(str(tmp_path / "repo.db"))
    db.initialize()
    ops = OperatorRepo(db)
    tpls = TemplateRepo(db)

    created_ids = [
        ops.create_operator(
            f"Operator {i}",
            consent_recorded=True,
            consent_version="v1",
            consent_purpose="auth",
        ).operator_id
        for i in range(25)
    ]
    assert len(set(created_ids)) == 25

    target_id = created_ids[0]
    tpls.add_templates(target_id, [_vec_bytes(1), _vec_bytes(2)], "m1", "align_5pt_112_v1")
    assert len(tpls.get_templates_for_operator(target_id)) == 2

    deleted = ops.delete_templates_and_mark_removed(target_id)
    assert deleted == 2
    assert tpls.get_templates_for_operator(target_id) == []
    assert ops.get_operator(target_id).status == "Removed"

    # Idempotent repeat removal
    assert ops.delete_templates_and_mark_removed(target_id) == 0

    # Permanent ID cannot be reused or reactivated
    with pytest.raises(DatabaseError):
        ops.create_operator("Reuse Attempt", consent_recorded=True, operator_id=target_id)
    with pytest.raises(DatabaseError):
        ops.update_status(target_id, "Active")

    db.close()


def test_inactive_retained_in_gallery_and_version_mismatch_counted(tmp_path: Path) -> None:
    """Verify Active & Inactive templates retained in gallery and version mismatch counted."""
    db = SQLiteDatabase(str(tmp_path / "gallery.db"))
    db.initialize()
    ops = OperatorRepo(db)
    tpls = TemplateRepo(db)
    events = EventRepo(db)

    op_act = ops.create_operator("Active Op", consent_recorded=True)
    op_inact = ops.create_operator("Inactive Op", consent_recorded=True)
    op_pend = ops.create_operator("Pending Op", consent_recorded=True)
    ops.update_status(op_act.operator_id, "Active")
    ops.update_status(op_inact.operator_id, "Inactive")

    tpls.add_templates(op_act.operator_id, [_vec_bytes(10)], "sface-v1", "align_5pt_112_v1")
    tpls.add_templates(op_inact.operator_id, [_vec_bytes(11)], "sface-v1", "align_5pt_112_v1")
    tpls.add_templates(op_pend.operator_id, [_vec_bytes(12)], "sface-v1", "align_5pt_112_v1")

    gallery = tpls.get_all_enrolled_templates("sface-v1", "align_5pt_112_v1")
    returned_ops = {g.operator_id: g.operator_status for g in gallery}
    assert returned_ops == {
        op_act.operator_id: "Active",
        op_inact.operator_id: "Inactive",
    }

    # Version mismatch count when model_version changes
    assert tpls.count_mismatched_templates("sface-v2", "align_5pt_112_v1") == 2

    ev = events.log_system_event("MOD-REPO", "INFO", "TEST_EV", "logged")
    assert events.list_system_events(limit=5)[0].event_id == ev.event_id
    db.close()
