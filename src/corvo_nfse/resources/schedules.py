"""Scheduled and recurring invoices (``options.type`` ``SCHEDULE`` / ``RECURRING``).

Schedules answer in snake_case: the keys are passed through as they are.
"""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, Literal, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.customer import Schedule, ScheduleRun, ScheduleUpdateParams

ScheduleStatus = Literal["active", "paused", "completed", "cancelled"]
ScheduleType = Literal["nfse", "nfe"]


class Schedules:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    @staticmethod
    def _query(
        status: Optional[ScheduleStatus],
        company_id: Optional[str],
        limit: Optional[int],
        cursor: Optional[str],
        type: Optional[ScheduleType] = None,
    ) -> Dict[str, Any]:
        return {
            "status": status,
            "companyId": company_id,
            "type": type,
            "limit": limit,
            "cursor": cursor,
        }

    async def list(
        self,
        *,
        status: Optional[ScheduleStatus] = None,
        company_id: Optional[str] = None,
        type: Optional[ScheduleType] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """One page of schedules. ``type`` is ``nfse`` or ``nfe`` (both when left out)."""
        return await self._t.list_page(
            "/schedules",
            self._query(status, company_id, limit, cursor, type),
            workspace_id=workspace_id,
        )

    def iterate(
        self,
        *,
        status: Optional[ScheduleStatus] = None,
        company_id: Optional[str] = None,
        type: Optional[ScheduleType] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[Schedule]:
        """Yield every schedule across pages (raises on a page failure)."""
        return self._t.iterate(
            "/schedules",
            self._query(status, company_id, limit, cursor, type),
            workspace_id=workspace_id,
        )

    async def get(
        self, schedule_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Schedule]:
        return await self._t.request(
            "GET", f"/schedules/{seg(schedule_id)}", workspace_id=workspace_id
        )

    async def update(
        self, schedule_id: str, params: ScheduleUpdateParams, *, workspace_id: Optional[str] = None
    ) -> Result[Schedule]:
        """Change a schedule; applies to the next runs only."""
        return await self._t.request(
            "PATCH", f"/schedules/{seg(schedule_id)}", json=params, workspace_id=workspace_id
        )

    async def pause(
        self, schedule_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Schedule]:
        return await self._t.request(
            "POST", f"/schedules/{seg(schedule_id)}/pause", workspace_id=workspace_id
        )

    async def resume(
        self, schedule_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Schedule]:
        """Resume a paused schedule at its next occurrence."""
        return await self._t.request(
            "POST", f"/schedules/{seg(schedule_id)}/resume", workspace_id=workspace_id
        )

    async def cancel(
        self, schedule_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Schedule]:
        """Cancel a schedule (final)."""
        return await self._t.request(
            "POST", f"/schedules/{seg(schedule_id)}/cancel", workspace_id=workspace_id
        )

    async def list_runs(
        self,
        schedule_id: str,
        *,
        type: Optional[ScheduleType] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """Log of every attempt to run the schedule, newest first."""
        return await self._t.list_page(
            f"/schedules/{seg(schedule_id)}/runs",
            {"type": type, "limit": limit, "cursor": cursor},
            workspace_id=workspace_id,
        )

    def iterate_runs(
        self,
        schedule_id: str,
        *,
        type: Optional[ScheduleType] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[ScheduleRun]:
        return self._t.iterate(
            f"/schedules/{seg(schedule_id)}/runs",
            {"type": type, "limit": limit, "cursor": cursor},
            workspace_id=workspace_id,
        )
