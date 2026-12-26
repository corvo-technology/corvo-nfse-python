"""Customers (saved tomadores) and the CNPJ registry lookup."""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.customer import CnpjProfile, CustomerUpdateParams, SavedCustomer


class Customers:
    """``customers_search``, ``customers_get``, ``customers_update``, ``customers_delete``."""

    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def search(
        self,
        *,
        search: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """List saved customers, most recently used first.

        ``search`` is part of the name or e-mail, or the start of the CPF, CNPJ or NIF. The cursor is the
        offset of the next page: pass it back untouched.
        """
        return await self._t.list_page(
            "/customers",
            {"search": search, "limit": limit, "cursor": cursor},
            workspace_id=workspace_id,
        )

    def iterate(
        self,
        *,
        search: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[SavedCustomer]:
        """Yield every saved customer across pages (raises on a page failure)."""
        return self._t.iterate(
            "/customers",
            {"search": search, "limit": limit, "cursor": cursor},
            workspace_id=workspace_id,
        )

    async def get(
        self, tax_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[SavedCustomer]:
        """A saved customer by CPF, CNPJ (may be alphanumeric) or ``id`` (customer abroad)."""
        return await self._t.request("GET", f"/customers/{seg(tax_id)}", workspace_id=workspace_id)

    async def update(
        self, tax_id: str, params: CustomerUpdateParams, *, workspace_id: Optional[str] = None
    ) -> Result[SavedCustomer]:
        """Correct a saved customer, found by CPF, CNPJ or ``id`` (customer abroad)."""
        return await self._t.request(
            "PATCH", f"/customers/{seg(tax_id)}", json=params, workspace_id=workspace_id
        )

    async def remove(
        self, tax_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Dict[str, bool]]:
        """Forget a saved customer (CPF, CNPJ or ``id``). Issued invoices are not changed."""
        return await self._t.request(
            "DELETE", f"/customers/{seg(tax_id)}", workspace_id=workspace_id
        )


class Cnpj:
    """``cnpj_lookup``."""

    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def lookup(self, cnpj: str, *, workspace_id: Optional[str] = None) -> Result[CnpjProfile]:
        """Registration data of a CNPJ (digits). Errors: ``CNPJ_INVALID``, ``CNPJ_LOOKUP_UNAVAILABLE``."""
        return await self._t.request("GET", f"/cnpj/{seg(cnpj)}", workspace_id=workspace_id)
