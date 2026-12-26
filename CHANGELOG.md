# Changelog

## 0.7.0

Follows the public API contract 0.7.0 ([`spec/openapi.json`](spec/openapi.json), 128 operations). It needs an API that serves that contract.

### Added

- `corvo.workspaces`: `create` (with `idempotency_key`), `list` and `iterate` (`external_id`), `get`, `update`, `usage`.
- `Corvo-Workspace` header: `Corvo(workspace_id=)`, `corvo.with_workspace(id)` and a `workspace_id=` keyword on every operation whose contract lists it. The per-call value wins.
- Types `Workspace`, `WorkspaceCreateParams`, `WorkspaceUpdateParams`, `WorkspaceUsageReport`, `WorkspaceUsageRow` and `WebhookEventEnvelope` (the webhook body, with the optional `workspaceId`). `WebhookDelivery` gains the optional `workspaceId`.
- New values: `QuotaStatus.reason` `workspace_limit_reached` and the key `shared`; `CreditTransaction.source` `shared`.
- New error codes, delivered in `error.code`: `ERROR_WORKSPACE_NOT_FOUND`, `ERROR_WORKSPACE_KEY_NOT_ALLOWED`, `ERROR_WORKSPACE_HEADER_NOT_ALLOWED`, `ERROR_WORKSPACE_PLAN_REQUIRED`, `ERROR_WORKSPACE_PLAN_SHARED`, `ERROR_WORKSPACE_EXTERNAL_ID_TAKEN`, `ERROR_WORKSPACE_PENDING_DELETION`, `ERROR_WORKSPACE_LIMIT_REACHED`, `ERROR_WORKSPACE_SHARING_UNAVAILABLE` and `ERROR_ACCOUNT_DELETION_PENDING`.

### Changed (type annotations only)

- `WebhookDelivery.payload` is `models.WebhookEvent` (a `TypedDict`) instead of `Dict[str, Any]`. The value is the same; run mypy if you pass it where a `dict` is expected.

### Breaking

None at runtime.

## 0.6.0

