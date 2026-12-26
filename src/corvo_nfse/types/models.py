"""Wire models for the Corvo public API, generated from ``spec/openapi.json`` (contract 0.7.0).

Do not edit by hand: run ``python scripts/gen_models.py``. Field names are the wire names
(camelCase, except billing, schedules and imports, which the API answers in snake_case).
Keys the API may leave out are optional (``total=False``); ``None`` means the API sent ``null``.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, TypedDict, Union

class AccountantSend(TypedDict):
    id: str
    month: str
    recipient: str
    invoiceCount: int
    totalCents: int
    status: Literal["sent", "skipped-empty", "skipped-too-large", "failed"]
    trigger: Literal["scheduled", "manual", "mcp-or-api"]
    createdAt: str


class AccountantSendResult(TypedDict):
    # `sent` means queued for e-mail (not proof of delivery). Every `skipped-*` means nothing was
    # sent.
    status: Literal["sent", "skipped-test", "skipped-no-email", "skipped-empty", "skipped-too-large", "skipped-already-sent"]


class AccountantSettings(TypedDict):
    email: Optional[str]
    lastSentMonth: Optional[str]


class AccountantSettingsUpdate(TypedDict):
    email: Optional[str]
    lastSentMonth: Optional[str]
    # True when a short hello was sent to the new address (live companies only, once per address).
    testEmailSent: bool


class _ApiErrorRequired(TypedDict):
    statusCode: int
    # Stable machine-readable code: branch on it, not on `message`. Codes start with `ERROR_` and
    # the list can grow, so treat an unknown code as its HTTP status. A few feature codes have no
    # prefix (`CNPJ_INVALID`, `CHECKOUT_INVALID`, `PACKAGE_TOO_LARGE`, ...); they are described on
    # the operation.
    code: str
    message: str


class ApiErrorDetailsVariant1Item(TypedDict, total=False):
    code: str
    createdAt: str
    field: str
    id: str
    message: str
    status: str
    type: Literal["nfse", "nfe", "nfce"]


class ApiError(_ApiErrorRequired, total=False):
    # Extra data. For `ERROR_VALIDATION`: a list of `{ field, code, message }`. For
    # `ERROR_EXTERNAL_ID_AMBIGUOUS`: a list of `{ id, type, status, createdAt }`, one per note.
    details: Union[Dict[str, Any], List[ApiErrorDetailsVariant1Item]]
    # Short HTTP label, for example `Not Found`.
    error: str
    requestId: str
    # Present (true) on 503: the request can be repeated.
    retryable: bool
    # Only on NF-e errors: who has to act. `validation`: fix the fields in `details`.
    # `configuration`: complete the company or wait for the release. `communication`: the SEFAZ
    # did not answer; Corvo retries or checks by itself.
    type: Literal["communication", "validation", "configuration"]


class Applicability(TypedDict):
    strategy: str
    customerRequired: bool
    iss: Obligation
    issWithheld: Obligation
    federalWithholding: Obligation
    cbs: Obligation
    ibs: Obligation
    specialTreatment: Obligation
    collectionWaived: bool
    rulesVersion: str
    legalReferences: List[str]


class _ApproximateTaxRatesRequired(TypedDict):
    federal: str
    municipal: str


class ApproximateTaxRates(_ApproximateTaxRatesRequired, total=False):
    state: str


class BillingPlanPlan(TypedDict):
    slug: Literal["free", "self-hosted", "solo", "equipe", "empresa", "escala"]
    name: str
    monthly_allowance: int
    daily_limit: Optional[int]
    max_active_companies: int
    monthly_price_cents: int


class _BillingPlanSubscriptionPix_subscriptionRequired(TypedDict):
    status: Literal["active", "pending"]
    planSlug: str
    brCode: Optional[str]
    paymentLinkUrl: Optional[str]


class BillingPlanSubscriptionPix_subscription(_BillingPlanSubscriptionPix_subscriptionRequired, total=False):
    paymentId: str


class BillingPlanSubscription(TypedDict):
    # Subscription status from the payment provider, or `none`.
    status: str
    paid_until: Optional[str]
    cancel_at_period_end: bool
    scheduled_plan: Optional[str]
    # True when the plan lapsed and cannot issue.
    blocked: bool
    stripe_portal_available: bool
    stripe_subscription: bool
    pix_subscription: Optional[BillingPlanSubscriptionPix_subscription]


class _BillingPlanUsageRequired(TypedDict):
    hard_limit: int
    avulso_balance: int
    credits_used: int
    credits_reserved: int
    credits_remaining: int
    monthly_allowance: int
    daily_usage: int
    daily_limit: Optional[int]
    # Live (production) companies that were not deleted; test companies are not counted.
    active_companies: int
    # Live companies the plan allows (999999 means no limit); informative, it blocks no emission.
    max_active_companies: int


class BillingPlanUsage(_BillingPlanUsageRequired, total=False):
    period_end: str
    period_start: str


class BillingPlan(TypedDict):
    plan: BillingPlanPlan
    subscription: BillingPlanSubscription
    usage: BillingPlanUsage


class Blocking(TypedDict):
    code: str
    message: str
    step: str
    category: Literal["VALIDATION", "CONFIGURATION", "CLASSIFICATION", "UNSUPPORTED", "CALCULATION", "INTEGRATION", "INTERNAL"]
    retryable: bool
    details: Dict[str, Any]


class CalculatedTaxes(TypedDict, total=False):
    cbs: TaxAmount
    ibsCity: TaxAmount
    ibsState: TaxAmount
    ibsTotal: TaxAmount
    iss: TaxAmount


class _CalculateItemRequired(TypedDict):
    # NCM, 8 digits.
    ncm: str
    # CFOP, 4 digits.
    cfop: str
    # Up to 4 decimals.
    quantity: float
    # Up to 10 decimals.
    unitPrice: float


class CalculateItem(_CalculateItemRequired, total=False):
    cest: Optional[str]
    code: str
    description: str
    # Up to 2 decimals.
    discount: float
    # Up to 2 decimals.
    freight: float
    # GTIN, or leave out for "SEM GTIN".
    gtin: Optional[str]
    # Up to 2 decimals.
    insurance: float
    # Origin of the goods (`orig`). Same as `tax.origin`, which wins when both are sent; left out,
    # the one of the company settings.
    origin: float
    # Up to 2 decimals.
    other: float
    # Left out, the Simples defaults of the company apply (ICMSSN102, PIS/COFINS CST 49).
    tax: NfeItemTax
    unit: str
    # Approximate value of the taxes of the item (Lei 12.741/2012), up to 2 decimals. Left out,
    # Corvo fills it from the IBPT table (by NCM and the UF of the issuer); what you send wins. If
    # the table or the NCM is missing, vTotTrib stays out and the answer warns
    # `IBPT_TABLE_UNAVAILABLE` or `IBPT_NCM_NOT_FOUND`.
    vTotTrib: float


class CalculateRecipient(TypedDict, total=False):
    # Ignored by the preview.
    address: Dict[str, Any]
    # Ignored by the preview.
    email: Optional[str]
    # Whether the recipient pays ICMS: 1 contributor, 2 exempt, 9 non-contributor. With CSOSN 101
    # and 9 the answer warns `CSOSN_101_NON_CONTRIBUTOR`.
    indIeDest: Literal[1, 2, 9]
    # Ignored by the preview.
    name: str
    # UF of the recipient. Accepted so the same body as the emission works; the approximate taxes
    # use the UF of the issuer.
    state: str
    # Ignored by the preview.
    stateRegistration: Optional[str]
    # Ignored by the preview.
    taxId: str


class CalculationMetadata(TypedDict):
    source: Literal["none", "legacy", "rtc", "legacy+rtc"]
    calculatorVersion: Optional[str]
    rulesVersion: Optional[str]
    legalReferences: List[str]


class _CalculationTraceRequired(TypedDict):
    step: str
    status: Literal["applied", "skipped", "failed"]
    # Duration in milliseconds
    durationMs: float


class CalculationTrace(_CalculationTraceRequired, total=False):
    reason: str


class CalculationWarning(TypedDict):
    code: str
    message: str


class _CancelInvoiceRequired(TypedDict):
    reason: Literal["issue_error", "service_not_provided", "other"]


class CancelInvoice(_CancelInvoiceRequired, total=False):
    # Required (15–255 characters) to cancel an authorized NFS-e or an invoice being issued
    # (processing); optional for a queued invoice.
    description: str


class CancelNfe(TypedDict):
    # Why the NF-e is cancelled: 15 to 255 characters (`JUSTIFICATION_LENGTH`). Printable Latin-1
    # only.
    justification: str


class Certificate(TypedDict):
    id: str
    # The company the certificate was uploaded for; null for an office certificate shared by
    # several companies.
    companyId: Optional[str]
    # `company`: the own certificate of the company. `proxy`: an office certificate shared by
    # several companies.
    purpose: Literal["company", "proxy"]
    serialNumber: str
    issuer: str
    # The subject of the certificate. For an office certificate only the name of the holder, never
    # the CPF or CNPJ.
    subject: str
    fingerprint: str
    validFrom: str
    validUntil: str
    # For example `active` or `expired`.
    status: str
    createdAt: str


class Classification(TypedDict):
    serviceCode: str
    municipalServiceCode: Optional[str]
    nbsCode: Optional[str]
    cst: Optional[str]
    classCode: Optional[str]
    operationIndicator: Optional[str]
    source: Literal["company_service_profile", "request_override", "official_catalog"]
    serviceProfileId: Optional[str]
    operationNature: str
    iss: Dict[str, Any]
    withholding: Dict[str, Any]
    catalogValidated: bool
    catalogVersions: Dict[str, str]
    justification: str


class CnpjProfileCnae(TypedDict):
    """Main activity (CNAE, 7 digits)."""

    code: str
    description: str


class CnpjProfileSecondaryCnaesItem(TypedDict):
    code: str
    description: str


class CnpjProfileSuggestedServiceCode(TypedDict):
    """Default service code (cTribNac) that fits the main activity. Only a suggestion: confirm it before using it. Null when no code is a sure match."""

    code: str
    description: str


class _CnpjProfileRequired(TypedDict):
    legalName: str
    tradeName: str
    address: PostalAddress
    # 7-digit IBGE code of the registered address.
    municipalityCode: Optional[str]
    simples: Optional[bool]
    mei: Optional[bool]
    # False when the registry says the CNPJ is not active.
    active: bool
    situation: str
    # Main activity (CNAE, 7 digits).
    cnae: Optional[CnpjProfileCnae]
    secondaryCnaes: List[CnpjProfileSecondaryCnaesItem]
    # Default service code (cTribNac) that fits the main activity. Only a suggestion: confirm it
    # before using it. Null when no code is a sure match.
    suggestedServiceCode: Optional[CnpjProfileSuggestedServiceCode]


class CnpjProfile(_CnpjProfileRequired, total=False):
    """Empty text means the registry did not say."""

    # Date the CNPJ opened, when the registry says.
    openingDate: Optional[str]


class _CompanyRequired(TypedDict):
    id: str
    tenantId: str
    legalName: str
    # CNPJ, digits only.
    taxId: str
    fiscalSchemaVersion: str
    # The certificate the company issues with: its own or an office certificate. Null when it has
    # none.
    certificateId: Optional[str]
    # The DPS series of the company, a number from 1 to 99999. Change it with `PUT
    # /companies/{id}/dps-sequence`, only before the first DPS number is reserved.
    dpsSeries: str
    # Office mode: whether the power of attorney of the office certificate was last seen working
    # (`ok`), refused by the government (`problem`) or not tried yet (`unknown`). Always `unknown`
    # with the own certificate of the company. Filter the list with `?proxyStatus=`.
    proxyStatus: Literal["unknown", "ok", "problem"]
    environment: Literal["test", "live"]
    status: Literal["pending_setup", "ready", "blocked"]
    # What is still missing before the company can issue, in test and in live (for example
    # `certificate`: no active A1 certificate).
    setupGaps: List[str]
    taxRegime: Optional[Literal["MEI", "Simples Nacional", "Lucro Presumido", "Lucro Real"]]
    simpleNational: bool
    specialRegime: Optional[str]
    createdAt: str
    updatedAt: str


class Company(_CompanyRequired, total=False):
    addressCity: Optional[str]
    addressComplement: Optional[str]
    addressDistrict: Optional[str]
    addressNumber: Optional[str]
    addressState: Optional[str]
    addressStreet: Optional[str]
    addressZip: Optional[str]
    defaultServiceCode: Optional[str]
    municipalityAgreement: MunicipalityAgreement
    # 7-digit IBGE code.
    municipalityCode: str
    municipalReg: Optional[str]
    # Date the CNPJ opened. Sizes the MEI yearly limit of the first year. Filled from the public
    # CNPJ registry when it is not sent.
    openingDate: Optional[str]
    # When `proxyStatus` was last confirmed.
    proxyCheckedAt: Optional[str]
    # A readable explanation of the last refusal, set while `proxyStatus` is `problem`. Any CPF or
    # CNPJ in it is hidden.
    proxyLastError: Optional[str]
    sendMunicipalReg: bool
    # Percent, e.g. "2.00".
    simplesIssRate: Optional[str]
    # Percent, e.g. "6.00".
    simplesRate: Optional[str]
    tradeName: Optional[str]
    # Only on creation: differences between what you sent and the public CNPJ registry. They never
    # block the request.
    warnings: List[RegistryWarning]


class CompanyAddress(TypedDict, total=False):
    city: str
    complement: str
    district: str
    number: str
    state: str
    street: str
    zip: str


class _CompanyBatchItemRequired(TypedDict):
    # CNPJ of the company, with or without punctuation.
    cnpj: str


class CompanyBatchItem(_CompanyBatchItemRequired, total=False):
    # Simples Nacional only: effective total rate (%) of the DAS. A Simples Nacional row without
    # it fails with SIMPLES_RATE_REQUIRED.
    aliquota: str
    # Tax regime. Omitted: taken from the public CNPJ registry (MEI or Simples Nacional); when the
    # registry does not say, the row fails with REGIME_REQUIRED.
    regime: Literal["MEI", "Simples Nacional", "Lucro Presumido", "Lucro Real"]


class _CompanyBatchResultResultsItemRequired(TypedDict):
    # The CNPJ of the row, digits only.
    cnpj: str
    # `created`: the company was registered. `exists`: the workspace already had it, nothing
    # changed. `error`: this row failed, see `code`.
    status: Literal["created", "exists", "error"]


class CompanyBatchResultResultsItem(_CompanyBatchResultResultsItemRequired, total=False):
    # Why the row failed: `CNPJ_INVALID`, `CNPJ_NOT_FOUND`, `CNPJ_LOOKUP_UNAVAILABLE`,
    # `CNPJ_INACTIVE`, `REGIME_REQUIRED`, `SIMPLES_RATE_REQUIRED`, `MUNICIPALITY_UNKNOWN`,
    # `TAX_REGIME_NOT_SUPPORTED`, `INVALID_DATA`, `QUOTA_EXCEEDED` (the plan limit; the rows after
    # it are not tried), `CERTIFICATE_LINK_FAILED` or `COMPANY_CREATE_FAILED`.
    code: str
    # The company of the row, when it was created (also on `CERTIFICATE_LINK_FAILED`).
    companyId: str
    message: str


class CompanyBatchResult(TypedDict):
    # One answer per sent row, in the same order.
    results: List[CompanyBatchResultResultsItem]
    created: int
    exists: int
    errors: int


class _CompleteCustomerRequired(TypedDict):
    taxId: str


class CompleteCustomer(_CompleteCustomerRequired, total=False):
    email: str
    name: str


class ConfirmDpsNumbering(TypedDict, total=False):
    # Optional. The last DPS number already used: the next note takes the following one. Omit it
    # to keep the numbering as it is.
    lastNumber: int


class CorrectNfe(TypedDict):
    # The correction to consider: 15 to 1000 characters (`CORRECTION_LENGTH`). It cannot change
    # values, taxes, the parties or the dates.
    correction: str


class _CreateCompaniesBatchRequired(TypedDict):
    # Companies to register, at most 100 per call. The public registration data comes from the
    # CNPJ registry.
    items: List[CompanyBatchItem]


class CreateCompaniesBatch(_CreateCompaniesBatchRequired, total=False):
    # Office (proxy) certificate every company in the call will issue with. Needs the office mode
    # on and the permission to view certificates.
    certificateId: str


class _CreateCompanyRequired(TypedDict):
    # Required IBGE municipality code (7 digits) in test and live.
    municipalityCode: str
    legalName: str
    taxId: str
    taxRegime: Literal["MEI", "Simples Nacional", "Lucro Presumido", "Lucro Real"]


class CreateCompany(_CreateCompanyRequired, total=False):
    address: CompanyAddress
    # Default national service classification (cTribNac, 6 digits).
    defaultServiceCode: str
    # DPS series the company starts with, a number from 1 to 99999. Omitted: the workspace default
    # (2 in office mode, 1 otherwise).
    dpsSeries: str
    municipalReg: Optional[str]
    # Date the CNPJ opened. In the year it opened, the MEI yearly limit is proportional to the
    # months open (the opening month counts in full). Filled from the public CNPJ registry when
    # omitted.
    openingDate: str
    # Send the municipal registration in the DPS. Default false: the Receita rejects it (E0120)
    # when the city has no complementary data for the company.
    sendMunicipalReg: bool
    simpleNational: bool
    # Simples Nacional only: effective ISS rate (%) of your bracket. Only needed when a customer
    # withholds ISS. Ignored for MEI.
    simplesIssRate: str
    # Simples Nacional only: effective total rate (%) of your DAS, sent in the invoice as
    # pTotTribSN. Required for Simples Nacional; ignored for MEI.
    simplesRate: str
    # Special tax regime (regEspTrib, RTC v1.01): 0 Nenhum, 1 Ato Cooperado, 2 Estimativa, 3
    # Microempresa Municipal, 4 Notário ou Registrador, 5 Profissional Autônomo, 6 Sociedade de
    # Profissionais. Empty string clears it.
    specialRegime: Literal["0", "1", "2", "3", "4", "5", "6"]
    tradeName: str


class _CreateConnectionRequired(TypedDict):
    provider: str
    companyId: str
    credentials: Dict[str, str]


class CreateConnection(_CreateConnectionRequired, total=False):
    activeFrom: str
    environment: Literal["test", "live"]


class _CreateInvoiceRequired(TypedDict):
    # Gross amount in BRL, at most 2 decimals.
    amount: float
    # Competence date (ISO 8601). Without `options.type` it cannot be in the future (422
    # `ERROR_FUTURE_DATE`). With `options.type` SCHEDULE or RECURRING it is the date of the first
    # run, from tomorrow on.
    competenceDate: str
    service: InvoiceService


class CreateInvoice(_CreateInvoiceRequired, total=False):
    # Company id. Required unless `companyTaxId` is sent; wins if both are sent.
    companyId: str
    # Company CNPJ (punctuation optional). Required unless `companyId` is sent.
    companyTaxId: str
    # Customer (tomador). Optional — omit or send an empty object for anonymous consumer invoices;
    # the tomador is then omitted from the DPS.
    customer: InvoiceCustomer
    # Deduction from the ISS tax base declared by the issuer, in BRL (> 0 and < amount - discount,
    # max 2 decimals). Sent in the DPS as vDedRed/vDR. The issuer is responsible for the declared
    # value; Corvo does not check whether the deduction is allowed for the service or
    # municipality.
    deduction: float
    # Unconditional discount (>= 0 and <= amount, max 2 decimals). Validated, never silently
    # truncated.
    discount: float
    # Whether to e-mail the invoice to the customer once it is authorized (needs
    # `customer.email`).
    email: bool
    # Your own reference. Returned on the invoice and usable as a filter in GET /invoices.
    externalId: str
    # Free text printed on the invoice as complementary information (DPS serv/infoCompl/xInfComp).
    # Does not change any tax.
    notes: str
    options: InvoiceOptions
    # Purchase order, service order or project number the customer asked to see on the invoice.
    # Sent in the DPS as serv/infoCompl/xPed and printed on the DANFSe. Does not change any tax.
    purchaseOrder: str


class CreateInvoiceBatch(TypedDict):
    # Invoices to emit. Each item has the same fields as POST /invoices plus an optional
    # idempotencyKey; items may belong to different companies. Items are validated one by one: an
    # invalid item is rejected in the response without failing the others.
    invoices: List[InvoiceBatchItem]


class _CreateServiceFavoriteRequired(TypedDict):
    # Service description, or the product name (up to 120 characters).
    description: str


class CreateServiceFavorite(_CreateServiceFavoriteRequired, total=False):
    # Service: default amount in cents.
    amountCents: Optional[int]
    # Product: CEST, 7 digits.
    cest: Optional[str]
    cfop: Optional[str]
    # Product: your own product code.
    code: str
    # Product: CSOSN. Leave out to follow the company.
    csosn: Optional[Literal["102", "101", "400", "500"]]
    # Product: barcode, 8 to 14 digits.
    gtin: Optional[str]
    # A `service` (fills the NFS-e) or a `product` (fills the NF-e and NFC-e items).
    kind: Literal["service", "product"]
    # Short name. Required for a service; a product uses its description.
    label: str
    # Service: place of service (7 digits).
    municipalityCode: Optional[str]
    # Product: NCM, 8 digits. Required for a product.
    ncm: str
    origin: Optional[float]
    # cTribNac, 6 digits. Required for a service.
    serviceCode: str
    unit: Optional[str]
    # Product: price of one unit, in reais. Required for a product.
    unitPrice: float


class _CreateServiceTaxProfileRequired(TypedDict):
    # National service classification (cTribNac, 6 digits).
    serviceCode: str
    effectiveFrom: str
    name: str


class CreateServiceTaxProfile(_CreateServiceTaxProfileRequired, total=False):
    # Approximate tax load in percent (Lei 12.741/2012, e.g. IBPT). When set, the note carries the
    # amounts per level (`vTotTrib`) instead of `simplesRate`.
    approximateTaxRates: Optional[ApproximateTaxRates]
    catalogVersion: Optional[str]
    # cClassTrib (6 digits). Goes together with `cst` and `operationIndicator`.
    classCode: Optional[str]
    classificationSource: str
    # IBS/CBS CST (3 digits). Send CST, `classCode` and `operationIndicator` together or leave all
    # three empty; otherwise 422 (`incomplete_classification`).
    cst: Optional[str]
    effectiveUntil: Optional[str]
    incidenceMunicipalityCode: Optional[str]
    issRate: Optional[str]
    issTaxation: Optional[Literal["NORMAL", "FIXED", "EXEMPT"]]
    issWithholdingDefault: bool
    # Municipal tax code (cTribMun) sent in the DPS. It must be registered for the municipality,
    # or the Receita refuses the note (E0314).
    municipalServiceCode: Optional[str]
    # NBS code (9 digits).
    nbsCode: Optional[str]
    # cIndOp (6 digits). Goes together with `cst` and `classCode`.
    operationIndicator: Optional[str]
    operationNature: Literal["SERVICE", "GOODS", "MIXED", "PARTNER_SALON"]
    # PIS/Cofins CST sent in the DPS with zeroed amounts: 04, 06, 07, 08, 09, 49 or 99.
    pisCofinsCst: Optional[str]
    regimeApplicability: List[Literal["MEI", "SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL", "OUTRO_REGIME", "UNKNOWN"]]
    withholdingPolicy: Literal["UNKNOWN", "NONE_CONFIRMED", "CONFIGURED"]
    withholdingRates: Dict[str, str]


class CreateWebhookConfig(TypedDict):
    # HTTPS (or HTTP) address that receives the events.
    url: str
    # Events this endpoint receives.
    events: List[Literal["nfse.invoice.authorized", "nfse.invoice.rejected", "nfse.invoice.failed", "nfse.invoice.reconciliation_required", "nfse.invoice.manual_review", "nfse.invoice.documents_ready", "nfse.invoice.email_sent", "nfse.invoice.email_failed", "nfse.invoice.fiscal_discrepancy", "nfse.invoice.cancelled", "nfse.invoice.cancellation_rejected", "nfse.invoice.taker_rejected", "nfe.document.authorized", "nfe.document.rejected", "nfe.document.denied", "nfe.document.failed", "nfe.document.reconciliation_required", "nfe.document.manual_review", "nfe.document.documents_ready", "nfe.document.email_sent", "nfe.document.email_failed", "nfe.document.cancelled", "nfe.document.cancellation_rejected", "nfe.document.corrected", "nfe.inutilization.completed", "nfe.inutilization.rejected", "nfce.document.authorized", "nfce.document.rejected", "nfce.document.denied", "nfce.document.failed", "nfce.document.reconciliation_required", "nfce.document.manual_review", "nfce.document.documents_ready", "nfce.document.email_sent", "nfce.document.email_failed", "nfce.document.cancelled", "nfce.document.cancellation_rejected", "nfce.inutilization.completed", "nfce.inutilization.rejected", "nfce.contingency.deadline_near", "nfe.contingency.entered", "nfe.contingency.exited"]]


class _CreateWorkspaceRequired(TypedDict):
    name: str


class CreateWorkspace(_CreateWorkspaceRequired, total=False):
    # Your own reference for the workspace (printable characters), unique among the workspaces of
    # your plan
    externalId: str
    # Notes per billing period; absent or null = no limit
    monthlyLimit: Optional[int]


class CreditBalance(TypedDict):
    # Notes available: plan notes left plus loose notes.
    balance: int
    planRemaining: int
    # Loose (one-off) notes bought separately.
    avulsoBalance: int
    hardLimit: int


class _CreditTransactionRequired(TypedDict):
    id: str
    tenantId: str
    amount: int
    type: Literal["purchase", "subscription_charge", "topup", "overage", "invoice_authorized", "invoice_rejected", "expiration", "message_sent", "refund", "adjustment", "bonus"]
    createdAt: str


class CreditTransaction(_CreditTransactionRequired, total=False):
    amountBrlCents: int
    description: str
    isReservation: bool
    metadata: Dict[str, Any]
    periodId: str
    planIdSnapshot: str
    relatedTransactionId: str
    reservedInvoiceId: str
    source: Literal["subscription", "avulso", "bonus", "shared"]
    unitPriceCentsApplied: int


class CursorPagination(TypedDict):
    limit: int
    hasMore: bool
    nextCursor: Optional[str]


class _CustomerAddressRequired(TypedDict):
    street: str
    number: str
    district: str
    # CEP, 8 digits.
    zip: str
    # IBGE city code, 7 digits.
    cityCode: str
    city: str
    state: str


class CustomerAddress(_CustomerAddressRequired, total=False):
    complement: Optional[str]


class _CustomerSnapshotRequired(TypedDict):
    name: str


class CustomerSnapshotAddress(TypedDict, total=False):
    city: str
    country: str
    state: str


class CustomerSnapshot(_CustomerSnapshotRequired, total=False):
    address: CustomerSnapshotAddress
    email: str
    # Customer outside Brazil: taxId (NIF) or noTaxIdReason, and the address abroad.
    foreign: Dict[str, str]
    # Absent for anonymous consumer invoices.
    taxId: str


class Deleted(TypedDict):
    deleted: Literal[True]


class DpsNumberingCheck(TypedDict):
    series: str
    # The number the next note would take.
    nextNumber: int
    # Numbers, from `nextNumber` on, that the government already has.
    usedNumbers: List[int]
    # First number that is free for sure.
    suggestedNext: int
    # True when every number asked was used, so more may be used after `suggestedNext`.
    moreMayBeUsed: bool
    checkedAt: Optional[str]


class DpsSequence(TypedDict):
    series: str
    # The last DPS number used (0 when none yet).
    lastNumber: int


class EmailOptions(TypedDict, total=False):
    send: bool


class EmitImport(TypedDict, total=False):
    # Email each issued invoice to the customer. Only rows that have a customer email are sent.
    sendEmail: bool


class _FiscalProfileRequired(TypedDict):
    id: str
    tenantId: str
    companyId: str
    taxRegime: Literal["MEI", "SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL", "OUTRO_REGIME", "UNKNOWN"]
    simpleNational: bool
    specialTaxRegime: Optional[Literal["0", "1", "2", "3", "4", "5", "6"]]
    ibsCbsRegularOption: bool
    ibsCbsRegularFrom: Optional[str]
    simplesIssRate: Optional[str]
    # Inclusive.
    validFrom: str
    # Exclusive. Null while the profile is open.
    validUntil: Optional[str]
    source: str
    reviewStatus: Literal["unreviewed", "approved", "rejected"]
    reviewedBy: Optional[str]
    reviewedAt: Optional[str]
    createdAt: str


class FiscalProfile(_FiscalProfileRequired, total=False):
    simplesApuracao: Optional[Literal["SN", "ISS_MUNICIPAL", "REGULAR"]]


class FiscalWarning(TypedDict):
    code: str
    message: str
    step: str


class _ForeignCustomerRequired(TypedDict):
    # ISO 3166-1 alpha-2 country code, other than BR.
    country: str
    postalCode: str
    city: str
    # State, province or region.
    region: str
    street: str
    # Street number. Required by the DPS.
    number: str
    # District or neighbourhood. Required by the DPS.
    district: str


class ForeignCustomer(_ForeignCustomerRequired, total=False):
    complement: str
    # Why the customer has no tax id (DPS cNaoNIF 1 or 2).
    noTaxIdReason: Literal["exempt", "not_required"]
    # Tax id in the customer's country (DPS NIF). Send this or noTaxIdReason, never both.
    taxId: str


class _ForeignTradeRequired(TypedDict):
    # Service mode (mdPrestacao). 1 = Transfronteiriço; 2 = Consumo no Brasil; 3 = Movimento
    # Temporário de Pessoas Físicas; 4 = Consumo no Exterior; 5 = Consumo concomitante no
    # território nacional e exterior. Mode 5 only exists in the NT 009 layout.
    serviceMode: Literal["1", "2", "3", "4", "5"]
    # Relationship between provider and customer (vincPrest). 0 = Sem vínculo com o
    # Tomador/Prestador; 1 = Controlada; 2 = Controladora; 3 = Coligada; 4 = Matriz; 5 = Filial ou
    # sucursal; 6 = Outro vínculo.
    relationship: Literal["0", "1", "2", "3", "4", "5", "6"]
    # Currency of the transaction (tpMoeda): the 3 digit code of the Banco Central do Brasil
    # table. 220 = USD, 978 = EUR, 540 = GBP.
    currency: str
    # Value of the service in the foreign currency, at most 2 decimals (vServMoeda; vFatura in the
    # NT 009 layout).
    amountInCurrency: float
    # Foreign trade support mechanism used by the provider (mecAFComexP). 01 = Nenhum; 02 = ACC -
    # Adiantamento sobre Contrato de Câmbio - Redução a Zero do IR e do IOF; 03 = ACE -
    # Adiantamento sobre Cambiais Entregues - Redução a Zero do IR e do IOF; 04 = BNDES-Exim Pós-
    # Embarque - Serviços; 05 = BNDES-Exim Pré-Embarque - Serviços; 06 = FGE - Fundo de Garantia à
    # Exportação; 07 = PROEX - Equalização; 08 = PROEX - Financiamento.
    supportMechanismProvider: Literal["01", "02", "03", "04", "05", "06", "07", "08"]
    # Foreign trade support mechanism used by the customer (mecAFComexT). 10 = Material
    # Aeronáutico; 11 = Promoção de Bens no Exterior; 12 = Promoção de Dest. Turísticos
    # Brasileiros; 13 = Promoção do Brasil no Exterior; 14 = Promoção Serviços no Exterior; 15 =
    # RECINE; 16 = RECOPA; 17 = Registro e Manutenção de marcas, patentes e cultivares; 18 =
    # REICOMP; 19 = REIDI; 20 = REPENEC; 21 = REPES; 22 = RETAERO; 23 = RETID; 24 = Royalties,
    # Assistência Técnica, Científica e Assemelhados; 25 = Serviços de avaliação da conformidade
    # vinculados aos Acordos da OMC; 26 = ZPE; 01 = Nenhum; 02 = Adm. Pública e Repr.
    # Internacional; 03 = Aluguéis e Arrend. Mercantil de máquinas, equip., embarc. e aeronaves;
    # 04 = Arrendamento Mercantil de aeronave para empresa de transporte aéreo público; 05 =
    # Comissão a agentes externos na exportação; 06 = Despesas de armazenagem, mov. e transporte
    # de carga no exterior; 07 = Eventos FIFA (subsidiária); 08 = Eventos FIFA; 09 = Fretes,
    # arrendamentos de embarcações ou aeronaves e outros.
    supportMechanismTaker: Literal["10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23", "24", "25", "26", "01", "02", "03", "04", "05", "06", "07", "08", "09"]
    # Link to a temporary movement of goods (movTempBens). 1 = Não; 2 = Vinculada - Declaração
    # Única de Importação; 3 = Vinculada - Declaração Única de Exportação.
    temporaryGoodsMovement: Literal["1", "2", "3"]


class ForeignTrade(_ForeignTradeRequired, total=False):
    # Number of the exchange contract or of the document that proves the payment (nContCambio, 1
    # to 20 digits). NT 009 layout only.
    exchangeContractNumber: str
    # Export registration number (nRE; nDUE in the NT 009 layout, 14 characters). Required when
    # temporaryGoodsMovement is 3; not allowed when it is 1.
    exportRegistrationNumber: str
    # Import declaration number (nDI; nDUIMP in the NT 009 layout, 15 characters). Required when
    # temporaryGoodsMovement is 2; not allowed when it is 1.
    importDeclarationNumber: str
    # Number of the invoice or document that proves the transaction (nFatura, 1 to 20 digits). NT
    # 009 layout only.
    invoiceNumber: str
    # Country where the result of the service happened (cPaisResult), ISO 3166-1 alpha-2. Send it
    # only in the export scenarios where the Sefin requires it (rule E0590).
    resultCountry: str
    # Whether the invoice is shared with the MDIC (mdic). 0 = Não enviar para o MDIC; 1 = Enviar
    # para o MDIC. Sent as 0 when omitted.
    sendToMdic: Literal["0", "1"]


class GetDownloadUrl(TypedDict):
    format: Literal["pdf", "xml"]


class Health(TypedDict):
    status: Literal["ok"]
    timestamp: str
    # Seconds since the process started.
    uptime: float


class IgnoreOperation(TypedDict):
    reason: str


class ImportCounters(TypedDict):
    total: int
    valid: int
    invalid: int
    accepted: int
    authorized: int
    # Turned away because credits or the plan limit ran out: not an error, emit again.
    awaiting_credits: int
    # BRL, rows ready to emit.
    valid_amount: float
    awaiting_amount: float
    failed: int
    pending: int
    authorized_amount: float
    pending_amount: float
    failed_amount: float


class ImportJob(TypedDict):
    id: str
    status: Literal["processing", "ready", "emitting", "done", "failed"]
    file_name: str
    company_id: Optional[str]
    error_code: Optional[str]
    rows_expected: Optional[int]
    # Header names of the file that matched no column (ignored).
    unknown_columns: List[str]
    emit_started_at: Optional[str]
    emit_finished_at: Optional[str]
    created_at: str
    counters: ImportCounters


class ImportRow(TypedDict):
    # Line of the file, starting at 1.
    line: int
    data: Dict[str, Any]
    status: Literal["valid", "invalid", "queued", "accepted", "rejected"]
    error_code: Optional[str]
    error_message: Optional[str]
    invoice_id: Optional[str]


class ImportStart(TypedDict):
    id: str
    status: Literal["processing", "ready", "emitting", "done", "failed"]
    # Set when the same file was already imported: that import.
    duplicate_of: Optional[str]


class IntegrationConnection(TypedDict):
    id: str
    provider: str
    environment: Literal["test", "live"]
    companyId: str
    state: Literal["draft", "active", "paused", "reauth_required", "disconnected"]
    externalAccountId: Optional[str]
    activeFrom: Optional[str]
    # Paste it into the payment platform.
    webhookUrl: str
    createdAt: str


class IntegrationConnectionCreated(IntegrationConnection):
    # Credentials the platform needs, shown only in this response.
    secrets: Dict[str, str]


class IntegrationEvent(TypedDict):
    id: str
    deliveryId: str
    externalType: str
    state: Literal["received", "processing", "retry_pending", "processed", "ignored", "needs_attention", "dead"]
    attempts: int
    lastError: Optional[str]
    operationId: Optional[str]
    createdAt: str


class _IntegrationOperationCustomerRequired(TypedDict):
    name: Optional[str]
    email: Optional[str]
    taxId: Optional[str]
    taxIdMasked: bool


class IntegrationOperationCustomerAddress(TypedDict, total=False):
    city: str
    country: str
    municipalityCode: str
    state: str
    street: str
    zip: str


class IntegrationOperationCustomer(_IntegrationOperationCustomerRequired, total=False):
    address: IntegrationOperationCustomerAddress


class IntegrationOperation(TypedDict):
    id: str
    connectionId: str
    provider: str
    environment: Literal["test", "live"]
    operationKey: str
    commercialState: Literal["pending", "paid", "refunded", "disputed", "canceled"]
    fiscalStatus: Literal["none", "blocked", "needs_attention", "submitted"]
    # Why no invoice was issued, for example `no_rule`, `customer_tax_id_missing`,
    # `quota_exceeded`.
    blockReason: Optional[str]
    amountCents: int
    currency: str
    customer: Optional[IntegrationOperationCustomer]
    paidAt: Optional[str]
    invoiceId: Optional[str]
    createdAt: str
    updatedAt: str


class IntegrationOperationDetailService(TypedDict):
    code: Optional[str]
    description: Optional[str]


class IntegrationOperationDetail(TypedDict):
    id: str
    connectionId: str
    provider: str
    environment: Literal["test", "live"]
    operationKey: str
    commercialState: Literal["pending", "paid", "refunded", "disputed", "canceled"]
    fiscalStatus: Literal["none", "blocked", "needs_attention", "submitted"]
    blockReason: Optional[str]
    amountCents: int
    currency: str
    customer: Optional[Dict[str, Any]]
    paidAt: Optional[str]
    invoiceId: Optional[str]
    createdAt: str
    updatedAt: str
    service: IntegrationOperationDetailService
    # What the last attempt said, when it was refused.
    lastError: Optional[str]
    # Whether the invoice would be e-mailed to the customer.
    sendEmail: bool
    # True when the platform names a subscription that always bills the same customer: once an
    # invoice goes out for this sale, Corvo remembers the customer for the next charges of that
    # subscription.
    remembersCustomer: bool


class IntegrationOperationResolved(TypedDict):
    outcome: IntegrationOperationRetry
    operation: IntegrationOperation


class _IntegrationOperationRetryRequired(TypedDict):
    state: Literal["processed", "ignored", "needs_attention"]


class IntegrationOperationRetry(_IntegrationOperationRetryRequired, total=False):
    lastError: str
    operationId: str


class _IntegrationProviderCredentialFieldsItemRequired(TypedDict):
    key: str
    label: str
    secret: bool


class IntegrationProviderCredentialFieldsItem(_IntegrationProviderCredentialFieldsItemRequired, total=False):
    afterUrl: bool
    generate: bool
    inWebhookUrl: bool
    optional: bool
    options: List[str]
    revealOnce: bool


class IntegrationProviderWebhookInstructions(TypedDict):
    pt: str
    en: str


class _IntegrationProviderRequired(TypedDict):
    id: str
    name: str
    version: str
    credentialFields: List[IntegrationProviderCredentialFieldsItem]
    webhookInstructions: IntegrationProviderWebhookInstructions
    supportedFlows: List[str]


class IntegrationProvider(_IntegrationProviderRequired, total=False):
    webhookEvents: List[str]


class IntegrationRule(TypedDict):
    id: str
    # Null for the default rule (any product).
    externalProductId: Optional[str]
    service: Dict[str, Any]
    sendEmail: bool
    allowAnonymousCustomer: bool
    cancelOnRefund: bool


class _IntegrationRuleInputRequired(TypedDict):
    service: InvoiceService
    sendEmail: bool


class IntegrationRuleInput(_IntegrationRuleInputRequired, total=False):
    allowAnonymousCustomer: bool
    cancelOnRefund: bool
    externalProductId: Optional[str]


class InutilizeNfe(TypedDict):
    companyId: str
    series: float
    start: float
    end: float
    justification: str


class _InvoiceRequired(TypedDict):
    # The kind of note. Always `nfse` here; NF-e and NFC-e answer `nfe` and `nfce`.
    type: Literal["nfse"]
    id: str
    companyId: str
    tenantId: str
    # Environment the invoice was issued in.
    environment: Literal["test", "live"]
    # Your own reference, sent as `externalId` on creation.
    externalId: Optional[str]
    # The `Idempotency-Key` the invoice was created with.
    idempotencyKey: Optional[str]
    # Fiscal status. `queued` and `processing` are in flight; `retry_pending`,
    # `reconciliation_required` and `manual_review` are unresolved emissions (see POST
    # /invoices/review); `authorized`, `rejected`, `failed` and `cancelled` are final;
    # `cancelling` is an authorized invoice whose cancellation event is being processed.
    status: Literal["queued", "processing", "authorized", "rejected", "retry_pending", "reconciliation_required", "manual_review", "failed", "cancelling", "cancelled"]
    # Whether the PDF and XML can be downloaded.
    documentsStatus: Literal["pending", "ready"]
    # Null when no e-mail was requested yet.
    emailStatus: Optional[Literal["queued", "sent", "failed"]]
    # Single lifecycle view derived from the other fields: `completed` means authorized, documents
    # ready and the requested e-mail resolved.
    stage: Literal["pending", "authorized", "documents_ready", "completed", "failed", "cancelled"]
    # Null for anonymous consumer invoices (tomador omitted from the DPS).
    customerSnapshot: Optional[CustomerSnapshot]
    serviceSnapshot: ServiceSnapshot
    # Calculated taxes. Its keys depend on the tax regime and may grow; use POST
    # /invoices/calculate to preview them.
    taxSnapshot: Dict[str, Any]
    # Gross amount in BRL (2 decimals).
    amount: float
    currency: str
    competenceDate: str
    dpsId: Optional[str]
    dpsSeries: Optional[str]
    # The DPS number, a JSON integer (at most 15 digits, within the safe integer range of
    # JavaScript). The leading zeros of the printed number are not kept.
    dpsNumber: Optional[int]
    # NFS-e access key (50 digits), once authorized.
    accessKey: Optional[str]
    # The NFS-e number, a JSON integer (at most 15 digits, within the safe integer range of
    # JavaScript). The leading zeros of the printed number are not kept.
    nfseNumber: Optional[int]
    fiscalProvider: str
    fiscalSchemaVersion: str
    issuedAt: Optional[str]
    authorizedAt: Optional[str]
    # Rejection or failure code of the last attempt: an `E`-prefixed Sefin rule (E0014) or one of
    # Corvo (DPS_NUMBER_ALREADY_USED, DPS_NUMBER_BELOW_CURRENT, ...).
    lastErrorCode: Optional[str]
    lastErrorMessage: Optional[str]
    lastErrorProvider: Optional[str]
    documentsReadyAt: Optional[str]
    lastEmailStatus: Optional[Literal["queued", "sent", "failed"]]
    lastEmailSentAt: Optional[str]
    # The certificate that signed the last attempt that reached the government (an office
    # certificate in the office mode). Null when none yet, or for a simulated note. Never carries
    # the holder tax id.
    certificate: Optional[SigningCertificate]
    # Who asked for the note: only the kind of requester and a label, never the id of a user or an
    # API key.
    authorizedBy: Optional[InvoiceRequester]
    createdAt: str
    updatedAt: str


class InvoiceEmailSnapshot(TypedDict, total=False):
    """Whether the e-mail to the customer was requested."""

    send: bool


class InvoiceWarningsItem(TypedDict):
    code: Literal["MEI_LIMIT_EXCEEDED", "MEI_LIMIT_TOLERANCE_EXCEEDED"]
    message: str


class Invoice(_InvoiceRequired, total=False):
    # Justification given when the cancellation was requested
    cancellationDescription: Optional[str]
    # Reason given when the cancellation was requested
    cancellationReason: Optional[Literal["issue_error", "service_not_provided", "other"]]
    # Set when the cancellation was requested while the invoice was being issued (processing); it
    # is cancelled at the Sefin as soon as it is authorized
    cancellationRequestedAt: Optional[str]
    # When the invoice reached cancelled
    cancelledAt: Optional[str]
    # Deduction from the ISS tax base declared by the issuer.
    deduction: float
    # Unconditional discount applied to the amount.
    discount: float
    # Whether the e-mail to the customer was requested.
    emailSnapshot: InvoiceEmailSnapshot
    # What the national portal reported after authorization (customer rejected the invoice, or the
    # portal blocked it).
    portalFlag: Optional[Literal["taker_rejected", "blocked"]]
    scheduledFor: Optional[str]
    # On a substitute: the invoice it replaces.
    substitutesInvoiceId: Optional[str]
    substitutionDescription: Optional[str]
    # Only on the answer that issues the note, when it passes the yearly MEI limit. The note is
    # issued all the same.
    warnings: List[InvoiceWarningsItem]


class InvoiceBatch(TypedDict):
    total: float
    accepted: float
    rejected: float
    # One entry per request item, in the order they were sent.
    results: List[InvoiceBatchResult]


class _InvoiceBatchErrorRequired(TypedDict):
    code: str
    message: str


class InvoiceBatchError(_InvoiceBatchErrorRequired, total=False):
    # Field-level details, when the error has them (a list of issues for validation errors).
    details: Union[List[Dict[str, Any]], Dict[str, Any]]


class _InvoiceBatchItemRequired(TypedDict):
    # Gross amount in BRL, at most 2 decimals.
    amount: float
    # Competence date (ISO 8601). Without `options.type` it cannot be in the future (422
    # `ERROR_FUTURE_DATE`). With `options.type` SCHEDULE or RECURRING it is the date of the first
    # run, from tomorrow on.
    competenceDate: str
    service: InvoiceService


class InvoiceBatchItem(_InvoiceBatchItemRequired, total=False):
    # Company id. Required unless `companyTaxId` is sent; wins if both are sent.
    companyId: str
    # Company CNPJ (punctuation optional). Required unless `companyId` is sent.
    companyTaxId: str
    # Customer (tomador). Optional — omit or send an empty object for anonymous consumer invoices;
    # the tomador is then omitted from the DPS.
    customer: InvoiceCustomer
    # Deduction from the ISS tax base declared by the issuer, in BRL (> 0 and < amount - discount,
    # max 2 decimals). Sent in the DPS as vDedRed/vDR. The issuer is responsible for the declared
    # value; Corvo does not check whether the deduction is allowed for the service or
    # municipality.
    deduction: float
    # Unconditional discount (>= 0 and <= amount, max 2 decimals). Validated, never silently
    # truncated.
    discount: float
    # Whether to e-mail the invoice to the customer once it is authorized (needs
    # `customer.email`).
    email: bool
    # Your own reference. Returned on the invoice and usable as a filter in GET /invoices.
    externalId: str
    # Per-item idempotency key. Repeating the batch with the same keys never issues twice: the
    # saved invoice comes back with replayed true.
    idempotencyKey: str
    # Free text printed on the invoice as complementary information (DPS serv/infoCompl/xInfComp).
    # Does not change any tax.
    notes: str
    options: InvoiceOptions
    # Purchase order, service order or project number the customer asked to see on the invoice.
    # Sent in the DPS as serv/infoCompl/xPed and printed on the DANFSe. Does not change any tax.
    purchaseOrder: str


class _InvoiceBatchResultRequired(TypedDict):
    # Position of the item in the request, starting at 0.
    index: float
    status: Literal["accepted", "rejected"]


class InvoiceBatchResult(_InvoiceBatchResultRequired, total=False):
    # Present when status is rejected. Rejected items are not saved.
    error: InvoiceBatchError
    # Present when status is accepted.
    invoice: Invoice
    # True when the item repeated an idempotencyKey already saved with the same payload: the
    # existing invoice is returned and nothing new is written.
    replayed: bool


class InvoiceCalculation(TypedDict):
    preEmission: Literal[True]
    status: Literal["ready", "blocked"]
    disclaimer: str
    competenceDate: str
    taxRegime: Optional[Literal["MEI", "SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL", "OUTRO_REGIME", "UNKNOWN"]]
    classification: Optional[Classification]
    applicability: Optional[Applicability]
    taxes: CalculatedTaxes
    withholdings: List[WithholdingAmount]
    netReceivableAmount: Optional[str]
    collectionWaived: Optional[bool]
    calculation: Optional[CalculationMetadata]
    warnings: List[FiscalWarning]
    pendingFields: List[PendingField]
    blocking: Optional[Blocking]
    trace: List[CalculationTrace]


class InvoiceCustomer(TypedDict, total=False):
    address: Union[InvoiceCustomerAddress, CustomerAddress]
    # Where the invoice is e-mailed when `email` is true.
    email: str
    # Customer outside Brazil. Cannot be sent with taxId (CPF/CNPJ) or address; name is then
    # required. It does not declare a service export: the invoice keeps its tax treatment.
    foreign: ForeignCustomer
    # Customer name. May be omitted only when the customer was already saved: the name is then
    # filled from the CPF/CNPJ. Otherwise it is required (422 customer.name).
    name: str
    # CPF (11 digits) or CNPJ (14 digits), punctuation optional.
    taxId: str


class InvoiceCustomerAddress(TypedDict, total=False):
    city: str
    # IBGE code of the customer city, 7 digits (DPS cMun). Required when the ISS is withheld.
    cityCode: str
    complement: Optional[str]
    country: str
    # District (DPS xBairro). Required when the ISS is withheld.
    district: str
    # Incidence municipality (7 digits, IBGE code), when known. Used as the city code when
    # `cityCode` is not sent.
    municipalityCode: str
    # Street number (DPS nro). Required when the ISS is withheld.
    number: str
    state: str
    street: str
    zip: str


class InvoiceDownloadUrl(TypedDict):
    downloadUrl: str
    expiresAt: str
    fileName: str
    mimeType: Literal["application/pdf", "application/xml"]


class InvoiceEmailRequest(TypedDict):
    emailId: str
    status: str


class InvoiceEvent(TypedDict):
    id: str
    invoiceId: str
    # An invoice status.
    fromStatus: Optional[str]
    # An invoice status.
    toStatus: str
    reason: Optional[str]
    createdAt: str
    source: Optional[Literal["portal"]]
    # Portal event type, such as REJEICAO_TOMADOR.
    portalEvent: Optional[str]
    portalNsu: Optional[str]


class InvoiceOptions(TypedDict, total=False):
    email: EmailOptions
    # Required when type is RECURRING; not allowed otherwise.
    recurrence: RecurrenceOptions
    # SCHEDULE and RECURRING do not issue now: they create a schedule (HTTP 202 with the schedule)
    # and competenceDate is the date of the first run, from tomorrow on. Runs happen at 09:00
    # America/Sao_Paulo on business days (Monday to Friday); a weekend date runs on Monday, and
    # the note takes the competence of the day it runs.
    type: Literal["IMMEDIATE", "SCHEDULE", "RECURRING"]


InvoiceOverview = TypedDict("InvoiceOverview", {"counts": "OverviewCounts", "dailyActivity": "List[OverviewDay]", "from": "str", "period": "Literal[\"7d\", \"30d\"]", "recentInvoices": "List[Union[Invoice, OverviewNfeItem]]", "timezone": "str", "to": "str"}, total=True)

class InvoiceRequester(TypedDict):
    # The kind of requester.
    type: str
    # A readable name of the kind.
    label: str


class InvoiceReviewResultResultsItemVariant0(TypedDict):
    id: str
    outcome: Literal["accepted"]


class InvoiceReviewResultResultsItemVariant1(TypedDict):
    id: str
    outcome: Literal["skipped"]
    # `dps_used_by_other_nfse`: retry refused because the portal already has this DPS number on
    # another NFS-e; discard the invoice and issue the sale again (it gets a new number).
    reason: Literal["not_found", "not_in_manual_review", "changed", "dps_used_by_other_nfse"]


class InvoiceReviewResult(TypedDict):
    # One entry per distinct id sent, in the order sent.
    results: List[Union[InvoiceReviewResultResultsItemVariant0, InvoiceReviewResultResultsItemVariant1]]


class InvoiceService(TypedDict, total=False):
    # National service code (6 digits). Inherits company.defaultServiceCode when omitted, then
    # 100901 (LC 116 item 10.09).
    code: str
    description: str
    # RTC fiscal classification for the service. Optional; passed through to the fiscal engine.
    fiscal: ServiceFiscal
    # Foreign trade data (DPS serv/comExt). Required when `customer.foreign` is sent: without it
    # the Sefin rejects the invoice with E0330, so the API answers 422 before queueing.
    foreignTrade: ForeignTrade
    # Place of service (7 digits). Inherits company.municipalityCode when omitted.
    municipalityCode: str
    # Service profile id (UUID). Optional fiscal classification profile.
    serviceProfileId: str


class InvoiceSummary(TypedDict):
    """What `GET /invoices?type=all` shows of each document. Read the whole document with `GET /invoices/{id}`."""

    id: str
    type: Literal["nfse", "nfe", "nfce"]
    companyId: str
    environment: Literal["test", "live"]
    # The state, in the vocabulary of the type (NFS-e or NF-e statuses).
    status: str
    # NFS-e number or NF-e number.
    number: Optional[int]
    accessKey: Optional[str]
    # Gross amount (NFS-e) or `vNF` (NF-e), a decimal text.
    amount: Optional[str]
    externalId: Optional[str]
    issuedAt: Optional[str]
    createdAt: str
    # Who the note is for; null on a sale to an unidentified consumer.
    customerName: Optional[str]
    # The service (NFS-e) or the first item (NF-e, NFC-e).
    description: Optional[str]
    # NF-e and NFC-e only.
    itemCount: Optional[int]
    scheduledFor: Optional[str]
    # NFS-e only: what the national portal says of the note.
    portalFlag: Optional[str]
    # Only on `rejected`, `denied` and `failed`.
    errorCode: Optional[str]
    errorMessage: Optional[str]


class _MeiLimitRequired(TypedDict):
    # False when the current fiscal profile of the company is not MEI: only `applicable` and
    # `year` come back.
    applicable: bool
    year: int


class MeiLimitRevenue(TypedDict):
    total: float
    # NFS-e, NF-e and NFC-e issued by Corvo, authorized and not cancelled.
    corvo: float
    # NFS-e issued outside Corvo that the national portal shows, minus the ones the portal
    # cancelled.
    portal: float
    # What was typed as billed outside Corvo.
    manual: float


class MeiLimit(_MeiLimitRequired, total=False):
    # Yearly limit in reais (`MEI_ANNUAL_LIMIT`, 81000 by default). Proportional in the year the
    # company opened.
    limit: float
    # NF-e and NFC-e issued outside Corvo only count when typed in manually.
    note: str
    openingDate: Optional[str]
    # Of the limit, one decimal.
    percentUsed: float
    # True in the year the company opened: `limit / 12 x months open`, the opening month counting
    # in full.
    proportional: bool
    # Up to the limit; 0 once it is passed.
    remaining: float
    revenue: MeiLimitRevenue
    # `near` from 80% of the limit, `exceeded` above 100%, `tolerance_exceeded` above 120%.
    status: Literal["ok", "near", "exceeded", "tolerance_exceeded"]
    # Up to this value (20% above the limit) the MEI pays tax on the excess and becomes ME the
    # next year. Above it the exclusion is retroactive to January.
    toleranceLimit: float


class MeiLimitWarning(TypedDict):
    code: Literal["MEI_LIMIT_EXCEEDED", "MEI_LIMIT_TOLERANCE_EXCEEDED"]
    # Plain text in Portuguese and English with the amounts. Never blocks the note.
    message: str


class MunicipalityAgreement(TypedDict):
    # Whether the municipality joined the national NFS-e system, as the Receita answered.
    status: Literal["not_checked", "active", "inactive", "unknown", "not_found"]
    checkedAt: Optional[str]
    agreementType: Optional[str]


class NfceCard(TypedDict, total=False):
    # Authorization number.
    cAut: str
    # CNPJ of the payment institution.
    cnpj: str
    # Card brand, 2 digits (table of the NT).
    tBand: str
    # 1 payment integrated with the sales system (needs `cnpj` and `cAut`), 2 not integrated.
    tpIntegra: Literal[1, 2]


class _NfceRequestRequired(TypedDict):
    companyId: str
    items: List[NfeItem]
    payments: List[NfcePayment]


class NfceRequest(_NfceRequestRequired, total=False):
    additionalInfo: str
    # Change (vTroco), up to 2 decimals.
    change: float
    # Issue in off-line contingency (`tpEmis` 9): the NFC-e is numbered, signed and returned at
    # once (`201`, status `contingency_pending`, with `qrCode`, `xmlUrl` and `pdfUrl`) and Corvo
    # transmits it when the SEFAZ answers, within 24 hours. Left out, the company option "issue
    # off-line automatically" decides when the SEFAZ cannot be reached; without it the NFC-e goes
    # the normal way (`202`).
    contingency: Literal["offline"]
    externalId: str
    # Buyer presence: 1 in person, 4 delivery (needs the consumer CPF/CNPJ, name and address), 5
    # in person outside the issuer establishment.
    indPres: Literal[1, 4, 5]
    recipient: NfceRecipient
    # Send the XML and the DANFCE to the e-mail of the consumer once the NFC-e is authorized. Only
    # when there is an e-mail; never in the dry-run.
    sendEmail: bool


class NfceInvoiceRequest(NfceRequest):
    # Selects the NFC-e (model 65, sale to the final consumer) instead of the NFS-e.
    type: Literal["nfce"]


class _NfceOfflineAcceptedRequired(TypedDict):
    type: Literal["nfce"]
    id: str
    status: Literal["queued", "contingency_pending", "processing", "authorized", "rejected", "denied", "retry_pending", "reconciliation_required", "manual_review", "cancelling", "cancelled", "discarded"]
    # The 44-character key of the NFC-e (`tpEmis` 9 at position 35).
    accessKey: str
    # The QR Code v3 text of the off-line NFC-e, with the signature of the issuer. It is printed
    # on the DANFCE.
    qrCode: str
    # Path to download the signed XML (`GET /invoices/{id}/xml`).
    xmlUrl: str
    # Path to download the DANFCE with the notice "EMITIDA EM CONTINGÊNCIA" (`GET
    # /invoices/{id}/pdf`).
    pdfUrl: str


class NfceOfflineAccepted(_NfceOfflineAcceptedRequired, total=False):
    # Present (and true) on the `200` answer to a repeated `Idempotency-Key`: nothing new was
    # issued.
    replayed: Literal[True]


class _NfcePaymentRequired(TypedDict):
    # Payment means (tPag), 2 digits.
    tPag: str
    # Up to 2 decimals.
    amount: float


class NfcePayment(_NfcePaymentRequired, total=False):
    # Cards, PIX and other electronic payments. The SEFAZ requires it with `tPag` 03, 04 and 17
    # (rejection 391): left out, Corvo sends `tpIntegra` 2 (not integrated).
    card: NfceCard


class NfceRecipient(TypedDict, total=False):
    # Required for a delivery sale (`indPres` 4).
    address: NfeAddress
    email: str
    name: str
    # CPF or CNPJ of the consumer. Required from the limit of the state (R$ 10.000,00 by default).
    taxId: str


class NfeTotals(TypedDict):
    vProd: str
    vDesc: str
    vFrete: str
    vSeg: str
    vOutro: str
    vNF: str


class _NfeRequired(TypedDict):
    # `nfe` (model 55) or `nfce` (model 65). An NFS-e has no `type` field: a document without it
    # is an NFS-e.
    type: Literal["nfe", "nfce"]
    id: str
    companyId: str
    environment: Literal["test", "live"]
    model: Literal[55, 65]
    status: Literal["queued", "contingency_pending", "processing", "authorized", "rejected", "denied", "retry_pending", "reconciliation_required", "manual_review", "cancelling", "cancelled", "discarded"]
    series: Optional[int]
    # Assigned when the first attempt is made; it never changes.
    number: Optional[int]
    # The 44-character key of the current attempt. A resubmission after a rejection draws a new
    # key and keeps the number.
    accessKey: Optional[str]
    issuedAt: Optional[str]
    authorizedAt: Optional[str]
    protocol: Optional[str]
    cStat: Optional[str]
    xMotivo: Optional[str]
    natOp: str
    # The recipient as it went in the XML. `null` on a NFC-e sold to an unidentified consumer.
    recipient: Optional[Dict[str, Any]]
    items: List[Dict[str, Any]]
    totals: NfeTotals
    # The payments (`tPag`, `amount`) and the change.
    payment: Dict[str, Any]
    additionalInfo: Optional[str]
    externalId: Optional[str]
    # The justification of the cancellation asked for.
    cancelReason: Optional[str]
    cancelRequestedAt: Optional[str]
    # True once the XML (`nfeProc`) and the DANFE can be downloaded; they stay available after a
    # cancellation.
    documentsReady: bool
    documentsReadyAt: Optional[str]
    # Same as for an NFS-e: `ready` once the XML and the DANFE are stored (the same as
    # `documentsReady`).
    documentsStatus: Literal["pending", "ready"]
    # Same as for an NFS-e: `completed` means authorized, documents ready and the requested e-mail
    # resolved.
    stage: Literal["pending", "authorized", "documents_ready", "completed", "failed", "cancelled"]
    # The e-mail with the XML and the DANFE to the recipient.
    emailStatus: Optional[Literal["queued", "sent", "failed"]]
    emailSentAt: Optional[str]
    # How many times the XML was built and signed (1 on the first send).
    attempt: int
    lastError: Optional[NfeError]
    # When Corvo looks at the SEFAZ again, if it does.
    nextCheckAt: Optional[str]
    createdAt: str
    updatedAt: str


class Nfe(_NfeRequired, total=False):
    # When it was issued in contingency (`dhCont`): off-line for a NFC-e (`tpEmis` 9) or through
    # the SVC for a NF-e (`tpEmis` 6 or 7). `null` when it was issued normally.
    contingencyAt: Optional[str]
    # NFC-e only: the limit (24 hours) to transmit an off-line NFC-e. Corvo warns by e-mail and
    # webhook after 20 hours.
    contingencyDeadlineAt: Optional[str]
    # The reason of the contingency emission (`xJust`), for a NFC-e off-line or a NF-e through the
    # SVC.
    contingencyReason: Optional[str]
    # NF-e only: the `tpEmis` of the current key. `1` normal, `6` issued through the SVC-AN and
    # `7` through the SVC-RS (the SEFAZ Virtual de Contingência, used when the SEFAZ of the state
    # is out). Absent on a NFC-e.
    emissionType: int
    # NF-e only, and only on `GET /invoices/{id}`: the cancellation and the correction letters
    # (CC-e) with their own `status` (`pending`, `registered` or `rejected`), `protocol` and
    # dates, oldest first. Absent on a list and on a NFC-e.
    fiscalEvents: List[NfeEvent]
    # NFC-e only: the QR Code (`infNFeSupl`) of the current attempt. Absent on an NF-e.
    qrCode: Optional[str]
    # NFC-e only: the address to consult the note by its key (`infNFeSupl`). Absent on an NF-e.
    urlChave: Optional[str]


class _NfeAcceptedRequired(TypedDict):
    type: Literal["nfe", "nfce"]
    id: str
    status: Literal["queued", "contingency_pending", "processing", "authorized", "rejected", "denied", "retry_pending", "reconciliation_required", "manual_review", "cancelling", "cancelled", "discarded"]


class NfeAccepted(_NfeAcceptedRequired, total=False):
    # Present (and true) when the same `Idempotency-Key` with the same body had already created
    # this NF-e: nothing new was written.
    replayed: Literal[True]
    # Only when the note passes the yearly MEI limit. The note is issued all the same.
    warnings: List[MeiLimitWarning]


class _NfeAddressRequired(TypedDict):
    street: str
    number: str
    district: str
    # CEP, 8 digits.
    zip: str
    # IBGE code, 7 digits.
    cityCode: str
    city: str
    state: str


class NfeAddress(_NfeAddressRequired, total=False):
    complement: Optional[str]


class _NfeErrorRequired(TypedDict):
    # `validation`: the SEFAZ rejected or denied the note, fix what the message says.
    # `communication`: the SEFAZ did not answer; Corvo checks by the key, you do not resend.
    # `configuration`: complete the company or the release.
    type: Literal["communication", "validation", "configuration"]
    # The cStat of a SEFAZ rejection (`225`), or a Corvo code (`SEFAZ_NO_ANSWER`,
    # `SEFAZ_UNAVAILABLE`, `CERTIFICATE_NOT_FOUND`...).
    code: str
    message: str


class NfeError(_NfeErrorRequired, total=False):
    # What to do about a known SEFAZ rejection.
    hint: str


class NfeEvent(TypedDict):
    id: str
    documentId: str
    type: Literal["cancellation", "correction"]
    # 110111 cancellation, 110110 correction letter (CC-e).
    tpEvento: Literal["110111", "110110"]
    # `nSeqEvento`: always 1 for a cancellation; the n-th letter for a correction (at most 20).
    sequence: int
    # `pending_check`: the SEFAZ did not answer; Corvo checks by the key and does not send
    # another.
    status: Literal["pending", "pending_check", "registered", "rejected"]
    # The justification or the correction.
    text: Optional[str]
    protocol: Optional[str]
    cStat: Optional[str]
    # The SEFAZ reason, as it came.
    xMotivo: Optional[str]
    createdAt: str
    updatedAt: str


class NfeIntermediary(TypedDict):
    # CNPJ of the platform (marketplace) where the sale was made.
    cnpj: str
    # `idCadIntTran`: the name or id of the seller registered on the platform.
    id: str


class _NfeInutilizationRequired(TypedDict):
    id: str
    companyId: str
    environment: Literal["test", "live"]
    model: Literal[55, 65]
    series: int
    start: int
    end: int
    justification: str
    # `homologada`: the SEFAZ voided the range. `rejected`: it refused, and the range is free for
    # a new request.
    status: Literal["pending", "homologada", "rejected"]
    protocol: Optional[str]
    cStat: Optional[str]
    xMotivo: Optional[str]
    createdAt: str
    updatedAt: str


class NfeInutilization(_NfeInutilizationRequired, total=False):
    # Present when the same `Idempotency-Key` with the same body had already created this request.
    replayed: Literal[True]


class _NfeRequestRequired(TypedDict):
    companyId: str
    recipient: NfeRecipient
    items: List[NfeItem]
    payments: List[NfePayment]


class NfeRequest(_NfeRequestRequired, total=False):
    additionalInfo: str
    # Change (vTroco), up to 2 decimals.
    change: float
    externalId: str
    finNfe: Literal[1]
    # Buyer presence (`indPres`): 1 in person, 2 internet, 3 phone, 4 delivery, 5 in person
    # outside the store, 9 other non-presential. Defaults to 2 with an `intermediary`, else 1. A
    # non-presential sale (2, 3, 4, 9) carries `indIntermed`: 1 with an `intermediary`, else 0
    # (own site or channel). `indPres` 0 (NF-e that is not a sale, such as an adjustment) is not
    # supported.
    indPres: Literal[1, 2, 3, 4, 5, 9]
    # Sale made on a third-party platform (marketplace such as TikTok Shop): `indIntermed` 1 and
    # `infIntermed` with the CNPJ of the platform and the id of the seller there. Not with
    # `indPres` 5 (rule B25c-20).
    intermediary: Optional[NfeIntermediary]
    # Defaults to the one of the company.
    natOp: str
    # Send the XML and the DANFE to the e-mail of the recipient once the NF-e is authorized. Only
    # when the recipient has an e-mail; never in the dry-run.
    sendEmail: bool
    # DANFE layout: 1 portrait, 2 landscape.
    tpImp: Literal[1, 2]


class _NfeInvoiceRequestRequired(NfeRequest):
    # Selects the NF-e (model 55) instead of the NFS-e.
    type: Literal["nfe"]


class _NfeInvoiceRequestOptionsRecurrenceRequired(TypedDict):
    frequency: Literal["WEEKLY", "BIWEEKLY", "MONTHLY"]


class NfeInvoiceRequestOptionsRecurrence(_NfeInvoiceRequestOptionsRecurrenceRequired, total=False):
    endsOn: str


class NfeInvoiceRequestOptions(TypedDict, total=False):
    """Only to schedule: `type` `SCHEDULE` (once) or `RECURRING` (needs `recurrence.frequency`). Same rules as the NFS-e. A NFC-e cannot be scheduled (`422 INVOICE_OPERATION_NOT_SUPPORTED`)."""

    recurrence: NfeInvoiceRequestOptionsRecurrence
    type: Literal["SCHEDULE", "RECURRING"]


class NfeInvoiceRequest(_NfeInvoiceRequestRequired, total=False):
    # Only with `options.type` `SCHEDULE` or `RECURRING`: the day of the first run, from tomorrow
    # on.
    competenceDate: str
    # Only to schedule: `type` `SCHEDULE` (once) or `RECURRING` (needs `recurrence.frequency`).
    # Same rules as the NFS-e. A NFC-e cannot be scheduled (`422
    # INVOICE_OPERATION_NOT_SUPPORTED`).
    options: NfeInvoiceRequestOptions


class _NfeItemRequired(TypedDict):
    code: str
    description: str
    # NCM, 8 digits.
    ncm: str
    # CFOP, 4 digits.
    cfop: str
    unit: str
    # Up to 4 decimals.
    quantity: float
    # Up to 10 decimals.
    unitPrice: float


class NfeItem(_NfeItemRequired, total=False):
    cest: Optional[str]
    # Up to 2 decimals.
    discount: float
    # Up to 2 decimals.
    freight: float
    # GTIN, or leave out for "SEM GTIN".
    gtin: Optional[str]
    # Up to 2 decimals.
    insurance: float
    # Up to 2 decimals.
    other: float
    # Left out, the Simples defaults of the company apply (ICMSSN102, PIS/COFINS CST 49).
    tax: NfeItemTax
    # Approximate value of the taxes of the item (Lei 12.741/2012), up to 2 decimals. Left out,
    # Corvo fills it from the IBPT table (by NCM and the UF of the issuer); what you send wins. If
    # the table or the NCM is missing, vTotTrib stays out and the answer warns
    # `IBPT_TABLE_UNAVAILABLE` or `IBPT_NCM_NOT_FOUND`.
    vTotTrib: float


class NfeItemTax(TypedDict, total=False):
    cofinsCst: str
    # Simples Nacional CSOSN. 101 gives the credit (needs the `pCredSN` of the company settings or
    # of this item); 500 is ICMS charged before by substitution.
    csosn: Literal["102", "101", "400", "500"]
    origin: float
    # CSOSN 101: rate of the credit in percent (up to 4 decimals). Left out, the one of the
    # company settings is used.
    pCredSN: float
    pisCst: str
    # CSOSN 500, informational: ICMS-ST rate in percent (up to 4 decimals).
    pST: float
    # CSOSN 500, informational: base of the ICMS-ST withheld before. Send it with `pST` and
    # `vICMSSTRet`.
    vBCSTRet: float
    # CSOSN 101: value of the credit (`vCredICMSSN`), up to 2 decimals. Left out, it is the value
    # of the item times `pCredSN`.
    vCredICMSSN: float
    # CSOSN 500, informational: ICMS-ST withheld before.
    vICMSSTRet: float
    # CSOSN 500, informational: ICMS of the substitute.
    vICMSSubstituto: float


class NfeMarketplace(TypedDict):
    id: str
    companyId: str
    # How you call it, e.g. "TikTok Shop".
    name: str
    # CNPJ of the platform, 14 characters without punctuation.
    cnpj: str
    # Your store id on the platform (NF-e `idCadIntTran`).
    storeId: str
    createdAt: str


class NfeNumberGap(TypedDict):
    companyId: str
    series: int
    start: int
    # Inclusive: a single number has `start` = `end`.
    end: int


class _NfePaymentRequired(TypedDict):
    # Payment means (tPag), 2 digits.
    tPag: str
    # Up to 2 decimals.
    amount: float


class NfePayment(_NfePaymentRequired, total=False):
    # Cards, PIX and other electronic payments. The SEFAZ requires it with `tPag` 03, 04 and 17
    # (rejection 391): left out, Corvo sends `tpIntegra` 2 (not integrated).
    card: NfceCard


class NfeReadinessRegistrationsItem(TypedDict):
    stateRegistration: str
    enabled: bool


class NfeReadiness(TypedDict):
    companyId: str
    # True only when nothing is missing and the SEFAZ says the IE is enabled.
    ready: bool
    # `unavailable`: the UF has no consulta or the SEFAZ did not answer (nothing is known; check
    # the IE at the CCC). `sefaz_rejected`: the SEFAZ answered the consulta with a rejection; see
    # `sefazCStat` and `sefazReason`.
    status: Literal["ready", "ie_suggested", "ie_choose", "no_registration", "not_enabled", "not_credentialed", "ie_mismatch", "unavailable", "sefaz_rejected", "no_certificate", "company_incomplete"]
    # The status in a plain pt-BR sentence, ready to show.
    message: str
    stateRegistration: Optional[str]
    # The one enabled IE the SEFAZ has for the CNPJ, when there is exactly one.
    suggestedStateRegistration: Optional[str]
    registrations: List[NfeReadinessRegistrationsItem]
    # With `sefaz_rejected`: the cStat the SEFAZ answered.
    sefazCStat: Optional[str]
    # With `sefaz_rejected`: the xMotivo the SEFAZ answered.
    sefazReason: Optional[str]
    missing: List[str]
    checkedAt: Optional[str]


class _NfeRecipientRequired(TypedDict):
    # CPF or CNPJ (the alphanumeric CNPJ is accepted).
    taxId: str
    name: str
    # 1 contributor (needs `stateRegistration`), 2 exempt, 9 non-contributor.
    indIeDest: Literal[1, 2, 9]
    address: NfeAddress


class NfeRecipient(_NfeRecipientRequired, total=False):
    email: Optional[str]
    stateRegistration: Optional[str]


class NfeSettings(TypedDict):
    companyId: str
    stateRegistration: Optional[str]
    # 1 Simples Nacional, 4 MEI.
    crt: Optional[Literal[1, 4]]
    defaultSeries: int
    # Series of the NFC-e (model 65).
    nfceDefaultSeries: int
    # Deprecated and ignored: the NFC-e is always issued off-line (contingency) by itself when the
    # SEFAZ cannot be reached.
    nfceAutoOffline: bool
    defaultNatOp: str
    defaultCsosn: Literal["102", "101", "400", "500"]
    # Credit rate of the Simples Nacional (percent); required to issue with CSOSN 101.
    pCredSN: Optional[float]
    defaultOrigin: int
    defaultPisCst: str
    defaultCofinsCst: str
    enabledAt: Optional[str]
    missing: List[Literal["address_street", "address_number", "address_district", "address_zip", "address_city_code", "address_state", "state_registration", "crt"]]
    # Set only by `PUT`: the SEFAZ cadastro says the IE just saved will be refused. A warning,
    # never a block.
    registrationWarning: Optional[str]
    # Can the company issue NF-e/NFC-e? Live with `?check=sefaz`; otherwise the last conclusive
    # answer kept, or `null` when never checked.
    readiness: Optional[NfeReadiness]


NfeTimelineEntry = TypedDict("NfeTimelineEntry", {"at": "str", "cStat": "Optional[str]", "eventId": "Optional[str]", "from": "Optional[str]", "kind": "Literal[\"status\", \"event\"]", "sequence": "Optional[int]", "status": "str", "text": "Optional[str]", "tpEvento": "Optional[str]", "xMotivo": "Optional[str]"}, total=True)

class _NfeValidationRequired(TypedDict):
    valid: Literal[True]
    # The key the next NF-e would get. The number is only read, not reserved, and `cNF` is random,
    # so a real emission gets another key.
    accessKeyPreview: str


class NfeValidation(_NfeValidationRequired, total=False):
    # Only when the note would pass the yearly MEI limit. It never blocks the note.
    warnings: List[MeiLimitWarning]
    # The preview XML with a placeholder signature. Only with `includeXml=true`.
    xml: str


class NfseInvoiceRequest(CreateInvoice, total=False):
    # Optional: without it the request is an NFS-e, exactly as before.
    type: Literal["nfse"]


class _ObligationRequired(TypedDict):
    status: Literal["REQUIRED", "NOT_APPLICABLE", "UNSUPPORTED", "MISSING_CONFIGURATION"]


class Obligation(_ObligationRequired, total=False):
    missingFields: List[str]
    reason: str


class OverviewCounts(TypedDict):
    # NFS-e, NF-e and NFC-e authorized.
    authorized: float
    # Rejected (NF-e also denied).
    rejected: float
    # Queued and processing notes of every type.
    processing: float


class OverviewDay(TypedDict):
    date: str
    count: float


class OverviewNfeItem(TypedDict):
    id: str
    type: Literal["nfe", "nfce"]
    companyId: str
    environment: Literal["test", "live"]
    # NF-e status, e.g. `authorized` or `denied`.
    status: str
    number: Optional[float]
    accessKey: Optional[str]
    # Total of the note (`vNF`), a decimal text.
    amount: Optional[str]
    recipientName: Optional[str]
    externalId: Optional[str]
    authorizedAt: Optional[str]
    createdAt: str


class PackageSummary(TypedDict):
    month: str
    count: int
    # Sum of the gross amount of the authorized notes, in BRL, as a decimal string with two
    # places.
    total: str
    # Most notes a package can hold.
    limit: int
    companyName: str
    companyTaxId: str


class PendingField(TypedDict):
    field: str
    reason: str


class Plan(TypedDict):
    id: str
    slug: Literal["free", "self-hosted", "solo", "equipe", "empresa", "escala"]
    name: str
    description: str
    # Notes included per month.
    monthlyCreditAllowance: int
    dailyLimit: Optional[int]
    maxActiveCompanies: int
    # Price of each note above the allowance.
    creditUnitPriceCents: int
    throughputRps: float
    includesWebhooks: bool
    includesXmlDownload: bool
    includesPdfDownload: bool
    includesApiKeys: bool
    supportTier: Literal["community", "email", "priority"]
    active: bool
    createdAt: str
    updatedAt: str


class PlanPrice(TypedDict):
    slug: Literal["solo", "equipe", "empresa", "escala"]
    name: str
    # Notes included per month.
    monthlyAllowance: int
    # Full monthly price, in centavos.
    basePriceCents: int
    # Price per month in the chosen cycle (the annual cycle is discounted).
    monthlyEquivalentCents: int
    # What is charged at once for the chosen cycle.
    chargeTotalCents: int
    currency: Literal["BRL"]


class PortalStatusAuthoritiesItem(TypedDict):
    # An NF-e authority and environment: `nfe-<authority>-<tpAmb>`, `tpAmb` 1 production or 2
    # homologation.
    authority: str
    available: bool
    since: Optional[str]
    retryAt: Optional[str]


class PortalStatusConnectionAuthoritiesItem(TypedDict):
    # An enabled SEFAZ authority and environment, named like the breaker list above.
    authority: str
    # True when the last TCP probe reached its host.
    reachable: bool
    checkedAt: str


class PortalStatusConnection(TypedDict):
    # What the connection tests see: `portal_down` when the national portal is down, or a problem
    # on the Corvo side (`gov_unreachable_from_us`, `no_internet`, `emission_failures`). Invoices
    # wait in the queue and are sent once the connection is back.
    state: Literal["ok", "portal_down", "gov_unreachable_from_us", "no_internet", "emission_failures"]
    since: Optional[str]
    # True when the trouble is on the Corvo side, not the portal.
    ourSide: bool
    # What the last connection probe saw for each enabled SEFAZ authority; empty when none is
    # enabled or the data is not available.
    authorities: List[PortalStatusConnectionAuthoritiesItem]


class PortalStatus(TypedDict):
    environment: Literal["test", "live"]
    # False while emission is paused because the national portal stopped answering; invoices wait
    # in the queue.
    available: bool
    since: Optional[str]
    retryAt: Optional[str]
    # The NF-e authorities already used by emissions.
    authorities: List[PortalStatusAuthoritiesItem]
    connection: PortalStatusConnection


class _PostalAddressRequired(TypedDict):
    street: str
    number: str
    district: str
    city: str
    state: str
    zip: str


class PostalAddress(_PostalAddressRequired, total=False):
    complement: str


class _ProductCalculateRequestRequired(TypedDict):
    companyId: str
    items: List[CalculateItem]
    type: Literal["nfe", "nfce"]


class ProductCalculateRequest(_ProductCalculateRequestRequired, total=False):
    recipient: CalculateRecipient


class _ProductCalculationItemsItemIcmsSnRequired(TypedDict):
    csosn: str


class ProductCalculationItemsItemIcmsSn(_ProductCalculationItemsItemIcmsSnRequired, total=False):
    # Credit rate, CSOSN 101 only.
    pCredSN: str
    # Credit amount, CSOSN 101 only.
    vCredICMSSN: str


class ProductCalculationItemsItemApproximateTaxes(TypedDict):
    federal: str
    state: str
    municipal: str
    total: str
    percent: str
    source: Literal["IBPT"]
    version: str


class ProductCalculationItemsItem(TypedDict):
    nItem: int
    # Item amount, 2 decimal places.
    vProd: str
    # Approximate taxes of the item (Lei 12.741/2012): the value you sent, or the IBPT total; null
    # when unknown.
    vTotTrib: Optional[str]
    icmsSn: ProductCalculationItemsItemIcmsSn
    approximateTaxes: Optional[ProductCalculationItemsItemApproximateTaxes]
    # The IBS/CBS group of the item; null while the NF-e does not require it.
    ibsCbs: Optional[Dict[str, Any]]
    warnings: List[CalculationWarning]


class ProductCalculationTotals(TypedDict):
    vProd: str
    vTotTrib: Optional[str]
    vTotTribPercent: Optional[str]
    vCredICMSSN: str
    ibsCbs: Optional[Dict[str, Any]]


class ProductCalculation(TypedDict):
    items: List[ProductCalculationItemsItem]
    totals: ProductCalculationTotals
    # Warnings that belong to no single item.
    warnings: List[CalculationWarning]


class ProxyCertificate(TypedDict):
    id: str
    purpose: Literal["proxy"]
    status: Literal["active", "expired", "revoked"]
    serialNumber: str
    issuer: str
    validFrom: str
    validUntil: str
    # The name of the certificate holder, never the CPF or CNPJ.
    holderName: str
    holderKind: Literal["cpf", "cnpj", "unknown"]
    # How many companies issue with this certificate.
    companiesCount: int
    createdAt: str


class PurchasePreview(TypedDict):
    units: int
    unitPriceCents: int
    totalCents: int


class PutRules(TypedDict):
    rules: List[IntegrationRuleInput]


class _QuotaStatusRequired(TypedDict):
    canEmit: bool
    creditsRemaining: int
    avulsoBalance: int
    creditsUsed: int
    creditsReserved: int
    monthlyAllowance: int
    dailyUsage: int
    dailyLimit: Optional[int]
    # Companies of the workspace in the live (production) environment that were not deleted. Test
    # (homologação) companies are not counted, whatever their status. It is informative: it does
    # not block an emission.
    activeCompanies: int
    # Live companies the plan allows (999999 means no limit). The plan of a workspace with only
    # avulso credits is the free one (1). It is informative: no emission is refused for exceeding
    # it.
    maxActiveCompanies: int
    periodStart: Optional[str]
    periodEnd: Optional[str]


class QuotaStatus(_QuotaStatusRequired, total=False):
    # Why `canEmit` is false.
    reason: Literal["no_credits", "daily_limit_exceeded", "company_limit_exceeded", "plan_blocked", "workspace_limit_reached"]
    # Present when the workspace spends the notes of another workspace; the figures are its own.
    shared: bool


class _RecurrenceOptionsRequired(TypedDict):
    frequency: Literal["WEEKLY", "BIWEEKLY", "MONTHLY"]


class RecurrenceOptions(_RecurrenceOptionsRequired, total=False):
    # Last day the recurrence may run (inclusive). Without it the recurrence runs until paused or
    # cancelled.
    endsOn: str


class RegistryWarning(TypedDict):
    code: Literal["TAX_REGIME_REGISTRY_MISMATCH", "MEI_MUNICIPALITY_MISMATCH"]
    message: str


class ReplacedProxyCertificate(ProxyCertificate):
    # How many companies moved to the new certificate.
    movedCompanies: int
    # True when the new certificate belongs to a different holder than the old one: check that the
    # power of attorney also covers it.
    holderChanged: bool


class RequestInvoiceEmail(TypedDict, total=False):
    # Send to this address instead of the customer e-mail on the invoice.
    email: str
    # Replace the download link of the note: the link of the e-mails already sent stops working
    # and this e-mail carries a new one.
    regenerateLink: bool


class ResolveOperation(TypedDict, total=False):
    customer: SaleCustomer
    sendEmail: bool
    service: SaleService


class ReviewInvoices(TypedDict):
    # retry: send again with the same DPS (never issues twice). discard: reject only after the
    # portal confirms the DPS was never registered.
    action: Literal["retry", "discard"]
    invoiceIds: List[str]


class SaleAddress(TypedDict, total=False):
    city: str
    country: str
    municipalityCode: str
    state: str
    street: str
    zip: str


class _SaleCustomerRequired(TypedDict):
    taxId: str


class SaleCustomer(_SaleCustomerRequired, total=False):
    address: SaleAddress
    email: str
    name: str


class SaleService(TypedDict, total=False):
    code: str
    description: str


class _SavedCustomerRequired(TypedDict):
    # Identifier of the saved customer; use it in `/customers/{id}` for a customer abroad.
    id: str
    # CPF or CNPJ, digits only. Null for a customer abroad (see `foreign`).
    taxId: Optional[str]
    name: str
    email: Optional[str]
    address: Optional[CustomerAddress]
    # 1 contributor, 2 exempt, 9 non-contributor.
    indIeDest: Optional[Literal[1, 2, 9]]
    stateRegistration: Optional[str]
    lastUsedAt: str
    createdAt: str
    updatedAt: str


class SavedCustomer(_SavedCustomerRequired, total=False):
    foreign: Optional[SavedForeignCustomer]


class _SavedForeignCustomerRequired(TypedDict):
    # ISO 3166-1 alpha-2, never BR.
    country: str
    postalCode: str
    city: str
    region: str
    street: str
    number: str
    district: str


class SavedForeignCustomer(_SavedForeignCustomerRequired, total=False):
    complement: str
    # Why the customer has no NIF (DPS cNaoNIF).
    noTaxIdReason: Literal["exempt", "not_required"]
    # Tax id in the customer country (NIF).
    taxId: str


class SaveNfeMarketplace(TypedDict):
    name: str
    # CNPJ of the platform; punctuation is accepted.
    cnpj: str
    # Your store id on the platform (idCadIntTran).
    storeId: str


class Schedule(TypedDict):
    id: str
    # What each run issues: an NFS-e or an NF-e.
    type: Literal["nfse", "nfe"]
    kind: Literal["once", "recurring"]
    frequency: Optional[Literal["WEEKLY", "BIWEEKLY", "MONTHLY"]]
    status: Literal["active", "paused", "completed", "cancelled"]
    pause_reason: Optional[Literal["customer", "failures"]]
    company_id: str
    anchor_on: str
    next_run_on: Optional[str]
    ends_on: Optional[str]
    # Failed attempts in a row on the pending run (0 to 3).
    attempts: float
    last_run_on: Optional[str]
    # The invoice body each run issues.
    invoice: Dict[str, Any]
    created_at: str


class ScheduleRun(TypedDict):
    id: str
    # The due date (may be a weekend day).
    occurrence_on: str
    # The day it actually ran.
    ran_on: str
    attempt: float
    outcome: Literal["issued", "failed"]
    invoice_id: Optional[str]
    error_code: Optional[str]
    error_message: Optional[str]
    created_at: str


class SendAccountantPackage(TypedDict):
    month: str


class ServiceFavorite(TypedDict):
    id: str
    tenantId: str
    companyId: str
    # A service fills the NFS-e; a product fills the NF-e and NFC-e items.
    kind: Literal["service", "product"]
    label: str
    description: str
    # Service only.
    serviceCode: Optional[str]
    # Default amount, in cents.
    amountCents: Optional[int]
    municipalityCode: Optional[str]
    # Product: your own code.
    code: Optional[str]
    gtin: Optional[str]
    # Product: 8 digits.
    ncm: Optional[str]
    cest: Optional[str]
    cfop: Optional[str]
    unit: Optional[str]
    # Product: price of one unit, in reais.
    unitPrice: Optional[float]
    csosn: Optional[Literal["102", "101", "400", "500"]]
    origin: Optional[int]
    createdAt: str


class ServiceFiscal(TypedDict, total=False):
    # Tax classification code — cClassTrib (6 digits, [0-9]{6}).
    classCode: str
    # IBS/CBS tax situation code — CST (3 digits, [0-9]{3}). Send it together with `classCode` and
    # `operationIndicator`.
    cst: str
    # NBS code (9 digits, [0-9]{9}).
    nbsCode: str
    # Operation indicator — cIndOp (6 digits, [0-9]{6}).
    operationIndicator: str


class _ServiceSnapshotRequired(TypedDict):
    description: str
    code: str
    municipalityCode: str


class ServiceSnapshot(_ServiceSnapshotRequired, total=False):
    # RTC fiscal classification (nbsCode, cst, classCode, ...).
    fiscal: Dict[str, str]
    # Foreign trade data sent in the DPS (serv/comExt): serviceMode, relationship, currency,
    # amountInCurrency, supportMechanismProvider, supportMechanismTaker, temporaryGoodsMovement
    # and the optional fields.
    foreignTrade: Dict[str, Any]
    # Complementary information printed on the invoice (DPS xInfComp).
    notes: str
    # Customer purchase order (DPS xPed).
    purchaseOrder: str
    serviceProfileId: str


class _ServiceTaxProfileApproximateTaxRatesRequired(TypedDict):
    federal: str
    municipal: str


class ServiceTaxProfileApproximateTaxRates(_ServiceTaxProfileApproximateTaxRatesRequired, total=False):
    state: str


class ServiceTaxProfile(TypedDict):
    id: str
    tenantId: str
    companyId: str
    name: str
    serviceCode: str
    municipalServiceCode: Optional[str]
    nbsCode: Optional[str]
    cst: Optional[str]
    classCode: Optional[str]
    operationIndicator: Optional[str]
    operationNature: Literal["SERVICE", "GOODS", "MIXED", "PARTNER_SALON"]
    regimeApplicability: List[Literal["MEI", "SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL", "OUTRO_REGIME", "UNKNOWN"]]
    incidenceMunicipalityCode: Optional[str]
    issTaxation: Optional[Literal["NORMAL", "FIXED", "EXEMPT"]]
    issRate: Optional[str]
    issWithholdingDefault: bool
    withholdingPolicy: Literal["UNKNOWN", "NONE_CONFIRMED", "CONFIGURED"]
    withholdingRates: WithholdingRates
    # Inclusive.
    effectiveFrom: str
    # Exclusive.
    effectiveUntil: Optional[str]
    classificationSource: str
    reviewStatus: Literal["unreviewed", "approved", "rejected"]
    catalogVersion: Optional[str]
    pisCofinsCst: Optional[str]
    approximateTaxRates: Optional[ServiceTaxProfileApproximateTaxRates]
    createdAt: str


class SetDpsSequence(TypedDict, total=False):
    # The number of the last DPS the company already issued in this series (see the DPS number in
    # the last note, PDF or XML). The next note uses the following number.
    lastNumber: int
    # The DPS series, a number from 1 to 99999 without leading zeros. It only changes before the
    # company reserves its first DPS number in this environment (otherwise DPS_SERIES_LOCKED). The
    # numbering of the new series starts from scratch.
    series: str


class SetMeiManualRevenue(TypedDict):
    year: float
    # Reais billed outside Corvo in the year (0 clears it).
    amount: float


class Settings(TypedDict):
    # Whether the workspace is in the office mode: companies issue with a certificate shared by
    # the office.
    proxyMode: bool
    # The series new companies start with, set by you. Null: the default of the mode.
    defaultDpsSeries: Optional[str]
    # The series a new company really gets: `defaultDpsSeries`, else the default of the mode (2 in
    # the office mode, 1 otherwise).
    effectiveDefaultDpsSeries: str
    # Whether this installation lets the office mode be turned on (`NFSE_PROXY_MODE_ENABLED`).
    proxyModeAvailable: bool


class SigningCertificate(TypedDict):
    id: str


class _SubstituteInvoiceRequired(TypedDict):
    # Why the invoice is being substituted. Sent in the DPS as subst/xMotivo.
    description: str


class SubstituteInvoice(_SubstituteInvoiceRequired, total=False):
    # New notes. Omit to keep the original; send an empty text to remove it.
    notes: str
    # New purchase order. Omit to keep the original; send an empty text to remove it.
    purchaseOrder: str
    service: SubstituteService


class SubstituteService(TypedDict, total=False):
    # New service description.
    description: str


class TaxAmount(TypedDict):
    base: str
    rate: str
    amount: str


class UpdateAccountantPackage(TypedDict, total=False):
    # null or blank turns the monthly send off.
    accountantEmail: Optional[str]


class UpdateCompany(TypedDict, total=False):
    address: Optional[CompanyAddress]
    # The certificate the company issues with, from the workspace (an office certificate or its
    # own). Null detaches the company. Needs the permission to view certificates as well.
    certificateId: Optional[str]
    # Default cTribNac. Null removes the default; omission preserves it.
    defaultServiceCode: Optional[str]
    legalName: str
    municipalityCode: str
    municipalReg: Optional[str]
    # Date the CNPJ opened (YYYY-MM-DD). In the year it opened, the MEI yearly limit is
    # proportional to the months open. Null removes it (the full limit is used).
    openingDate: Optional[str]
    # Send the municipal registration in the DPS.
    sendMunicipalReg: bool
    simpleNational: bool
    # Simples Nacional only: effective ISS rate (%) of your bracket. Only needed when a customer
    # withholds ISS. Ignored for MEI.
    simplesIssRate: Optional[str]
    # Simples Nacional only: effective total rate (%) of your DAS, sent in the invoice as
    # pTotTribSN. Required for Simples Nacional; ignored for MEI.
    simplesRate: str
    # Special tax regime (regEspTrib, RTC v1.01): 0 Nenhum, 1 Ato Cooperado, 2 Estimativa, 3
    # Microempresa Municipal, 4 Notário ou Registrador, 5 Profissional Autônomo, 6 Sociedade de
    # Profissionais. Empty string clears it.
    specialRegime: Literal["0", "1", "2", "3", "4", "5", "6"]
    taxRegime: Literal["MEI", "Simples Nacional", "Lucro Presumido", "Lucro Real"]
    tradeName: str


class UpdateCompanyNfeSettings(TypedDict, total=False):
    # Tax regime code (CRT). Leave it out: it follows the tax regime of the company (Simples
    # Nacional is 1, MEI is 4). Only send it to override.
    crt: Literal[1, 4]
    # Default COFINS CST (zeroed group, Simples Nacional).
    defaultCofinsCst: Literal["49"]
    # Default CSOSN of the items (Simples Nacional): 102 and 400 without credit, 101 with credit
    # (needs `pCredSN`), 500 ICMS charged before by substitution.
    defaultCsosn: Literal["102", "101", "400", "500"]
    # Nature of the operation used when the NF-e does not send one.
    defaultNatOp: str
    # Default origin of the goods.
    defaultOrigin: float
    # Default PIS CST (zeroed group, Simples Nacional).
    defaultPisCst: Literal["49"]
    # Series used by default on new NF-e.
    defaultSeries: float
    # Deprecated and ignored. The NFC-e is always issued off-line (contingency, tpEmis 9) by
    # itself when the SEFAZ cannot be reached. Still accepted so older integrations keep working.
    nfceAutoOffline: bool
    # Series used by default on new NFC-e (apart from the NF-e one).
    nfceDefaultSeries: float
    # Rate of the credit allowed by the Simples Nacional (`pCredSN`), in percent, up to 4
    # decimals. Required to issue with CSOSN 101 (the value of the credit, `vCredICMSSN`, is the
    # value of the item times this rate). Left out, the saved value stays; `null` clears it.
    pCredSN: Optional[float]
    # State registration (IE) of the company, digits (dots and dashes are accepted). Validated for
    # the state of the company; `ISENTO` is not valid for an issuer. Leave it out to use the IE
    # the SEFAZ has for the CNPJ (when there is exactly one enabled; else 422
    # `STATE_REGISTRATION_REQUIRED`).
    stateRegistration: str


class UpdateCredentials(TypedDict):
    credentials: Dict[str, str]


class UpdateCustomer(TypedDict, total=False):
    # Address used to fill the NF-e recipient. Send null to remove.
    address: Optional[CustomerAddress]
    # Send null to remove the saved email.
    email: Optional[str]
    # 1 contributor, 2 exempt, 9 non-contributor. Send null to remove.
    indIeDest: Optional[Literal[1, 2, 9]]
    name: str
    # State registration (IE). Send null to remove.
    stateRegistration: Optional[str]


class UpdateImportRow(TypedDict, total=False):
    # Fields of the invoice to change (same shape as POST /invoices).
    item: Dict[str, Any]


class UpdateSchedule(TypedDict, total=False):
    anchorOn: str
    endsOn: Optional[str]
    frequency: Literal["WEEKLY", "BIWEEKLY", "MONTHLY"]
    # Invoice body fields to change; merged over the stored body and validated like an emission.
    invoice: Dict[str, Any]


class UpdateServiceTaxProfile(TypedDict, total=False):
    # Approximate tax load in percent (Lei 12.741/2012, e.g. IBPT). When set, the note carries the
    # amounts per level (`vTotTrib`) instead of `simplesRate`.
    approximateTaxRates: Optional[ApproximateTaxRates]
    catalogVersion: Optional[str]
    # cClassTrib (6 digits). Goes together with `cst` and `operationIndicator`.
    classCode: Optional[str]
    classificationSource: str
    # IBS/CBS CST (3 digits). Send CST, `classCode` and `operationIndicator` together or leave all
    # three empty; otherwise 422 (`incomplete_classification`).
    cst: Optional[str]
    effectiveFrom: str
    effectiveUntil: Optional[str]
    incidenceMunicipalityCode: Optional[str]
    issRate: Optional[str]
    issTaxation: Optional[Literal["NORMAL", "FIXED", "EXEMPT"]]
    issWithholdingDefault: bool
    # Municipal tax code (cTribMun) sent in the DPS. It must be registered for the municipality,
    # or the Receita refuses the note (E0314).
    municipalServiceCode: Optional[str]
    name: str
    # NBS code (9 digits).
    nbsCode: Optional[str]
    # cIndOp (6 digits). Goes together with `cst` and `classCode`.
    operationIndicator: Optional[str]
    operationNature: Literal["SERVICE", "GOODS", "MIXED", "PARTNER_SALON"]
    # PIS/Cofins CST sent in the DPS with zeroed amounts: 04, 06, 07, 08, 09, 49 or 99.
    pisCofinsCst: Optional[str]
    regimeApplicability: List[Literal["MEI", "SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL", "OUTRO_REGIME", "UNKNOWN"]]
    serviceCode: str
    withholdingPolicy: Literal["UNKNOWN", "NONE_CONFIRMED", "CONFIGURED"]
    withholdingRates: Dict[str, str]


class UpdateTenantSettings(TypedDict, total=False):
    # DPS series new companies start with, a number from 1 to 99999. null goes back to the default
    # (2 in office mode, 1 otherwise).
    defaultDpsSeries: Optional[str]
    # Turns the office mode on or off. Turning it on needs the feature to be available on the
    # installation (PROXY_MODE_UNAVAILABLE otherwise); turning it off is refused while companies
    # still issue with an office certificate (PROXY_MODE_IN_USE).
    proxyMode: bool


class UpdateWorkspace(TypedDict, total=False):
    # Your own reference for the workspace (printable characters), unique among the workspaces of
    # your plan
    externalId: str
    # Notes per billing period; absent = unchanged, null removes the limit
    monthlyLimit: Optional[int]
    name: str


class _UpsertFiscalProfileRequired(TypedDict):
    # Tax regime for the new validity period.
    taxRegime: Literal["MEI", "SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL", "OUTRO_REGIME", "UNKNOWN"]


class UpsertFiscalProfile(_UpsertFiscalProfileRequired, total=False):
    # When true the new validity period is recorded as approved by the acting user.
    confirm: bool
    ibsCbsRegularFrom: Optional[str]
    ibsCbsRegularOption: bool
    simpleNational: bool
    # How a ME/EPP apportions federal and municipal taxes (DPS regApTribSN). SN (1): everything in
    # the DAS. ISS_MUNICIPAL (2): above the ISS sublimit, the ISS follows the municipal rate, so
    # the service tax profile needs issRate. REGULAR (3) is refused. Omit it for MEI.
    simplesApuracao: Optional[Literal["SN", "ISS_MUNICIPAL"]]
    # Special tax regime (regEspTrib, RTC v1.01): 0 Nenhum, 1 Ato Cooperado, 2 Estimativa, 3
    # Microempresa Municipal, 4 Notário ou Registrador, 5 Profissional Autônomo, 6 Sociedade de
    # Profissionais. Null means none.
    specialTaxRegime: Optional[Literal["0", "1", "2", "3", "4", "5", "6"]]
    # Start of the validity period (inclusive). Defaults to today. May be earlier than the whole
    # history, to cover competences before the company was registered.
    validFrom: str


class Webhook(TypedDict):
    id: str
    url: str
    events: List[WebhookEventType]
    # Set when an API key created it: it then only gets events of that environment.
    environment: Optional[Literal["test", "live"]]
    active: bool
    createdAt: str
    updatedAt: str


class _WebhookDeliveryRequired(TypedDict):
    id: str
    tenantId: str
    webhookConfigId: str
    eventType: str
    environment: Literal["test", "live"]
    url: str
    status: Literal["pending", "sent", "delayed", "failed", "manual_retry"]
    retryCount: int
    createdAt: str


class WebhookDelivery(_WebhookDeliveryRequired, total=False):
    # The NF-e the event is about (`nfe.*` events); `invoiceId` is absent for them.
    documentId: str
    durationMs: int
    errorMessage: str
    invoiceId: str
    lastError: str
    nextRetryAt: str
    payload: WebhookEvent
    responseBody: str
    statusCode: int
    # Only on a delivery to your webhooks for an event of a workspace that uses your plan: that
    # workspace.
    workspaceId: str


class _WebhookEventRequired(TypedDict):
    id: str
    # One of `WebhookEventType`, or `webhook.test`.
    type: str
    environment: Literal["test", "live"]
    createdAt: str
    data: Dict[str, Any]


class WebhookEvent(_WebhookEventRequired, total=False):
    # The workspace where the event happened. Always sent; absent only on events stored before
    # contract 0.7.0.
    workspaceId: str


class WebhookRetried(TypedDict):
    retried: Literal[True]


class WebhookStats(TypedDict):
    total: int
    sent: int
    failed: int
    pending: int
    delayed: int


class WebhookTestResultVariant0(TypedDict):
    sent: Literal[True]


class WebhookTestResultVariant1(TypedDict):
    sent: Literal[False]
    statusCode: Optional[int]
    error: str


class WebhookWithSecret(Webhook):
    # Signing secret. Shown only in this response: store it to verify deliveries.
    secret: str


class WithholdingAmount(TypedDict):
    base: str
    rate: str
    amount: str
    tax: Literal["ISS", "IRRF", "PIS", "COFINS", "CSLL", "INSS"]


class WithholdingRates(TypedDict, total=False):
    """Percent strings, e.g. "1.5"."""

    cofins: str
    csll: str
    inss: str
    irrf: str
    pis: str


class Workspace(TypedDict):
    # Send it in the `Corvo-Workspace` header.
    id: str
    name: str
    # Your own reference.
    externalId: Optional[str]
    # Notes per billing period; null = no limit.
    monthlyLimit: Optional[int]
    # Notes used in the current billing period.
    used: int
    # Notes left under `monthlyLimit`; null without a limit.
    remaining: Optional[int]
    createdAt: str


class WorkspaceUsageReport(TypedDict):
    periodStart: str
    periodEnd: str
    # Notes of the plan in the period; null with the key of a workspace that uses another one.
    included: Optional[int]
    # Notes used in the period, all rows together.
    used: int
    remaining: Optional[int]
    workspaces: List[WorkspaceUsageRow]


class WorkspaceUsageRow(TypedDict):
    id: str
    name: str
    externalId: Optional[str]
    monthlyLimit: Optional[int]
    used: int
    remaining: Optional[int]
    # True for the workspace of the plan itself.
    isPrincipal: bool



WebhookEventType = Literal["nfse.invoice.authorized", "nfse.invoice.rejected", "nfse.invoice.failed", "nfse.invoice.reconciliation_required", "nfse.invoice.manual_review", "nfse.invoice.documents_ready", "nfse.invoice.email_sent", "nfse.invoice.email_failed", "nfse.invoice.fiscal_discrepancy", "nfse.invoice.cancelled", "nfse.invoice.cancellation_rejected", "nfse.invoice.taker_rejected", "nfe.document.authorized", "nfe.document.rejected", "nfe.document.denied", "nfe.document.failed", "nfe.document.reconciliation_required", "nfe.document.manual_review", "nfe.document.documents_ready", "nfe.document.email_sent", "nfe.document.email_failed", "nfe.document.cancelled", "nfe.document.cancellation_rejected", "nfe.document.corrected", "nfe.inutilization.completed", "nfe.inutilization.rejected", "nfce.document.authorized", "nfce.document.rejected", "nfce.document.denied", "nfce.document.failed", "nfce.document.reconciliation_required", "nfce.document.manual_review", "nfce.document.documents_ready", "nfce.document.email_sent", "nfce.document.email_failed", "nfce.document.cancelled", "nfce.document.cancellation_rejected", "nfce.inutilization.completed", "nfce.inutilization.rejected", "nfce.contingency.deadline_near", "nfe.contingency.entered", "nfe.contingency.exited"]
WebhookTestResult = Union[WebhookTestResultVariant0, WebhookTestResultVariant1]
