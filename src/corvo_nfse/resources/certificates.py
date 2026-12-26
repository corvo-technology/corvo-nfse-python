"""Certificates resource: the certificate of a company and the office (proxy) certificates."""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.certificate import Certificate, ProxyCertificate, ReplacedProxyCertificate


def _form(file: bytes, password: str, file_name: str) -> Dict[str, Any]:
    return {
        "files": {"file": (file_name, file, "application/x-pkcs12")},
        "data": {"password": password},
    }


class Certificates:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def upload(
        self,
        company_id: str,
        file: bytes,
        password: str,
        file_name: str = "certificate.p12",
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[Certificate]:
        """Upload a PKCS#12 certificate (max 50 KiB). The SDK builds the form."""
        return await self._t.request_form(
            "POST",
            f"/companies/{company_id}/certificates",
            **_form(file, password, file_name),
            workspace_id=workspace_id,
        )

    async def list(
        self,
        company_id: str,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        query: Dict[str, Any] = {"limit": limit, "cursor": cursor}
        return await self._t.list_page(
            f"/companies/{company_id}/certificates", query, workspace_id=workspace_id
        )

    async def remove(
        self, company_id: str, certificate_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[None]:
        return await self._t.request(
            "DELETE",
            f"/companies/{company_id}/certificates/{certificate_id}",
            workspace_id=workspace_id,
        )

    async def list_office(
        self,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """One page of the office certificates (``ProxyCertificate`` items)."""
        return await self._t.list_page(
            "/certificates", {"limit": limit, "cursor": cursor}, workspace_id=workspace_id
        )

    def iterate_office(
        self,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[ProxyCertificate]:
        """Yield every office certificate across pages (raises on a page failure)."""
        return self._t.iterate(
            "/certificates", {"limit": limit, "cursor": cursor}, workspace_id=workspace_id
        )

    async def upload_office(
        self,
        file: bytes,
        password: str,
        file_name: str = "certificate.p12",
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[ProxyCertificate]:
        """Upload an office certificate (PKCS#12). Needs the office mode on."""
        return await self._t.request_form(
            "POST", "/certificates", **_form(file, password, file_name), workspace_id=workspace_id
        )

    async def replace_office(
        self,
        certificate_id: str,
        file: bytes,
        password: str,
        file_name: str = "certificate.p12",
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[ReplacedProxyCertificate]:
        """Replace an office certificate and move its companies to the new one.

        ``data["holderChanged"]`` says the holder is another one: check the power of attorney.
        """
        return await self._t.request_form(
            "POST",
            f"/certificates/{seg(certificate_id)}/replace",
            **_form(file, password, file_name),
            workspace_id=workspace_id,
        )

    async def remove_office(
        self, certificate_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[None]:
        """Remove an office certificate. ``ERROR_CERTIFICATE_IN_USE`` while companies use it."""
        return await self._t.request(
            "DELETE", f"/certificates/{seg(certificate_id)}", workspace_id=workspace_id
        )
