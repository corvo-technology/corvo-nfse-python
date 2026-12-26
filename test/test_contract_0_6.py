"""Contract 0.5.0 and 0.6.0: office mode, MEI limit and NF-e marketplaces.

For each new method: HTTP method, path, query, body, the parsed answer and the API error.
All data is fictitious.
"""

from __future__ import annotations

import json
from typing import Any, Awaitable, Callable, Dict, Optional, Tuple

import httpx
import pytest
import respx
from conftest import API_KEY, BASE_URL, collect, corvo

from corvo_nfse import Corvo, CorvoApiError

V1 = f"{BASE_URL}/v1"

Call = Callable[[Corvo], Awaitable[Any]]

LIMIT = {"applicable": True, "year": 2026, "status": "near"}
MARKETPLACE = {"id": "m_1", "companyId": "c_1", "name": "Loja", "cnpj": "11222333000181"}
SAVE = {"name": "Loja", "cnpj": "11222333000181", "storeId": "minha-loja"}
SETTINGS = {"proxyMode": True, "defaultDpsSeries": None, "effectiveDefaultDpsSeries": "2"}

# name -> (call, method, path, query, JSON body, status, answer "data")
CASES: Dict[str, Tuple[Call, str, str, Dict[str, str], Optional[Any], int, Any]] = {
    "create_batch": (
        lambda c: c.companies.create_batch(
            [{"cnpj": "11222333000181", "regime": "MEI"}], certificate_id="cert_1"
        ),
        "POST",
        "/companies/batch",
        {},
        {"items": [{"cnpj": "11222333000181", "regime": "MEI"}], "certificateId": "cert_1"},
        200,
        {"created": 1, "exists": 0, "errors": 0, "results": []},
    ),
    "create_batch_without_certificate": (
        lambda c: c.companies.create_batch([{"cnpj": "11222333000181"}]),
        "POST",
        "/companies/batch",
        {},
        {"items": [{"cnpj": "11222333000181"}]},
        200,
        {"created": 0, "exists": 1, "errors": 0, "results": []},
    ),
    "list_office": (
        lambda c: c.certificates.list_office(limit=2, cursor="x"),
        "GET",
        "/certificates",
        {"limit": "2", "cursor": "x"},
        None,
        200,
        [{"id": "cert_1", "purpose": "proxy"}],
    ),
    "remove_office": (
        lambda c: c.certificates.remove_office("cert/1"),
        "DELETE",
        "/certificates/cert%2F1",
        {},
        None,
        204,
        None,
    ),
    "settings_get": (lambda c: c.settings.get(), "GET", "/settings", {}, None, 200, SETTINGS),
    "settings_update": (
        lambda c: c.settings.update({"proxyMode": True, "defaultDpsSeries": None}),
        "PATCH",
        "/settings",
        {},
        {"proxyMode": True, "defaultDpsSeries": None},
        200,
        SETTINGS,
    ),
    "mei_limit_get": (
        lambda c: c.mei_limit.get("c_1", year=2026),
        "GET",
        "/companies/c_1/mei-limit",
        {"year": "2026"},
        None,
        200,
        LIMIT,
    ),
    "mei_limit_get_current_year": (
        lambda c: c.mei_limit.get("c_1"),
        "GET",
        "/companies/c_1/mei-limit",
        {},
        None,
        200,
        LIMIT,
    ),
    "mei_limit_set_manual_revenue": (
        lambda c: c.mei_limit.set_manual_revenue("c_1", {"year": 2026, "amount": 0}),
        "PUT",
        "/companies/c_1/mei-limit/manual-revenue",
        {},
        {"year": 2026, "amount": 0},
        200,
        LIMIT,
    ),
    "marketplaces_list": (
        lambda c: c.nfe_marketplaces.list("c_1"),
        "GET",
        "/companies/c_1/nfe-marketplaces",
        {},
        None,
        200,
        [MARKETPLACE],
    ),
    "marketplaces_save": (
        lambda c: c.nfe_marketplaces.save(
            "c_1", {"name": "Loja", "cnpj": "11222333000181", "storeId": "minha-loja"}
        ),
        "POST",
        "/companies/c_1/nfe-marketplaces",
        {},
        SAVE,
        201,
        MARKETPLACE,
    ),
    "marketplaces_remove": (
        lambda c: c.nfe_marketplaces.remove("c_1", "m_1"),
        "DELETE",
        "/companies/c_1/nfe-marketplaces/m_1",
        {},
        None,
        200,
        {"deleted": True},
    ),
}

# Multipart calls: name -> (call, path, status)
UPLOADS: Dict[str, Tuple[Call, str, int]] = {
    "upload_office": (
        lambda c: c.certificates.upload_office(b"p12-bytes", "secret-pw", "office.pfx"),
        "/certificates",
        201,
    ),
    "replace_office": (
        lambda c: c.certificates.replace_office("cert_1", b"p12-bytes", "secret-pw", "office.pfx"),
        "/certificates/cert_1/replace",
        200,
    ),
}


def _error(status: int, code: str) -> httpx.Response:
    return httpx.Response(
        status, json={"statusCode": status, "code": code, "message": "no", "requestId": "r1"}
    )


@pytest.mark.parametrize("name", CASES)
@respx.mock
async def test_request_and_response(corvo: Corvo, name: str) -> None:
    call, method, path, query, body, status, answer = CASES[name]
    payload: Dict[str, Any] = {"data": answer}
    if name == "list_office":
        payload["pagination"] = {"limit": 2, "hasMore": False, "nextCursor": None}
    response = httpx.Response(status) if status == 204 else httpx.Response(status, json=payload)
    route = respx.route().mock(return_value=response)

    data, error = await call(corvo)

    assert error is None
    request = route.calls[0].request
    assert request.method == method
    assert request.url.raw_path.decode().split("?")[0] == "/v1" + path
    assert dict(request.url.params) == query
    assert request.headers["x-api-key"] == API_KEY
    assert (json.loads(request.content) if request.content else None) == body
    assert data == (payload if name == "list_office" else answer)


