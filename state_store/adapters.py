"""Adapters presenting the strategy-framework linked-order store shapes.

Local Protocol copies mirror strategy_framework.linked_orders.protocols (LinkedGroupStore,
GroupIdHighWaterStore, GroupIdAllocator); nothing from strategy_framework is imported.
`GroupId` is a plain `int` alias in SF as well, and 0 is a valid id.
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

from state_store._common import check_int

# Runtime imports (not TYPE_CHECKING) so typing.get_type_hints(StateStoreViews) resolves.
from state_store.protocols import DurableCounter, RecordStore  # noqa: TC001

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

GroupId = int


@runtime_checkable
class LinkedGroupStore[TRecord](Protocol):
    @property
    def durable(self) -> bool: ...

    def save(self, record: TRecord) -> None: ...

    def load_all(self) -> Sequence[TRecord]: ...

    def delete(self, group_id: GroupId) -> None: ...


@runtime_checkable
class GroupIdHighWaterStore(Protocol):
    def load_group_id_hwm(self) -> GroupId | None: ...

    def save_group_id_hwm(self, group_id: GroupId) -> None: ...


@runtime_checkable
class GroupIdAllocator(Protocol):
    async def reserve_group_id(self) -> GroupId: ...


class LinkedGroupStoreAdapter[TRecord]:
    """Group records in a RecordStore collection, keyed by `str(group_id)`.

    The codec (`to_dict`/`from_dict`) is injected by the composition layer.
    """

    def __init__(
        self,
        store: RecordStore,
        *,
        to_dict: Callable[[TRecord], dict[str, Any]],
        from_dict: Callable[[dict[str, Any]], TRecord],
        group_id_of: Callable[[TRecord], GroupId],
        collection: str = "linked_groups",
    ) -> None:
        self._store = store
        self._to_dict = to_dict
        self._from_dict = from_dict
        self._group_id_of = group_id_of
        self._collection = collection

    @property
    def durable(self) -> bool:
        return self._store.durable

    def save(self, record: TRecord) -> None:
        key = str(self._group_id_of(record))
        self._store.save(self._collection, key, self._to_dict(record))

    def load_all(self) -> Sequence[TRecord]:
        return [self._from_dict(d) for d in self._store.load_all(self._collection).values()]

    def delete(self, group_id: GroupId) -> None:
        self._store.delete(self._collection, str(group_id))


class GroupIdHighWaterAdapter:
    """High-water mark over a DurableCounter (max-only, durable before return)."""

    def __init__(self, counter: DurableCounter, *, name: str = "linked_group_id") -> None:
        self._counter = counter
        self._name = name
        self.group_id_hwm_durable: bool = counter.durable

    def load_group_id_hwm(self) -> GroupId | None:
        return self._counter.load(self._name)

    def save_group_id_hwm(self, group_id: GroupId) -> None:
        self._counter.advance_to(self._name, group_id)


@runtime_checkable
class StateStoreViews(Protocol):
    """A store exposing a `records` view and a `counters` view (Sqlite/MemoryStateStore)."""

    @property
    def records(self) -> RecordStore: ...

    @property
    def counters(self) -> DurableCounter: ...


class LinkedGroupStateAdapter[TRecord]:
    """One object satisfying both LinkedGroupStore and GroupIdHighWaterStore.

    Use this when strategy-framework runs without `allocator=`: SF detects the high-water
    mark on the store object itself. The split adapters (LinkedGroupStoreAdapter,
    GroupIdHighWaterAdapter, GroupIdAllocatorAdapter) remain for `allocator=` setups.
    Deliberately has no `group_id_hwm_durable` (SF deprecates it and defaults it to True).
    """

    def __init__(
        self,
        state: StateStoreViews,
        *,
        to_dict: Callable[[TRecord], dict[str, Any]],
        from_dict: Callable[[dict[str, Any]], TRecord],
        group_id_of: Callable[[TRecord], GroupId],
        collection: str = "linked_groups",
        name: str = "linked_group_id",
    ) -> None:
        self._records = LinkedGroupStoreAdapter(
            state.records,
            to_dict=to_dict,
            from_dict=from_dict,
            group_id_of=group_id_of,
            collection=collection,
        )
        self._hwm = GroupIdHighWaterAdapter(state.counters, name=name)
        self._durable = state.records.durable and state.counters.durable

    @property
    def durable(self) -> bool:
        return self._durable

    def save(self, record: TRecord) -> None:
        self._records.save(record)

    def load_all(self) -> Sequence[TRecord]:
        return self._records.load_all()

    def delete(self, group_id: GroupId) -> None:
        self._records.delete(group_id)

    def load_group_id_hwm(self) -> GroupId | None:
        return self._hwm.load_group_id_hwm()

    def save_group_id_hwm(self, group_id: GroupId) -> None:
        self._hwm.save_group_id_hwm(group_id)


class GroupIdAllocatorAdapter:
    """Reserves group ids from a DurableCounter off the event loop; errors propagate.

    `max_group_id` is passed as the counter's `ceiling`, so an overflow persists nothing.
    """

    def __init__(
        self,
        counter: DurableCounter,
        *,
        name: str = "linked_group_id",
        max_group_id: int | None = None,
    ) -> None:
        self._counter = counter
        self._name = name
        if max_group_id is not None:
            check_int(max_group_id, "max_group_id")
        self._max = max_group_id

    async def reserve_group_id(self) -> GroupId:
        return await asyncio.to_thread(self._counter.reserve, self._name, 1, self._max)
