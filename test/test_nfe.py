"""Contract 0.4.0: NF-e (model 55) and NFC-e (model 65) on the shared routes, and the new routes."""

from __future__ import annotations

import json
from typing import Any, Dict

import httpx
import respx
from conftest import BASE_URL, collect, corvo

from corvo_nfse import Corvo

V1 = f"{BASE_URL}/v1"

NFE: Dict[str, Any] = {
    "type": "nfe",
    "companyId": "c_1",
    "externalId": "order-42",
    "recipient": {
        "taxId": "11222333000181",
        "name": "Cliente Ltda",
        "indIeDest": 9,
        "address": {
            "street": "Rua A",
            "number": "10",
            "district": "Centro",
            "zip": "01001000",
            "cityCode": "3550308",
            "city": "Sao Paulo",
            "state": "SP",
        },
    },
    "items": [
        {
            "code": "1",
            "description": "Camiseta",
            "ncm": "61091000",
            "cfop": "5102",
            "unit": "UN",
            "quantity": 2,
            "unitPrice": 50,
            "csosn": "101",
            "pCredSN": 1.5,
            "discount": 5,
            "freight": 3,
            "insurance": 1,
            "other": 1,
        }
    ],
    "payments": [{"tPag": "01", "amount": 100}],
}

NFCE: Dict[str, Any] = {
    "type": "nfce",
    "companyId": "c_1",
    "items": NFE["items"],
    "payments": [
        {
            "tPag": "03",
            "amount": 100,
            "card": {"tpIntegra": 1, "cnpj": "11222333000181", "tBand": "01", "cAut": "123"},
        }
    ],
    "indPres": 1,
}


def _body(route: respx.Route) -> Any:
    return json.loads(route.calls[0].request.content)


@respx.mock
async def test_issue_nfe_sends_the_type_and_the_idempotency_key(corvo: Corvo) -> None:
    route = respx.post(f"{V1}/invoices").mock(
        return_value=httpx.Response(
            202, json={"data": {"type": "nfe", "id": "n_1", "status": "queued"}}
        )
    )
    data, error = await corvo.invoices.create(NFE, idempotency_key="order-42")
    assert error is None and data is not None
    assert data["type"] == "nfe" and data["status"] == "queued"
    request = route.calls[0].request
    assert request.headers["Idempotency-Key"] == "order-42"
    sent = _body(route)
    assert sent["type"] == "nfe"
    assert sent["items"][0]["pCredSN"] == 1.5
    assert sent["recipient"]["indIeDest"] == 9


@respx.mock
async def test_issue_nfce_offline_answers_201_with_the_qr_code(corvo: Corvo) -> None:
    respx.post(f"{V1}/invoices").mock(
        return_value=httpx.Response(
            201,
            json={
                "data": {
                    "type": "nfce",
                    "id": "n_2",
                    "status": "contingency_pending",
                    "accessKey": "3" * 44,
                    "qrCode": "https://qr",
                    "xmlUrl": "/invoices/n_2/xml",
                    "pdfUrl": "/invoices/n_2/pdf",
                }
            },
        )
    )
    data, error = await corvo.invoices.create({**NFCE, "contingency": "offline"})
    assert error is None and data is not None
    assert data["status"] == "contingency_pending" and data["qrCode"] == "https://qr"


@respx.mock
async def test_issue_nfe_repeated_key_answers_replayed(corvo: Corvo) -> None:
    respx.post(f"{V1}/invoices").mock(
        return_value=httpx.Response(
            200, json={"data": {"type": "nfe", "id": "n_1", "status": "queued", "replayed": True}}
        )
    )
    data, error = await corvo.invoices.create(NFE, idempotency_key="k")
    assert error is None and data is not None and data["replayed"] is True


@respx.mock
async def test_calculate_nfe_and_nfce(corvo: Corvo) -> None:
    route = respx.post(f"{V1}/invoices/calculate").mock(
        return_value=httpx.Response(200, json={"data": {"status": "ready", "warnings": []}})
    )
    data, error = await corvo.invoices.calculate({"type": "nfce", "companyId": "c_1", "items": []})
    assert error is None and data is not None
    assert _body(route)["type"] == "nfce"


