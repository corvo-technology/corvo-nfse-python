"""Invoice wire types (aliases of the generated models, so they match the contract exactly)."""

from __future__ import annotations

from typing import Any, List, Literal, TypedDict, Union

from . import models

InvoiceStatus = Literal[
    "queued",
    "processing",
    "authorized",
    "rejected",
    "retry_pending",
    "reconciliation_required",
    "manual_review",
    "failed",
    "cancelling",
    "cancelled",
]

INVOICE_STATUSES = (
    "queued",
    "processing",
    "authorized",
    "rejected",
    "retry_pending",
    "reconciliation_required",
    "manual_review",
    "failed",
    "cancelling",
    "cancelled",
)

#: Status of an NF-e or NFC-e (the NFS-e list is :data:`InvoiceStatus`).
NfeStatus = Literal[
    "queued",
    "contingency_pending",
    "processing",
    "authorized",
    "rejected",
    "denied",
    "retry_pending",
    "reconciliation_required",
    "manual_review",
    "cancelling",
    "cancelled",
    "discarded",
]

NFE_STATUSES = (
    "queued",
    "contingency_pending",
    "processing",
    "authorized",
    "rejected",
    "denied",
    "retry_pending",
    "reconciliation_required",
    "manual_review",
    "cancelling",
    "cancelled",
    "discarded",
)

#: ``type`` of ``invoices.list()``: one kind of note, or ``all`` (a summary of every kind).
InvoiceType = Literal["nfse", "nfe", "nfce", "all"]

InvoiceOrigin = Literal["dashboard", "api", "integration", "schedule", "import"]

InvoiceCancellationReason = Literal["issue_error", "service_not_provided", "other"]

INVOICE_CANCELLATION_REASONS = ("issue_error", "service_not_provided", "other")

InvoiceStage = Literal["pending", "authorized", "documents_ready", "completed", "failed"]

InvoiceCustomerAddress = models.CustomerAddress
InvoiceCustomerInput = models.InvoiceCustomer
InvoiceForeignCustomer = models.ForeignCustomer
InvoiceServiceInput = models.InvoiceService
InvoiceEmailOptions = models.EmailOptions
InvoiceOptions = models.InvoiceOptions
InvoiceRecurrence = models.RecurrenceOptions
InvoiceCreateParams = models.CreateInvoice
NfseInvoiceParams = models.NfseInvoiceRequest
NfeInvoiceParams = models.NfeInvoiceRequest
NfceInvoiceParams = models.NfceInvoiceRequest
#: Body of ``invoices.create()``: pick the kind with ``type`` (``nfse`` when left out).
InvoiceIssueParams = Union[
    models.NfseInvoiceRequest, models.NfeInvoiceRequest, models.NfceInvoiceRequest
]
#: Body of ``invoices.validate()`` (and of ``invoices.resubmit()``, NF-e only).
NfeValidateParams = Union[models.NfeInvoiceRequest, models.NfceInvoiceRequest]
InvoiceCancelParams = models.CancelInvoice
NfeCancelParams = models.CancelNfe
InvoiceSubstituteParams = models.SubstituteInvoice
InvoiceReviewParams = models.ReviewInvoices
InvoiceReviewResult = models.InvoiceReviewResult
InvoiceEmailParams = models.RequestInvoiceEmail
InvoiceBatchItem = models.InvoiceBatchItem
InvoiceBatchError = models.InvoiceBatchError
InvoiceBatchResult = models.InvoiceBatchResult
InvoiceBatchSummary = models.InvoiceBatch
InvoiceCustomerSnapshot = models.CustomerSnapshot
InvoiceServiceSnapshot = models.ServiceSnapshot
Invoice = models.Invoice
InvoiceEvent = models.InvoiceEvent
InvoiceDownloadUrl = models.InvoiceDownloadUrl
InvoiceEmailResult = models.InvoiceEmailRequest
InvoiceCalculation = models.InvoiceCalculation
ProductCalculation = models.ProductCalculation
InvoiceOverview = models.InvoiceOverview
InvoicePackageSummary = models.PackageSummary
FiscalPortalStatus = models.PortalStatus
CalculatedTaxes = models.CalculatedTaxes

Nfe = models.Nfe
NfeAccepted = models.NfeAccepted
NfceOfflineAccepted = models.NfceOfflineAccepted
NfeItem = models.NfeItem
NfeItemTax = models.NfeItemTax
NfeRecipient = models.NfeRecipient
NfceRecipient = models.NfceRecipient
NfeAddress = models.NfeAddress
NfePayment = models.NfePayment
NfcePayment = models.NfcePayment
NfceCard = models.NfceCard
NfeTotals = models.NfeTotals
NfeEvent = models.NfeEvent
NfeTimelineEntry = models.NfeTimelineEntry
NfeValidation = models.NfeValidation
NfeInutilization = models.NfeInutilization
NfeNumberGap = models.NfeNumberGap
NfeSettings = models.NfeSettings
NfeSettingsUpdateParams = models.UpdateCompanyNfeSettings
NfeReadiness = models.NfeReadiness
NfeError = models.NfeError
InvoiceForeignTrade = models.ForeignTrade
InvoiceRequester = models.InvoiceRequester
MeiLimitWarning = models.MeiLimitWarning
NfeIntermediary = models.NfeIntermediary
NfeMarketplace = models.NfeMarketplace
NfeMarketplaceSaveParams = models.SaveNfeMarketplace
SigningCertificate = models.SigningCertificate
InvoiceSummary = models.InvoiceSummary
ProductCalculateParams = models.ProductCalculateRequest
#: Body of ``invoices.calculate()``: an NFS-e (``CreateInvoice``) or an NF-e / NFC-e.
InvoiceCalculateParams = Union[models.CreateInvoice, models.ProductCalculateRequest]
#: ``invoices.get()`` answers an :class:`Invoice` (NFS-e, no ``type``) or an :class:`Nfe`
#: (``type`` is ``"nfe"`` or ``"nfce"``).
InvoiceDocument = Union[models.Invoice, models.Nfe]


class NfeCorrectionParams(TypedDict):
    """Correction letter (CC-e): 15 to 1000 characters, NF-e only."""

    correction: str


class _NfeInutilizationParamsRequired(TypedDict):
    type: Literal["nfe", "nfce"]
    companyId: str
    start: int
    end: int
    justification: str


class NfeInutilizationParams(_NfeInutilizationParamsRequired, total=False):
    """Void the numbers ``start`` to ``end`` (at most 1000). ``justification``: 15 to 255 characters."""

    series: int


class InvoiceListParams(TypedDict, total=False):
    companyId: str
    status: InvoiceStatus
    from_: str
    to: str
    externalId: str
    customerTaxId: str
    type: InvoiceType
    origin: InvoiceOrigin
    limit: int
    cursor: str


#: ``POST /invoices`` answers with an :class:`Invoice` for ``IMMEDIATE`` and with a
#: :class:`~corvo_nfse.types.models.Schedule` (snake_case fields) for ``SCHEDULE``/``RECURRING``.
InvoiceCreateResult = Any
InvoiceList = List[models.Invoice]
