from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Callable, Iterable, Sequence

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
STATUS_PENDING = "未領取"
STATUS_PICKED_UP = "已領取"

ParcelRow = Sequence


class FilterStrategy(ABC):
    """篩選策略介面（Strategy Pattern）。"""

    @abstractmethod
    def apply(
        self,
        parcels: Iterable[ParcelRow],
        now: datetime,
        overdue_days: int,
    ) -> list[ParcelRow]:
        raise NotImplementedError


class AllParcelsStrategy(FilterStrategy):
    def apply(self, parcels, now, overdue_days):
        return list(parcels)


class PendingParcelsStrategy(FilterStrategy):
    def apply(self, parcels, now, overdue_days):
        return [p for p in parcels if p[6] == STATUS_PENDING]


class PickedUpParcelsStrategy(FilterStrategy):
    def apply(self, parcels, now, overdue_days):
        return [p for p in parcels if p[6] == STATUS_PICKED_UP]


class OverdueParcelsStrategy(FilterStrategy):
    def apply(self, parcels, now, overdue_days):
        return [
            p for p in parcels
            if ParcelManager.is_overdue(p, now=now, overdue_days=overdue_days)
        ]


class ParcelManager:
    """封裝包裹統計、逾期判定、重複檢查與策略篩選。"""

    def __init__(self, db, overdue_days: int = 3) -> None:
        self.db = db
        self.overdue_days = overdue_days
        self.strategies: dict[str, FilterStrategy] = {
            "all": AllParcelsStrategy(),
            "pending": PendingParcelsStrategy(),
            "picked_up": PickedUpParcelsStrategy(),
            "overdue": OverdueParcelsStrategy(),
        }

    @staticmethod
    def is_overdue(
        parcel: ParcelRow,
        now: datetime | None = None,
        overdue_days: int = 3,
    ) -> bool:
        if len(parcel) < 7 or parcel[6] != STATUS_PENDING:
            return False
        raw_time = parcel[5]
        if not raw_time:
            return False
        try:
            arrival = datetime.strptime(str(raw_time), DATETIME_FORMAT)
        except ValueError:
            return False
        ref_now = now or datetime.now()
        return (ref_now - arrival) >= timedelta(days=overdue_days)

    def summarize(
        self,
        parcels: Iterable[ParcelRow],
        now: datetime | None = None,
    ) -> dict[str, int]:
        rows = list(parcels)
        ref_now = now or datetime.now()
        total = len(rows)
        picked_up = sum(1 for p in rows if p[6] == STATUS_PICKED_UP)
        pending = sum(1 for p in rows if p[6] == STATUS_PENDING)
        overdue = sum(
            1 for p in rows
            if self.is_overdue(p, now=ref_now, overdue_days=self.overdue_days)
        )
        return {
            "total": total,
            "picked_up": picked_up,
            "pending": pending,
            "overdue": overdue,
        }

    def filter_parcels(
        self,
        parcels: Iterable[ParcelRow],
        mode: str,
        now: datetime | None = None,
    ) -> list[ParcelRow]:
        strategy = self.strategies.get(mode, self.strategies["all"])
        return strategy.apply(parcels, now or datetime.now(), self.overdue_days)

    def is_duplicate_tracking(self, tracking: str) -> bool:
        target = tracking.strip()
        if not target:
            return False
        if hasattr(self.db, "tracking_exists"):
            return bool(self.db.tracking_exists(target))
        all_rows = self.db.get_all_parcels()
        return any(str(row[4]).strip() == target for row in all_rows)

    def sort_rows(
        self,
        parcels: Iterable[ParcelRow],
        key_fn: Callable[[ParcelRow], object],
        reverse: bool = False,
    ) -> list[ParcelRow]:
        return sorted(list(parcels), key=lambda row: key_fn(row), reverse=reverse)