@respx.mock
async def test_calculate_products_returns_the_product_calculation(corvo: Corvo) -> None:
    calc = {
        "items": [
            {
                "nItem": 1,
                "vProd": "10.00",
                "vTotTrib": None,
                "icmsSn": {"csosn": "101", "pCredSN": "1.25", "vCredICMSSN": "0.13"},
                "approximateTaxes": None,
                "ibsCbs": None,
                "warnings": [],
            }
        ],
        "totals": {
            "vProd": "10.00",
            "vTotTrib": None,
            "vTotTribPercent": None,
            "vCredICMSSN": "0.13",
            "ibsCbs": None,
        },
        "warnings": [{"code": "X", "message": "y"}],
    }
    respx.post(f"{V1}/invoices/calculate").mock(
        return_value=httpx.Response(200, json={"data": calc})
    )
    data, error = await corvo.invoices.calculate({"type": "nfe", "companyId": "c_1", "items": []})
    assert error is None and data is not None
    assert data["items"][0]["icmsSn"]["csosn"] == "101"
    assert data["totals"]["vCredICMSSN"] == "0.13"


@respx.mock
async def test_validate_sends_include_xml_and_reports_all_problems(corvo: Corvo) -> None:
    route = respx.post(f"{V1}/invoices/validate").mock(
        return_value=httpx.Response(
            200, json={"data": {"valid": True, "accessKeyPreview": "3" * 44, "xml": "<NFe/>"}}
        )
    )
    data, error = await corvo.invoices.validate(NFE, include_xml=True)
    assert error is None and data is not None and data["xml"] == "<NFe/>"
    assert route.calls[0].request.url.params["includeXml"] == "true"

    respx.post(f"{V1}/invoices/validate").mock(
        return_value=httpx.Response(
            422,
            json={
                "statusCode": 422,
                "code": "NFE_VALIDATION_FAILED",
                "message": "invalid",
                "details": [{"field": "items[0].ncm", "code": "NCM_INVALID", "message": "bad"}],
            },
        )
    )
    data, error = await corvo.invoices.validate(NFE)
    assert data is None and error is not None
    assert error.code == "NFE_VALIDATION_FAILED" and error.status == 422


@respx.mock
async def test_get_returns_the_nfe_with_its_type_and_events(corvo: Corvo) -> None:
    respx.get(f"{V1}/invoices/n_1").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": {
                    "type": "nfe",
                    "id": "n_1",
                    "status": "authorized",
                    "fiscalEvents": [{"id": "e_1", "type": "cce", "sequence": 1}],
                }
            },
        )
    )
    data, error = await corvo.invoices.get("n_1")
    assert error is None and data is not None
    assert data["type"] == "nfe" and data["fiscalEvents"][0]["sequence"] == 1


@respx.mock
async def test_get_by_external_id_found_missing_and_ambiguous(corvo: Corvo) -> None:
    route = respx.get(f"{V1}/invoices/external/order%2042").mock(
        return_value=httpx.Response(200, json={"data": {"type": "nfce", "id": "n_3"}})
    )
    data, error = await corvo.invoices.get_by_external_id("order 42")
    assert error is None and data is not None and data["type"] == "nfce"
    assert route.call_count == 1

    respx.get(f"{V1}/invoices/external/none").mock(
        return_value=httpx.Response(
            404, json={"statusCode": 404, "code": "ERROR_NOT_FOUND", "message": "none"}
        )
    )
    data, error = await corvo.invoices.get_by_external_id("none")
    assert data is None and error is not None and error.status == 404

    respx.get(f"{V1}/invoices/external/dup").mock(
        return_value=httpx.Response(
            409,
            json={
                "statusCode": 409,
                "code": "EXTERNAL_ID_AMBIGUOUS",
                "message": "many",
                "details": [
                    {
                        "id": "a",
                        "type": "nfe",
                        "status": "authorized",
                        "createdAt": "2026-11-01T10:00:00Z",
                    },
                    {
                        "id": "b",
                        "type": "nfse",
                        "status": "issued",
                        "createdAt": "2026-11-02T10:00:00Z",
                    },
                ],
            },
        )
    )
    data, error = await corvo.invoices.get_by_external_id("dup")
    assert data is None and error is not None
    assert error.code == "EXTERNAL_ID_AMBIGUOUS" and [d["id"] for d in error.details] == ["a", "b"]
    assert error.details[0]["status"] == "authorized"


