"""Favorite services and products of a company."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.company import ServiceFavorite, ServiceFavoriteCreateParams, ServiceFavoriteKind


class ServiceFavorites:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def list(
        self,
        company_id: str,
        *,
        kind: Optional[ServiceFavoriteKind] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[List[ServiceFavorite]]:
        """Saved services (default) or, with ``kind="product"``, saved products for NF-e / NFC-e items."""
        return await self._t.request(
            "GET",
            f"/companies/{seg(company_id)}/service-favorites",
            query={"kind": kind},
            workspace_id=workspace_id,
        )

    async def create(
        self,
        company_id: str,
        params: ServiceFavoriteCreateParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[ServiceFavorite]:
        """Save a service, or a product with ``kind="product"`` (needs ``ncm``, ``unitPrice``)."""
        return await self._t.request(
            "POST",
            f"/companies/{seg(company_id)}/service-favorites",
            json=params,
            workspace_id=workspace_id,
        )

    async def remove(
        self, company_id: str, favorite_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Dict[str, Any]]:
        return await self._t.request(
            "DELETE",
            f"/companies/{seg(company_id)}/service-favorites/{seg(favorite_id)}",
            workspace_id=workspace_id,
        )
