"""Regression: concrete stores must satisfy StateStoreViews under mypy.

The `pixi run typecheck` task type-checks this file, so a regression to
writable protocol attributes fails CI.
"""

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from state_store import MemoryStateStore, SqliteStateStore
from state_store.adapters import LinkedGroupStateAdapter


@dataclass
class Rec:
    group_id: int


def _to_dict(r: Rec) -> dict[str, Any]:
    return asdict(r)


def _from_dict(d: dict[str, Any]) -> Rec:
    return Rec(**d)


def _group_id_of(r: Rec) -> int:
    return r.group_id


def test_linked_group_state_adapter_accepts_concrete_stores(tmp_path: Path) -> None:
    mem = LinkedGroupStateAdapter(
        MemoryStateStore(), to_dict=_to_dict, from_dict=_from_dict, group_id_of=_group_id_of
    )
    sql_store = SqliteStateStore(tmp_path / "x.db")
    sql = LinkedGroupStateAdapter(
        sql_store, to_dict=_to_dict, from_dict=_from_dict, group_id_of=_group_id_of
    )
    assert mem is not None and sql is not None
    sql_store.close()