@respx.mock
async def test_list_filters_by_type_origin_and_external_id(corvo: Corvo) -> None:
    route = respx.get(f"{V1}/invoices").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [{"type": "nfe", "id": "n_1"}],
                "pagination": {"limit": 50, "hasMore": False, "nextCursor": None},
            },
        )
    )
    page, error = await corvo.invoices.list(type="all", origin="api", externalId="order-42")
    assert error is None and page is not None and page["data"][0]["type"] == "nfe"
    params = route.calls[0].request.url.params
    assert params["type"] == "all" and params["origin"] == "api"
    assert params["externalId"] == "order-42"

    items = await collect(corvo.invoices.iterate(type="nfce"))
    assert len(items) == 1
    assert route.calls[1].request.url.params["type"] == "nfce"


@respx.mock
async def test_events_of_an_nfe_are_a_timeline_without_pagination(corvo: Corvo) -> None:
    respx.get(f"{V1}/invoices/n_1/events").mock(
        return_value=httpx.Response(
            200, json={"data": [{"kind": "status", "status": "authorized", "at": "2026-11-28"}]}
        )
    )
    page, error = await corvo.invoices.events("n_1")
    assert error is None and page is not None
    assert page["data"][0]["kind"] == "status" and page["pagination"] is None


@respx.mock
async def test_cancel_nfe_sends_the_justification(corvo: Corvo) -> None:
    route = respx.post(f"{V1}/invoices/n_1/cancel").mock(
        return_value=httpx.Response(202, json={"data": {"type": "nfe", "status": "cancelling"}})
    )
    data, error = await corvo.invoices.cancel(
        "n_1", {"justification": "Pedido cancelado pelo cliente"}
    )
    assert error is None and data is not None and data["status"] == "cancelling"
    assert _body(route) == {"justification": "Pedido cancelado pelo cliente"}


@respx.mock
async def test_correction_letter_and_nfce_has_none(corvo: Corvo) -> None:
    route = respx.post(f"{V1}/invoices/n_1/corrections").mock(
        return_value=httpx.Response(
            202, json={"data": {"id": "e_1", "status": "pending", "sequence": 1}}
        )
    )
    data, error = await corvo.invoices.correct(
        "n_1", {"correction": "Corrigir o endereço de entrega"}
    )
    assert error is None and data is not None and data["sequence"] == 1
    assert _body(route) == {"correction": "Corrigir o endereço de entrega"}

    respx.post(f"{V1}/invoices/n_2/corrections").mock(
        return_value=httpx.Response(
            422,
            json={"statusCode": 422, "code": "INVOICE_OPERATION_NOT_SUPPORTED", "message": "no"},
        )
    )
    data, error = await corvo.invoices.correct("n_2", {"correction": "x" * 20})
    assert data is None and error is not None and error.code == "INVOICE_OPERATION_NOT_SUPPORTED"


