"""Companies resource — create, create_batch, get, update, remove, list, iterate, NF-e settings."""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, List, Literal, Optional, Union

from ..error import Result
from ..transport import Transport, seg
from ..types.company import (
    Company,
    CompanyBatchItem,
    CompanyBatchResult,
    CompanyCreateParams,
    CompanyUpdateParams,
    ProxyStatus,
)
from ..types.invoice import NfeSettings, NfeSettingsUpdateParams


def _query(
    limit: Optional[int], cursor: Optional[str], proxy_status: Union[ProxyStatus, str, None]
) -> Dict[str, Any]:
    return {"limit": limit, "cursor": cursor, "proxyStatus": proxy_status}


class Companies:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def create(
        self, params: CompanyCreateParams, *, workspace_id: Optional[str] = None
    ) -> Result[Company]:
        return await self._t.request("POST", "/companies", json=params, workspace_id=workspace_id)

    async def create_batch(
        self,
        items: List[CompanyBatchItem],
        *,
        certificate_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[CompanyBatchResult]:
        """Register up to 100 companies from their CNPJ. Needs the office mode on.

        The call succeeds even when rows fail: check ``status`` (``created``, ``exists`` or
        ``error``, with ``code``) of each of ``data["results"]``, which keep the order of ``items``.
        ``certificate_id`` is the office certificate every company of the call will issue with.
        """
        body: Dict[str, Any] = {"items": items}
        if certificate_id is not None:
            body["certificateId"] = certificate_id
        return await self._t.request(
            "POST", "/companies/batch", json=body, workspace_id=workspace_id
        )

    async def list(
        self,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        proxy_status: Union[ProxyStatus, str, None] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """One page of companies. ``proxy_status`` filters by the office-mode power of attorney."""
        return await self._t.list_page(
            "/companies", _query(limit, cursor, proxy_status), workspace_id=workspace_id
        )

    def iterate(
        self,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        proxy_status: Union[ProxyStatus, str, None] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[Company]:
        """Yield every company across pages.

        Raises :class:`~corvo_nfse.CorvoApiError` on a page failure — the one
        documented exception to the never-raise rule.
        """
        return self._t.iterate(
            "/companies", _query(limit, cursor, proxy_status), workspace_id=workspace_id
        )

    async def get(self, company_id: str, *, workspace_id: Optional[str] = None) -> Result[Company]:
        return await self._t.request("GET", f"/companies/{company_id}", workspace_id=workspace_id)

    async def update(
        self, company_id: str, params: CompanyUpdateParams, *, workspace_id: Optional[str] = None
    ) -> Result[Company]:
        return await self._t.request(
            "PATCH", f"/companies/{company_id}", json=params, workspace_id=workspace_id
        )

    async def remove(self, company_id: str, *, workspace_id: Optional[str] = None) -> Result[None]:
        return await self._t.request(
            "DELETE", f"/companies/{company_id}", workspace_id=workspace_id
        )

    async def get_nfe_settings(
        self,
        company_id: str,
        *,
        check: Optional[Literal["sefaz"]] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[NfeSettings]:
        """NF-e / NFC-e settings of the company and ``missing``, what it still lacks to issue.

        ``check="sefaz"`` asks the SEFAZ "Consulta Cadastro" now to fill ``readiness``.
        """
        return await self._t.request(
            "GET",
            f"/companies/{seg(company_id)}/nfe-settings",
            query={"check": check},
            workspace_id=workspace_id,
        )

    async def update_nfe_settings(
        self,
        company_id: str,
        params: NfeSettingsUpdateParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[NfeSettings]:
        """Set the NF-e settings (state registration, series, CSOSN, ``pCredSN``...).

        Fields left out take their defaults. The saved IE is checked at the SEFAZ: a refusal comes as
        ``registrationWarning``, never as an error.
        """
        return await self._t.request(
            "PUT",
            f"/companies/{seg(company_id)}/nfe-settings",
            json=params,
            workspace_id=workspace_id,
        )
