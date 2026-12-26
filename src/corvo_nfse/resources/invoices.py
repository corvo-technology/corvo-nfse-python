"""Invoices resource: NFS-e, NF-e (model 55) and NFC-e (model 65) on the same routes.

create, create_batch, calculate, validate, get, get_by_external_id, list, iterate, events, pdf, xml,
download_url, send_email, cancel, substitute, overview, review and, for NF-e / NFC-e, resubmit,
discard, sync, correct, create_inutilization, list_inutilizations, number_gaps.
"""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, List, Literal, Optional, Union, overload

from ..error import Result
from ..transport import DownloadedFile, Transport, seg
from ..types.invoice import (
    Invoice,
    InvoiceBatchItem,
    InvoiceBatchSummary,
    InvoiceCalculation,
    InvoiceCancelParams,
    InvoiceCreateParams,
    InvoiceCreateResult,
    InvoiceDocument,
    InvoiceDownloadUrl,
    InvoiceEmailResult,
    InvoiceIssueParams,
    InvoiceOrigin,
    InvoiceOverview,
    InvoiceReviewParams,
    InvoiceReviewResult,
    InvoiceStatus,
    InvoiceSubstituteParams,
    InvoiceType,
    Nfe,
    NfeAccepted,
    NfeCancelParams,
    NfeCorrectionParams,
    NfeEvent,
    NfeInutilization,
    NfeInutilizationParams,
    NfeInvoiceParams,
    NfeNumberGap,
    NfeValidateParams,
    NfeValidation,
    ProductCalculateParams,
    ProductCalculation,
)


