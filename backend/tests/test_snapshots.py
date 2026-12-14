import importlib.util
import os
import sys
import types

# Stub ORM models so snapshot helpers can be unit-tested without SQLAlchemy/DB.
if "backend.app.models.dataset" not in sys.modules:
    sys.modules.setdefault("backend", types.ModuleType("backend"))
    sys.modules.setdefault("backend.app", types.ModuleType("backend.app"))
    sys.modules.setdefault("backend.app.models", types.ModuleType("backend.app.models"))
    ds_mod = types.ModuleType("backend.app.models.dataset")
    ds_mod.Dataset = object
    pr_mod = types.ModuleType("backend.app.models.prompt")
    pr_mod.Prompt = object
    sys.modules["backend.app.models.dataset"] = ds_mod
    sys.modules["backend.app.models.prompt"] = pr_mod

_SNAPSHOTS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "app",
    "core",
    "snapshots.py",
)
_SPEC = importlib.util.spec_from_file_location("snapshots", _SNAPSHOTS_PATH)
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)
build_evaluation_snapshot = _MOD.build_evaluation_snapshot
snapshots_are_compatible = _MOD.snapshots_are_compatible


def _make_dataset():
    tc = types.SimpleNamespace(
        id=1,
        question="What is 2+2?",
        ground_truth="4",
        category="math",
        meta_data=None,
    )
    return types.SimpleNamespace(
        id=10,
        name="sample",
        version="1.0",
        category="math",
        test_cases=[tc],
    )


def test_models_are_deduplicated_and_sorted():
    ds = _make_dataset()
    snap_dup = build_evaluation_snapshot(ds, None, ["gpt-4o", "claude-3", "gpt-4o"])
    snap_uniq = build_evaluation_snapshot(ds, None, ["claude-3", "gpt-4o"])
    assert snap_dup["models"] == ["claude-3", "gpt-4o"]
    assert snapshots_are_compatible(snap_dup, snap_uniq) is True


def test_schema_version_mismatch_is_incompatible():
    ds = _make_dataset()
    snap_a = build_evaluation_snapshot(ds, None, ["gpt-4o"])
    snap_b = build_evaluation_snapshot(ds, None, ["gpt-4o"])
    snap_b["schema_version"] = "2"
    assert snapshots_are_compatible(snap_a, snap_b) is False


if __name__ == "__main__":
    test_models_are_deduplicated_and_sorted()
    test_schema_version_mismatch_is_incompatible()
    print("All snapshot tests passed.")
