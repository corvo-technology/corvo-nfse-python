"""Billing resource — plan, usage."""

from __future__ import annotations

from typing import Optional

from ..error import Result
from ..transport import Transport
from ..types.billing import BillingPlanResponse, QuotaStatus


class Billing:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def plan(self, *, workspace_id: Optional[str] = None) -> Result[BillingPlanResponse]:
        """Plan, subscription and usage (snake_case). 404 ``NO_PLAN_ASSIGNED`` without a plan."""
        return await self._t.request("GET", "/billing/plan", workspace_id=workspace_id)

    async def usage(self, *, workspace_id: Optional[str] = None) -> Result[QuotaStatus]:
        return await self._t.request("GET", "/billing/usage", workspace_id=workspace_id)