Follows the public API contract 0.6.0 ([openapi.json](https://corvo.tech/openapi.json), 123 operations), including its "Unreleased" additions.

### Added

- 12 operations: `companies.create_batch`; `certificates.list_office` (and `iterate_office`), `upload_office`, `replace_office`, `remove_office`; `settings.get` and `update`; `mei_limit.get` and `set_manual_revenue`; `nfe_marketplaces.list`, `save` and `remove`.
- `companies.list/iterate(proxy_status=)`.
- New fields. NF-e: `indPres`, `intermediary`. Service: `foreignTrade`. Company: `certificateId`, `dpsSeries`, `openingDate`, `proxyStatus`, `proxyCheckedAt`, `proxyLastError`. Certificate: `purpose`. Invoice: `certificate`, `authorizedBy`, `warnings` (MEI limit). Saved customer: `id`, `foreign`. `InvoiceSummary`: `customerName`, `description`, `itemCount`, `scheduledFor`, `portalFlag`, `errorCode`, `errorMessage`. Integration operation detail: `remembersCustomer`. Service tax profile: `approximateTaxRates`, `pisCofinsCst`. Fiscal profile: `simplesApuracao` `ISS_MUNICIPAL`. DPS sequence: `series`.
- Customers are found by alphanumeric CNPJ or by `id` (customer abroad) in the same `tax_id` argument.

### Changed (type annotations only)

Run mypy after upgrading; the wire behaviour did not change for existing calls.

- `Certificate.companyId` and `SavedCustomer.taxId` are `Optional` (office certificate; customer abroad).
- `DpsSequenceSetParams.lastNumber` is optional (`series` can be sent alone).
- Responses have new required keys (for example `Company.certificateId`, `SavedCustomer.id`): test doubles typed with these models need them.
- `InvoiceCustomer.address` also accepts the looser `models.InvoiceCustomerAddress`; the `InvoiceCustomerAddress` exported by `corvo_nfse` is unchanged.

## 0.4.0

Follows the public API contract 0.4.0 ([openapi.json](https://corvo.tech/openapi.json), 111 operations).

### Changed

- `invoices.calculate` for products (`type` `nfe` or `nfce`) is typed as `ProductCalculation`; the NFS-e body keeps `InvoiceCalculation`.
- `409 EXTERNAL_ID_AMBIGUOUS` of `get_by_external_id`: `error.details` is the list of matches (`{id, type, status, createdAt}`). An object in `details` is no longer wrapped into a list.

### Added

- NF-e (model 55) and NFC-e (model 65) on the shared routes: `invoices.create`, `calculate`, `get`, `list(type=...)`, `events`, `cancel`, `pdf(layout=...)` take `type` `nfse` | `nfe` | `nfce` (`all` in the list). New request and response types: `NfeInvoiceParams`, `NfceInvoiceParams`, `NfseInvoiceParams`, `InvoiceIssueParams`, `ProductCalculateParams`, `Nfe`, `NfeAccepted`, `NfceOfflineAccepted`, `NfeItem` (ncm, cfop, csosn, pCredSN, discount, freight, insurance, other), `NfeRecipient`, `NfceRecipient`, `NfeAddress`, `NfePayment`, `NfcePayment`, `NfceCard`, `NfeTotals`, `NfeEvent`, `NfeTimelineEntry`, `InvoiceSummary`, `InvoiceDocument` (`Invoice` or `Nfe`) and the `NfeStatus` literal.
- 17 new operations: `invoices.validate`, `get_by_external_id`, `resubmit`, `discard`, `sync`, `correct` (correction letter, CC-e), `create_inutilization`, `list_inutilizations`, `number_gaps`; `companies.get_nfe_settings` and `update_nfe_settings`; `dps_sequence.check` and `confirm`; `integration_operations.list_pending`, `get`, `resolve` and `ignore`.
- New filters: `invoices.list/iterate(type=, origin=)`, `schedules.list/iterate/list_runs/iterate_runs(type=)`, `service_favorites.list(kind=)` (saved products), `webhooks.deliveries.list/iterate(invoice_id=, document_id=, event_type=, status=)`; `hours` accepts a fraction.
- `WEBHOOK_EVENTS` has the 42 events of the contract (`nfe.document.*`, `nfce.document.*`, `nfe.inutilization.*`, `nfce.inutilization.*`, `nfe.contingency.*`, `nfce.contingency.deadline_near`).
- `ImportEmitParams` is now the contract's `EmitImport`.

### Changed

- Type annotations only (the runtime is the same): `invoices.get`, `invoices.cancel` and `invoices.get_by_external_id` return `InvoiceDocument` (`Invoice` or `Nfe`), because an NF-e or NFC-e answers on the same route. With mypy, narrow with `"type" in data` (an NFS-e has no `type`). `invoices.cancel` also takes `{"justification": ...}` for an NF-e or NFC-e.
- `invoices.get` now percent-encodes the id in the path.
- `spec/openapi.json` and the generated models follow contract 0.4.0; `scripts/gen_models.py` writes the contract version in the header.

### Breaking

None.

## 0.3.0

Follows the public API contract 0.3.0 ([openapi.json](https://corvo.tech/openapi.json), 94 operations).

### Breaking

- Plan slugs changed: `developer`, `growth`, `scale` and `volume` are gone; the slugs are `free`, `solo`, `equipe`, `empresa`, `escala` (and `self-hosted`). `CreditPlan.slug` is an open string now.
- `invoices.create()` with `options.type` `SCHEDULE` (and the new `RECURRING`) returns the **schedule** (snake_case fields), not an invoice. Follow it with `schedules.list_runs()`.
- `credits.balance()`: `overageUnits` and `overageAmountCents` removed; `planRemaining` and `avulsoBalance` added, and `balance` includes the loose notes.
- `billing.plan()`: `usage.overage_units` and `usage.overage_amount_cents` removed; `usage.avulso_balance`, `subscription.stripe_portal_available`, `stripe_subscription` and `pix_subscription` added; the 404 of a workspace without a plan has `code == "NO_PLAN_ASSIGNED"`.
- The purchase preview is `credits.preview_purchase(units)` (`GET /credits/purchase/preview?units=N`); the old `POST` only answered `410`.
- Invoice and webhook types follow the contract: `documentsReadyAt`, `documentsStatus`, `emailStatus`, `stage`, `lastEmailStatus`, `lastEmailSentAt` (no `documentsReady`/`lastEmail`); 12 webhook event types, with `nfse.invoice.taker_rejected`.
- Webhooks created with a `corvo_test_` key only see test events and cannot manage live webhooks; destinations on private networks are refused (API behavior, no code change).
- Wire types are now the generated `corvo_nfse.types.models` (re-exported under the old names). `Invoice`, `Company`, `CreditPlan`, `Webhook*` and the billing sections may have more or different keys; check them against the contract.
- Binary downloads (`invoices.pdf()`, `xml()` and the new ones) now return the API error when the status is 4xx/5xx instead of a file holding the error body.

### Added

- Public plan prices without an API key: `plans.list(cycle=...)` (`GET /plans`) and `plans.get(slug, cycle=...)` (`GET /plans/{slug}`), typed as `PlanPrice` (replaces `PlanQuote`).
- 51 operations: `customers.*`, `cnpj.lookup`, `service_favorites.*`, `accountant_package.*`, `invoice_package.*`, `invoices.substitute/overview/review`, `schedules.*`, `imports.*` (multipart upload, template and errors CSV), `fiscal_profiles.*`, `service_tax_profiles.*`, `dps_sequence.*`, `integrations.*`, `integration_connections.*`, `integration_operations.*`, `credits.preview_purchase`, `fiscal_portal.status`.
- `invoices.list(customerTaxId=...)`, `invoices.send_email(email=...)`; `RECURRING` options and `customer.foreign`, `purchaseOrder`, `notes` in the request types.
- `CorvoApiError.rate_limit` (`X-RateLimit-*`), error `details` as an object or a list, `User-Agent: corvo-nfse-python/<version>`, path segments percent-encoded.
- `spec/openapi.json` (vendored contract), `scripts/gen_models.py` and `test/test_contract_coverage.py` (every `operationId` must have an SDK method).

### Changed

- Contract corrections: `invoice_package.summary()` returns `total` as a decimal string (`"1234.50"`); company, invoice, schedule and webhook fields the API may answer with `null` are `Optional` (`tradeName`, `address*`, `municipalReg`, `defaultServiceCode`, tax rates, `emailStatus`, `lastEmailStatus`, `cancellationReason`, `portalFlag`, and `classification`/`applicability`/`calculation` of `invoices.calculate`); `nfseNumber`, `dpsNumber` and `DpsSequence.lastNumber` are integers; batch error `details` is a list of issues or an object; `stripe_subscription` is a boolean and `pix_subscription` an object or `None`.
- `companies.update()` no longer accepts `taxId`: the CNPJ is immutable.
- `imports.emit()` sends no body when called without params; `invoices.send_email()` already sent none.
- The generator reads `{"enum": [null]}` and `null` enum members as `Optional`.
- CI: Python 3.10 to 3.13, `ruff` lint and format, generated models checked against the spec. The publish workflow also runs `ruff`.