@respx.mock
async def test_resubmit_discard_and_sync(corvo: Corvo) -> None:
    put = respx.put(f"{V1}/invoices/n_1").mock(
        return_value=httpx.Response(
            202, json={"data": {"type": "nfe", "id": "n_1", "status": "queued"}}
        )
    )
    data, error = await corvo.invoices.resubmit("n_1", NFE)
    assert error is None and data is not None and data["status"] == "queued"
    assert _body(put)["type"] == "nfe"

    respx.post(f"{V1}/invoices/n_1/discard").mock(
        return_value=httpx.Response(200, json={"data": {"type": "nfe", "status": "discarded"}})
    )
    data, error = await corvo.invoices.discard("n_1")
    assert error is None and data is not None and data["status"] == "discarded"

    respx.post(f"{V1}/invoices/n_1/sync").mock(
        return_value=httpx.Response(200, json={"data": {"type": "nfe", "status": "authorized"}})
    )
    data, error = await corvo.invoices.sync("n_1")
    assert error is None and data is not None and data["status"] == "authorized"


@respx.mock
async def test_inutilization_gaps_and_listing(corvo: Corvo) -> None:
    post = respx.post(f"{V1}/invoices/inutilizations").mock(
        return_value=httpx.Response(202, json={"data": {"id": "u_1", "status": "pending"}})
    )
    body = {
        "type": "nfce",
        "companyId": "c_1",
        "series": 1,
        "start": 10,
        "end": 12,
        "justification": "Numeração pulada por falha",
    }
    data, error = await corvo.invoices.create_inutilization(body, idempotency_key="u-1")
    assert error is None and data is not None and data["status"] == "pending"
    assert post.calls[0].request.headers["Idempotency-Key"] == "u-1"
    assert _body(post)["type"] == "nfce"

    gaps = respx.get(f"{V1}/invoices/number-gaps").mock(
        return_value=httpx.Response(
            200, json={"data": [{"companyId": "c_1", "series": 1, "start": 10, "end": 12}]}
        )
    )
    data, error = await corvo.invoices.number_gaps("nfe", companyId="c_1")
    assert error is None and data is not None and data[0]["end"] == 12
    assert gaps.calls[0].request.url.params["type"] == "nfe"

    listing = respx.get(f"{V1}/invoices/inutilizations").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [{"id": "u_1", "status": "homologada"}],
                "pagination": {"limit": 50, "hasMore": False, "nextCursor": None},
            },
        )
    )
    page, error = await corvo.invoices.list_inutilizations("nfe", status="homologada")
    assert error is None and page is not None and page["data"][0]["status"] == "homologada"
    assert listing.calls[0].request.url.params["status"] == "homologada"


@respx.mock
async def test_pdf_layout_for_the_nfce(corvo: Corvo) -> None:
    route = respx.get(f"{V1}/invoices/n_2/pdf").mock(
        return_value=httpx.Response(
            200, content=b"%PDF", headers={"Content-Type": "application/pdf"}
        )
    )
    file, error = await corvo.invoices.pdf("n_2", layout="a4")
    assert error is None and file is not None and file.content == b"%PDF"
    assert route.calls[0].request.url.params["layout"] == "a4"


@respx.mock
async def test_nfe_settings_get_and_update(corvo: Corvo) -> None:
    get = respx.get(f"{V1}/companies/c_1/nfe-settings").mock(
        return_value=httpx.Response(
            200, json={"data": {"companyId": "c_1", "defaultCsosn": "102", "missing": []}}
        )
    )
    data, error = await corvo.companies.get_nfe_settings("c_1", check="sefaz")
    assert error is None and data is not None and data["defaultCsosn"] == "102"
    assert get.calls[0].request.url.params["check"] == "sefaz"

    put = respx.put(f"{V1}/companies/c_1/nfe-settings").mock(
        return_value=httpx.Response(200, json={"data": {"companyId": "c_1", "defaultCsosn": "101"}})
    )
    data, error = await corvo.companies.update_nfe_settings(
        "c_1", {"defaultCsosn": "101", "pCredSN": 1.5, "nfceDefaultSeries": 2}
    )
    assert error is None and data is not None and data["defaultCsosn"] == "101"
    assert _body(put) == {"defaultCsosn": "101", "pCredSN": 1.5, "nfceDefaultSeries": 2}


