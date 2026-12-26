"""Yearly revenue limit of a MEI company."""

from __future__ import annotations

from typing import Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.company import MeiLimit, MeiManualRevenueParams


class MeiLimits:
    """``meiLimit_get``, ``meiLimit_setManualRevenue``."""

    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def get(
        self, company_id: str, *, year: Optional[int] = None, workspace_id: Optional[str] = None
    ) -> Result[MeiLimit]:
        """Limit, revenue and ``status`` of a ``year`` (the current one when left out).

        A company that is not MEI answers only ``applicable: False`` and ``year``.
        """
        return await self._t.request(
            "GET",
            f"/companies/{seg(company_id)}/mei-limit",
            query={"year": year},
            workspace_id=workspace_id,
        )

    async def set_manual_revenue(
        self, company_id: str, params: MeiManualRevenueParams, *, workspace_id: Optional[str] = None
    ) -> Result[MeiLimit]:
        """Set what was billed outside Corvo in ``params["year"]`` (``amount`` 0 clears it)."""
        return await self._t.request(
            "PUT",
            f"/companies/{seg(company_id)}/mei-limit/manual-revenue",
            json=params,
            workspace_id=workspace_id,
        )
