"""Company setup: DPS numbering, fiscal profiles and service tax profiles."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.company import (
    DpsNumberingCheck,
    DpsSequence,
    DpsSequenceConfirmParams,
    DpsSequenceSetParams,
    FiscalProfile,
    FiscalProfileUpsertParams,
    ServiceTaxProfile,
    ServiceTaxProfileCreateParams,
    ServiceTaxProfileUpdateParams,
)


class DpsSequences:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def get(
        self, company_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[DpsSequence]:
        return await self._t.request(
            "GET", f"/companies/{seg(company_id)}/dps-sequence", workspace_id=workspace_id
        )

    async def set(
        self, company_id: str, params: DpsSequenceSetParams, *, workspace_id: Optional[str] = None
    ) -> Result[DpsSequence]:
        """Continue the DPS numbering from the last note issued elsewhere.

        ``series`` (1 to 99999) changes only before the company reserves its first DPS number
        (``ERROR_DPS_SERIES_LOCKED``).

        Error ``DPS_NUMBER_BELOW_CURRENT`` when the number is lower than the current one.
        """
        return await self._t.request(
            "PUT",
            f"/companies/{seg(company_id)}/dps-sequence",
            json=params,
            workspace_id=workspace_id,
        )

    async def check(
        self, company_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[DpsNumberingCheck]:
        """Ask the government whether the next DPS numbers (up to 20 in a row) were already used.

        It only reads. ``503`` ``DPS_NUMBERING_CHECK_UNAVAILABLE`` means no answer: try again later.
        """
        return await self._t.request(
            "POST", f"/companies/{seg(company_id)}/dps-sequence/check", workspace_id=workspace_id
        )

    async def confirm(
        self,
        company_id: str,
        params: Optional[DpsSequenceConfirmParams] = None,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[DpsSequence]:
        """Mark the numbering as checked. With ``lastNumber`` it first moves the numbering forward.

        Error ``DPS_NUMBER_BELOW_CURRENT`` when the number is lower than the current one.
        """
        return await self._t.request(
            "POST",
            f"/companies/{seg(company_id)}/dps-sequence/confirm",
            json=params or {},
            workspace_id=workspace_id,
        )


class FiscalProfiles:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def list(
        self, company_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[List[FiscalProfile]]:
        """The fiscal profile history of the company."""
        return await self._t.request(
            "GET", f"/companies/{seg(company_id)}/fiscal-profile", workspace_id=workspace_id
        )

    async def upsert(
        self,
        company_id: str,
        params: FiscalProfileUpsertParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[FiscalProfile]:
        """Create a validity period (idempotent for an identical desired state)."""
        return await self._t.request(
            "PUT",
            f"/companies/{seg(company_id)}/fiscal-profile",
            json=params,
            workspace_id=workspace_id,
        )

    async def approve(
        self, company_id: str, profile_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[FiscalProfile]:
        return await self._t.request(
            "POST",
            f"/companies/{seg(company_id)}/fiscal-profile/{seg(profile_id)}/approve",
            workspace_id=workspace_id,
        )


class ServiceTaxProfiles:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def list(
        self, company_id: str, *, date: Optional[str] = None, workspace_id: Optional[str] = None
    ) -> Result[List[ServiceTaxProfile]]:
        """Profiles effective on ``date`` (``YYYY-MM-DD``; today by default)."""
        return await self._t.request(
            "GET",
            f"/companies/{seg(company_id)}/service-tax-profiles",
            query={"date": date},
            workspace_id=workspace_id,
        )

    async def create(
        self,
        company_id: str,
        params: ServiceTaxProfileCreateParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[ServiceTaxProfile]:
        return await self._t.request(
            "POST",
            f"/companies/{seg(company_id)}/service-tax-profiles",
            json=params,
            workspace_id=workspace_id,
        )

    async def update(
        self,
        company_id: str,
        service_id: str,
        params: ServiceTaxProfileUpdateParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[ServiceTaxProfile]:
        return await self._t.request(
            "PATCH",
            f"/companies/{seg(company_id)}/service-tax-profiles/{seg(service_id)}",
            json=params,
            workspace_id=workspace_id,
        )

    async def remove(
        self, company_id: str, service_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Dict[str, Any]]:
        """Delete an expired profile that was not approved yet."""
        return await self._t.request(
            "DELETE",
            f"/companies/{seg(company_id)}/service-tax-profiles/{seg(service_id)}",
            workspace_id=workspace_id,
        )

    async def approve(
        self, company_id: str, service_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[ServiceTaxProfile]:
        return await self._t.request(
            "POST",
            f"/companies/{seg(company_id)}/service-tax-profiles/{seg(service_id)}/approve",
            workspace_id=workspace_id,
        )