@respx.mock
async def test_product_favorites_use_the_kind_filter(corvo: Corvo) -> None:
    get = respx.get(f"{V1}/companies/c_1/service-favorites").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "f_1", "kind": "product"}]})
    )
    data, error = await corvo.service_favorites.list("c_1", kind="product")
    assert error is None and data is not None and data[0]["kind"] == "product"
    assert get.calls[0].request.url.params["kind"] == "product"

    post = respx.post(f"{V1}/companies/c_1/service-favorites").mock(
        return_value=httpx.Response(200, json={"data": {"id": "f_1", "kind": "product"}})
    )
    await corvo.service_favorites.create(
        "c_1", {"kind": "product", "description": "Camiseta", "ncm": "61091000", "unitPrice": 50}
    )
    assert _body(post)["kind"] == "product"


@respx.mock
async def test_schedules_filter_by_type(corvo: Corvo) -> None:
    route = respx.get(f"{V1}/schedules").mock(
        return_value=httpx.Response(
            200,
            json={"data": [], "pagination": {"limit": 50, "hasMore": False, "nextCursor": None}},
        )
    )
    page, error = await corvo.schedules.list(type="nfe")
    assert error is None and page is not None
    assert route.calls[0].request.url.params["type"] == "nfe"


@respx.mock
async def test_dps_sequence_check_and_confirm(corvo: Corvo) -> None:
    respx.post(f"{V1}/companies/c_1/dps-sequence/check").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": {
                    "series": "00001",
                    "nextNumber": 5,
                    "usedNumbers": [5, 6],
                    "suggestedNext": 7,
                    "moreMayBeUsed": False,
                    "checkedAt": None,
                }
            },
        )
    )
    data, error = await corvo.dps_sequence.check("c_1")
    assert error is None and data is not None and data["suggestedNext"] == 7

    confirm = respx.post(f"{V1}/companies/c_1/dps-sequence/confirm").mock(
        return_value=httpx.Response(200, json={"data": {"lastNumber": 6}})
    )
    data, error = await corvo.dps_sequence.confirm("c_1", {"lastNumber": 6})
    assert error is None and data is not None
    assert _body(confirm) == {"lastNumber": 6}


@respx.mock
async def test_integration_operations_waiting_for_you(corvo: Corvo) -> None:
    pending = respx.get(f"{V1}/integrations/operations").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "o_1"}]})
    )
    data, error = await corvo.integration_operations.list_pending(environment="test", limit=10)
    assert error is None and data is not None and data[0]["id"] == "o_1"
    assert pending.calls[0].request.url.params["environment"] == "test"

    respx.get(f"{V1}/integrations/operations/o_1").mock(
        return_value=httpx.Response(200, json={"data": {"id": "o_1"}})
    )
    data, error = await corvo.integration_operations.get("o_1")
    assert error is None and data is not None

    resolve = respx.post(f"{V1}/integrations/operations/o_1/resolve").mock(
        return_value=httpx.Response(200, json={"data": {"id": "o_1", "invoiceId": "i_1"}})
    )
    await corvo.integration_operations.resolve("o_1", {"sendEmail": True})
    assert _body(resolve) == {"sendEmail": True}

    ignore = respx.post(f"{V1}/integrations/operations/o_1/ignore").mock(
        return_value=httpx.Response(200, json={"data": {"id": "o_1"}})
    )
    await corvo.integration_operations.ignore("o_1", {"reason": "venda de teste"})
    assert _body(ignore) == {"reason": "venda de teste"}


@respx.mock
async def test_webhook_deliveries_filters(corvo: Corvo) -> None:
    route = respx.get(f"{V1}/webhooks/deliveries").mock(
        return_value=httpx.Response(
            200,
            json={"data": [], "pagination": {"limit": 50, "hasMore": False, "nextCursor": None}},
        )
    )
    await corvo.webhooks.deliveries.list(
        document_id="d_1", event_type="nfe.document.authorized", status="failed", hours=0.5
    )
    params = route.calls[0].request.url.params
    assert params["document_id"] == "d_1"
    assert params["event_type"] == "nfe.document.authorized"
    assert params["status"] == "failed" and params["hours"] == "0.5"