@pytest.mark.parametrize("name", CASES)
@respx.mock
async def test_api_error_is_a_value(corvo: Corvo, name: str) -> None:
    respx.route().mock(return_value=_error(409, "ERROR_SOMETHING_NEW"))

    data, error = await CASES[name][0](corvo)

    assert data is None and error is not None
    assert (error.status, error.code, error.request_id) == (409, "ERROR_SOMETHING_NEW", "r1")


@pytest.mark.parametrize("name", UPLOADS)
@respx.mock
async def test_office_certificate_upload_is_multipart(corvo: Corvo, name: str) -> None:
    call, path, status = UPLOADS[name]
    route = respx.post(f"{V1}{path}").mock(
        return_value=httpx.Response(status, json={"data": {"id": "cert_2", "holderChanged": True}})
    )

    data, error = await call(corvo)

    assert error is None and data["id"] == "cert_2"
    request = route.calls[0].request
    assert request.headers["content-type"].startswith("multipart/form-data")
    assert b'name="file"; filename="office.pfx"' in request.content
    assert b'name="password"\r\n\r\nsecret-pw' in request.content
    assert b"p12-bytes" in request.content


@pytest.mark.parametrize("name", UPLOADS)
@respx.mock
async def test_office_certificate_upload_error(corvo: Corvo, name: str) -> None:
    respx.route().mock(return_value=_error(422, "ERROR_CERTIFICATE_EXPIRED"))

    data, error = await UPLOADS[name][0](corvo)

    assert data is None and error is not None
    assert error.code == "ERROR_CERTIFICATE_EXPIRED"


@respx.mock
async def test_iterate_office_walks_pages_and_raises(corvo: Corvo) -> None:
    def page(ids: str, cursor: Optional[str]) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": [{"id": ids}],
                "pagination": {"limit": 1, "hasMore": cursor is not None, "nextCursor": cursor},
            },
        )

    route = respx.get(f"{V1}/certificates").mock(side_effect=[page("a", "n"), page("b", None)])
    assert [i["id"] for i in await collect(corvo.certificates.iterate_office(limit=1))] == [
        "a",
        "b",
    ]
    assert route.calls[1].request.url.params["cursor"] == "n"

    respx.get(f"{V1}/certificates").mock(return_value=_error(403, "ERROR_PERMISSION_DENIED"))
    with pytest.raises(CorvoApiError) as raised:
        await collect(corvo.certificates.iterate_office())
    assert raised.value.code == "ERROR_PERMISSION_DENIED"


@respx.mock
async def test_companies_proxy_status_filter(corvo: Corvo) -> None:
    route = respx.get(f"{V1}/companies").mock(
        return_value=httpx.Response(200, json={"data": [], "pagination": {"hasMore": False}})
    )
    await corvo.companies.list(proxy_status="problem")
    await collect(corvo.companies.iterate(proxy_status="problem"))
    await corvo.companies.list()

    assert [dict(c.request.url.params) for c in route.calls] == [
        {"proxyStatus": "problem"},
        {"proxyStatus": "problem"},
        {},
    ]


@respx.mock
async def test_unknown_enum_values_pass_through(corvo: Corvo) -> None:
    respx.get(f"{V1}/companies/c_1").mock(
        return_value=httpx.Response(200, json={"data": {"proxyStatus": "revoked_by_grantor"}})
    )
    route = respx.get(f"{V1}/companies").mock(
        return_value=httpx.Response(200, json={"data": [], "pagination": None})
    )

    company, error = await corvo.companies.get("c_1")
    await corvo.companies.list(proxy_status="revoked_by_grantor")

    assert error is None and company is not None
    assert str(company["proxyStatus"]) == "revoked_by_grantor"
    assert route.calls[0].request.url.params["proxyStatus"] == "revoked_by_grantor"


@respx.mock
async def test_nfe_marketplace_sale_and_customer_abroad(corvo: Corvo) -> None:
    create = respx.post(f"{V1}/invoices").mock(
        return_value=httpx.Response(202, json={"data": {"type": "nfe", "id": "i_1"}})
    )
    customer = respx.get(f"{V1}/customers/00000000-0000-4000-8000-000000000001").mock(
        return_value=httpx.Response(
            200, json={"data": {"taxId": None, "foreign": {"country": "US"}}}
        )
    )
    intermediary = {"cnpj": "11222333000181", "id": "minha-loja"}

    await corvo.invoices.create(
        {
            "type": "nfe",
            "companyId": "c_1",
            "recipient": {"taxId": "12ABC34501DE35", "name": "Cliente", "indIeDest": 9},
            "items": [],
            "payments": [],
            "indPres": 2,
            "intermediary": {"cnpj": "11222333000181", "id": "minha-loja"},
        },
        idempotency_key="order-1",
    )
    saved, error = await corvo.customers.get("00000000-0000-4000-8000-000000000001")

    body = json.loads(create.calls[0].request.content)
    assert body["indPres"] == 2 and body["intermediary"] == intermediary
    assert customer.called and error is None and saved is not None
    assert saved["taxId"] is None and saved["foreign"] is not None


@respx.mock
async def test_dps_sequence_set_series_only(corvo: Corvo) -> None:
    route = respx.put(f"{V1}/companies/c_1/dps-sequence").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )
    await corvo.dps_sequence.set("c_1", {"series": "2"})
    assert json.loads(route.calls[0].request.content) == {"series": "2"}