class Invoices:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def create(
        self,
        params: Union[InvoiceIssueParams, InvoiceCreateParams],
        *,
        idempotency_key: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[InvoiceCreateResult]:
        """Issue an invoice, or schedule one. Answers ``202``.

        ``params["type"]`` picks the kind: ``"nfse"`` (the default when left out), ``"nfe"`` (goods,
        model 55) or ``"nfce"`` (sale to the final consumer, model 65). For an NF-e or NFC-e
        ``data`` is a :class:`NfeAccepted` (``{type, id, status}``; ``replayed`` is ``True`` on a
        repeated ``idempotency_key``), and a NFC-e issued off-line answers ``201`` with a
        :class:`~corvo_nfse.types.models.NfceOfflineAccepted` (signed XML, QR Code and PDF at once).
        NF-e and NFC-e work in homologation (test key) only for now; a live key answers
        ``NFE_PRODUCTION_DISABLED``.

        A sale on a marketplace takes ``intermediary`` (and ``indPres``) in the NF-e body. A MEI
        above its yearly limit gets ``warnings``; the note is issued anyway.

        ``data`` is an :class:`Invoice` (``queued``) for ``options.type`` ``IMMEDIATE`` (the default)
        and a :class:`~corvo_nfse.types.models.Schedule` (snake_case fields) for ``SCHEDULE`` and
        ``RECURRING``: the note only exists when the schedule runs. Follow it with
        ``corvo.schedules.list_runs()``. Check ``"kind" in data`` (or ``"status" in data`` with
        ``"company_id" in data``) to tell them apart.
        """
        return await self._t.request(
            "POST",
            "/invoices",
            json=params,
            idempotency_key=idempotency_key,
            workspace_id=workspace_id,
        )

    async def create_batch(
        self, invoices: List[InvoiceBatchItem], *, workspace_id: Optional[str] = None
    ) -> Result[InvoiceBatchSummary]:
        """Issue 1 to 50 invoices in one call, for one company or several.

        Items are checked one by one: valid ones are saved together, invalid ones come back
        ``rejected`` and are not saved. Match ``results[i]["index"]`` to the item you sent, fix only
        the rejected ones and send them again. Send an ``idempotencyKey`` per item: the
        ``Idempotency-Key`` header is not used by this route.
        """
        return await self._t.request(
            "POST", "/invoices/batches", json={"invoices": invoices}, workspace_id=workspace_id
        )

    @overload
    async def calculate(
        self, params: ProductCalculateParams, *, workspace_id: Optional[str] = None
    ) -> Result[ProductCalculation]: ...

    @overload
    async def calculate(
        self, params: InvoiceCreateParams, *, workspace_id: Optional[str] = None
    ) -> Result[InvoiceCalculation]: ...

    async def calculate(
        self,
        params: Union[ProductCalculateParams, InvoiceCreateParams],
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[Any]:
        """Estimate the taxes of an invoice without issuing, storing or charging anything.

        A fiscal gap is not an error: the result has ``status == "blocked"``. With
        ``params["type"]`` ``"nfe"`` or ``"nfce"`` (a ``ProductCalculateParams``) the answer is a
        ``ProductCalculation`` (items with ``icmsSn``, ``approximateTaxes``, ``ibsCbs``, ``warnings``
        and ``totals``) instead of the NFS-e ``InvoiceCalculation``.
        """
        return await self._t.request(
            "POST", "/invoices/calculate", json=params, workspace_id=workspace_id
        )

    async def validate(
        self,
        params: NfeValidateParams,
        *,
        include_xml: Optional[bool] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[NfeValidation]:
        """Dry-run of an NF-e or NFC-e (same body as :meth:`create`): nothing is saved or sent.

        ``data`` has ``accessKeyPreview`` (and ``xml`` with ``include_xml=True``). Problems come
        as a ``422`` error with every issue in ``details`` (``NFE_VALIDATION_FAILED``).
        """
        return await self._t.request(
            "POST",
            "/invoices/validate",
            json=params,
            query={"includeXml": include_xml},
            workspace_id=workspace_id,
        )

    async def get(
        self, invoice_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[InvoiceDocument]:
        """One note. An NF-e or NFC-e carries ``type`` (``"nfe"`` / ``"nfce"``); an NFS-e has none."""
        return await self._t.request(
            "GET", f"/invoices/{seg(invoice_id)}", workspace_id=workspace_id
        )

    async def get_by_external_id(
        self, external_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[InvoiceDocument]:
        """Find a note by the ``externalId`` you sent, across NFS-e, NF-e and NFC-e.

        ``404`` when none has it; ``409`` ``EXTERNAL_ID_AMBIGUOUS`` (``error.details`` lists the matches: ``{id, type, status, createdAt}``) when more
        than one does.
        """
        return await self._t.request(
            "GET", f"/invoices/external/{seg(external_id)}", workspace_id=workspace_id
        )

    async def list(
        self,
        *,
        companyId: Optional[str] = None,
        status: Optional[InvoiceStatus] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        externalId: Optional[str] = None,
        customerTaxId: Optional[str] = None,
        type: Optional[InvoiceType] = None,
        origin: Optional[InvoiceOrigin] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """One page of notes. ``type`` is ``nfse`` (default), ``nfe``, ``nfce`` or ``all``.

        ``type="all"`` lists the three kinds as short ``InvoiceSummary`` items; with it, ``origin``
        may be ``integration``, ``schedule`` or ``import`` (``dashboard`` and ``api`` are NFS-e only).
        """
        return await self._t.list_page(
            "/invoices",
            self._list_query(
                companyId=companyId,
                status=status,
                from_=from_,
                to=to,
                externalId=externalId,
                customerTaxId=customerTaxId,
                type=type,
                origin=origin,
                limit=limit,
                cursor=cursor,
            ),
            workspace_id=workspace_id,
        )

    def iterate(
        self,
        *,
        companyId: Optional[str] = None,
        status: Optional[InvoiceStatus] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        externalId: Optional[str] = None,
        customerTaxId: Optional[str] = None,
        type: Optional[InvoiceType] = None,
        origin: Optional[InvoiceOrigin] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[Any]:
        """Yield every invoice across pages.

        Raises :class:`~corvo_nfse.CorvoApiError` on a page failure.
        """
        return self._t.iterate(
            "/invoices",
            self._list_query(
                companyId=companyId,
                status=status,
                from_=from_,
                to=to,
                externalId=externalId,
                customerTaxId=customerTaxId,
                type=type,
                origin=origin,
                limit=limit,
                cursor=cursor,
            ),
            workspace_id=workspace_id,
        )

    async def events(
        self,
        invoice_id: str,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """Status transitions of a note. For an NF-e or NFC-e the entries are
        :class:`~corvo_nfse.types.models.NfeTimelineEntry` (oldest first, no pagination)."""
        return await self._t.list_page(
            f"/invoices/{invoice_id}/events",
            {"limit": limit, "cursor": cursor},
            workspace_id=workspace_id,
        )

    async def pdf(
        self,
        invoice_id: str,
        *,
        layout: Optional[Literal["80mm", "a4"]] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[DownloadedFile]:
        """The PDF (DANFSe, DANFE or DANFCE). ``layout`` is for a NFC-e only: ``80mm`` (default) or ``a4``.

        ``409`` ``DOCUMENTS_NOT_READY`` until the documents are ready.
        """
        return await self._t.request_raw(
            "GET",
            f"/invoices/{invoice_id}/pdf",
            query={"layout": layout},
            workspace_id=workspace_id,
        )

    async def xml(
        self, invoice_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[DownloadedFile]:
        return await self._t.request_raw(
            "GET", f"/invoices/{invoice_id}/xml", workspace_id=workspace_id
        )

    async def download_url(
        self,
        invoice_id: str,
        format: Literal["pdf", "xml"] = "pdf",
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[InvoiceDownloadUrl]:
        return await self._t.request(
            "POST",
            f"/invoices/{invoice_id}/download-url",
            json={"format": format},
            workspace_id=workspace_id,
        )

    async def send_email(
        self,
        invoice_id: str,
        *,
        email: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[InvoiceEmailResult]:
        """Request the invoice e-mail. ``email`` sends to another address than the customer's."""
        return await self._t.request(
            "POST",
            f"/invoices/{invoice_id}/email",
            json={"email": email} if email else None,
            idempotency_key=idempotency_key,
            workspace_id=workspace_id,
        )

    async def substitute(
        self,
        invoice_id: str,
        params: InvoiceSubstituteParams,
        *,
        idempotency_key: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Invoice]:
        """Replace an authorized invoice with a corrected one. Answers ``202`` with the new invoice.

        Only ``description`` (why), ``service.description``, ``purchaseOrder`` and ``notes`` can
        change. Error ``ERROR_INVOICE_NOT_SUBSTITUTABLE`` when the invoice cannot be replaced.
        """
        return await self._t.request(
            "POST",
            f"/invoices/{seg(invoice_id)}/substitute",
            json=params,
            idempotency_key=idempotency_key,
            workspace_id=workspace_id,
        )

    async def overview(
        self, *, period: Optional[Literal["7d", "30d"]] = None, workspace_id: Optional[str] = None
    ) -> Result[InvoiceOverview]:
        """Counts and daily activity for the key's environment (``7d`` by default)."""
        return await self._t.request(
            "GET", "/invoices/overview", query={"period": period}, workspace_id=workspace_id
        )

    async def review(
        self, params: InvoiceReviewParams, *, workspace_id: Optional[str] = None
    ) -> Result[InvoiceReviewResult]:
        """Resolve invoices in ``manual_review`` (up to 100): retry or discard. Answers ``202``."""
        return await self._t.request(
            "POST", "/invoices/review", json=params, workspace_id=workspace_id
        )

    async def cancel(
        self,
        invoice_id: str,
        params: Union[InvoiceCancelParams, NfeCancelParams],
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[InvoiceDocument]:
        """Cancel an invoice.

        A queued invoice is cancelled at once (``status == "cancelled"``); an authorized one moves to
        ``cancelling`` while the cancellation is processed, and a processing one stays ``processing``
        with ``cancellationRequestedAt`` set. Call :meth:`get` later: ``cancelled`` when done, or back
        to ``authorized`` with ``lastErrorCode`` when the cancellation was rejected.

        For an NF-e or NFC-e send ``{"justification": "..."}`` (15 to 255 characters): the answer is
        ``202`` with the note in ``cancelling`` and the webhook ``nfe.document.cancelled`` (or
        ``nfce.document.cancelled``) comes when the SEFAZ registers it. A NFC-e should be cancelled
        within 30 minutes of the authorization.
        """
        return await self._t.request(
            "POST", f"/invoices/{seg(invoice_id)}/cancel", json=params, workspace_id=workspace_id
        )

    async def resubmit(
        self, invoice_id: str, params: NfeInvoiceParams, *, workspace_id: Optional[str] = None
    ) -> Result[NfeAccepted]:
        """Correct and send a ``rejected`` NF-e again (same body as :meth:`create`).

        It keeps the number and draws a new key. Answers ``202`` (``queued``); the same body again
        answers ``200`` with ``replayed: True``. Any other state answers ``409 NFE_INVALID_STATE``.
        """
        return await self._t.request(
            "PUT", f"/invoices/{seg(invoice_id)}", json=params, workspace_id=workspace_id
        )

    async def discard(self, invoice_id: str, *, workspace_id: Optional[str] = None) -> Result[Nfe]:
        """Give up a ``rejected`` NF-e: it ends ``discarded`` and its number becomes a gap to inutilize."""
        return await self._t.request(
            "POST", f"/invoices/{seg(invoice_id)}/discard", workspace_id=workspace_id
        )

    async def sync(self, invoice_id: str, *, workspace_id: Optional[str] = None) -> Result[Nfe]:
        """Ask the SEFAZ about an NF-e in ``reconciliation_required`` or ``manual_review`` by its key."""
        return await self._t.request(
            "POST", f"/invoices/{seg(invoice_id)}/sync", workspace_id=workspace_id
        )

    async def correct(
        self, invoice_id: str, params: NfeCorrectionParams, *, workspace_id: Optional[str] = None
    ) -> Result[NfeEvent]:
        """Send a correction letter (CC-e) for an authorized NF-e (15 to 1000 characters).

        Answers ``202`` with the event in ``pending``; the result comes by the webhook
        ``nfe.document.corrected`` and in :meth:`events`. A NFC-e has no correction letter
        (``INVOICE_OPERATION_NOT_SUPPORTED``).
        """
        return await self._t.request(
            "POST",
            f"/invoices/{seg(invoice_id)}/corrections",
            json=params,
            workspace_id=workspace_id,
        )

    async def create_inutilization(
        self,
        params: NfeInutilizationParams,
        *,
        idempotency_key: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[NfeInutilization]:
        """Void a range of NF-e or NFC-e numbers that will never be used (``type`` ``nfe`` or ``nfce``).

        Answers ``202`` with the request in ``pending``; ``200`` with ``replayed: True`` for a
        repeated ``idempotency_key``. It cannot be undone.
        """
        return await self._t.request(
            "POST",
            "/invoices/inutilizations",
            json=params,
            idempotency_key=idempotency_key,
            workspace_id=workspace_id,
        )

    async def list_inutilizations(
        self,
        type: Literal["nfe", "nfce"],
        *,
        companyId: Optional[str] = None,
        status: Optional[Literal["pending", "homologada", "rejected"]] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """One page of the inutilization requests of ``type``."""
        return await self._t.list_page(
            "/invoices/inutilizations",
            {
                "type": type,
                "companyId": companyId,
                "status": status,
                "limit": limit,
                "cursor": cursor,
            },
            workspace_id=workspace_id,
        )

    async def number_gaps(
        self,
        type: Literal["nfe", "nfce"],
        *,
        companyId: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[List[NfeNumberGap]]:
        """The skipped numbers (gaps) of the NF-e or NFC-e series, per company."""
        return await self._t.request(
            "GET",
            "/invoices/number-gaps",
            query={"type": type, "companyId": companyId},
            workspace_id=workspace_id,
        )

    @staticmethod
    def _list_query(
        *,
        companyId: Optional[str] = None,
        status: Optional[InvoiceStatus] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        externalId: Optional[str] = None,
        customerTaxId: Optional[str] = None,
        type: Optional[InvoiceType] = None,
        origin: Optional[InvoiceOrigin] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Dict[str, Any]:
        return {
            "companyId": companyId,
            "status": status,
            "from": from_,
            "to": to,
            "externalId": externalId,
            "customerTaxId": customerTaxId,
            "type": type,
            "origin": origin,
            "limit": limit,
            "cursor": cursor,
        }
