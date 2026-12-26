"""Marketplaces a company sells on, to fill the NF-e ``intermediary``."""

from __future__ import annotations

from typing import Dict, List, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.invoice import NfeMarketplace, NfeMarketplaceSaveParams


class NfeMarketplaces:
    """``nfeMarketplaces_list``, ``nfeMarketplaces_save``, ``nfeMarketplaces_delete``."""

    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def list(
        self, company_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[List[NfeMarketplace]]:
        return await self._t.request(
            "GET", f"/companies/{seg(company_id)}/nfe-marketplaces", workspace_id=workspace_id
        )

    async def save(
        self,
        company_id: str,
        params: NfeMarketplaceSaveParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[NfeMarketplace]:
        """Save a marketplace; the same CNPJ updates the saved one (up to 30 per company)."""
        return await self._t.request(
            "POST",
            f"/companies/{seg(company_id)}/nfe-marketplaces",
            json=params,
            workspace_id=workspace_id,
        )

    async def remove(
        self, company_id: str, marketplace_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Dict[str, bool]]:
        return await self._t.request(
            "DELETE",
            f"/companies/{seg(company_id)}/nfe-marketplaces/{seg(marketplace_id)}",
            workspace_id=workspace_id,
        )
