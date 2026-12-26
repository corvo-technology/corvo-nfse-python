"""Contract 0.7.0: the ``workspaces`` resource and the ``Corvo-Workspace`` header."""

from __future__ import annotations

import asyncio
import json
from typing import Any, Dict, List

import httpx
import pytest
import respx
from conftest import API_KEY, BASE_URL, collect

from corvo_nfse import Corvo, CorvoApiError

V1 = f"{BASE_URL}/v1"
HEADER = "Corvo-Workspace"
WS_A = "11111111-1111-4111-8111-111111111111"
WS_B = "22222222-2222-4222-8222-222222222222"

WORKSPACE: Dict[str, Any] = {
    "id": WS_A,
    "name": "Cliente Exemplo",
    "externalId": "cliente-1",
    "monthlyLimit": 100,
    "used": 0,
    "remaining": 100,
    "createdAt": "2026-12-25T12:00:00.000Z",
}


def client(workspace_id: str | None = None) -> Corvo:
    return Corvo(api_key=API_KEY, base_url=BASE_URL, workspace_id=workspace_id)


def body(request: httpx.Request) -> Any:
    return json.loads(request.content)


def page(items: List[Any], cursor: str | None = None) -> httpx.Response:
    pagination = {"limit": 1, "hasMore": cursor is not None, "nextCursor": cursor}
    return httpx.Response(200, json={"data": items, "pagination": pagination})


@respx.mock
@pytest.mark.parametrize("status", [201, 200])
async def test_create_sends_body_and_idempotency_key(status: int) -> None:
    route = respx.post(f"{V1}/workspaces").mock(
        return_value=httpx.Response(status, json={"data": WORKSPACE})
    )
    params: Any = {"name": "Cliente Exemplo", "externalId": "cliente-1", "monthlyLimit": 100}
    data, error = await client(WS_B).workspaces.create(params, idempotency_key="cliente-1")
    assert error is None
    assert data == WORKSPACE
    request = route.calls.last.request
    assert body(request) == params
    assert request.headers["Idempotency-Key"] == "cliente-1"
    assert HEADER not in request.headers


@respx.mock
async def test_create_without_idempotency_key() -> None:
    route = respx.post(f"{V1}/workspaces").mock(
        return_value=httpx.Response(201, json={"data": WORKSPACE})
    )
    await client().workspaces.create({"name": "Cliente Exemplo"})
    assert body(route.calls.last.request) == {"name": "Cliente Exemplo"}
    assert "Idempotency-Key" not in route.calls.last.request.headers


@respx.mock
async def test_list_get_and_usage() -> None:
    listed = respx.get(f"{V1}/workspaces").mock(return_value=page([WORKSPACE]))
    got = respx.get(f"{V1}/workspaces/{WS_A}").mock(
        return_value=httpx.Response(200, json={"data": WORKSPACE})
    )
    usage = respx.get(f"{V1}/workspaces/usage").mock(
        return_value=httpx.Response(200, json={"data": {"used": 3, "workspaces": []}})
    )
    corvo = client(WS_B)

    data, error = await corvo.workspaces.list(external_id="cliente-1", limit=1, cursor="c0")
    assert error is None and data is not None and data["data"] == [WORKSPACE]
    assert dict(listed.calls.last.request.url.params) == {
        "externalId": "cliente-1",
        "limit": "1",
        "cursor": "c0",
    }
    assert (await corvo.workspaces.get(WS_A))[0] == WORKSPACE
    report, _ = await corvo.workspaces.usage()
    assert report is not None and report["used"] == 3
    for route in (listed, got, usage):
        assert HEADER not in route.calls.last.request.headers


@respx.mock
async def test_iterate_follows_the_cursor_without_the_header() -> None:
    route = respx.get(f"{V1}/workspaces").mock(
        side_effect=[page([WORKSPACE], "c1"), page([{**WORKSPACE, "id": WS_B}])]
    )
    items = await collect(client(WS_B).workspaces.iterate(external_id="cliente-1"))
    assert [w["id"] for w in items] == [WS_A, WS_B]
    assert route.calls[1].request.url.params["cursor"] == "c1"
    assert route.calls[1].request.url.params["externalId"] == "cliente-1"
    assert all(HEADER not in call.request.headers for call in route.calls)


@respx.mock
@pytest.mark.parametrize(
    "params, wire",
    [
        ({"name": "Outro nome"}, b'{"name":"Outro nome"}'),  # absent: limit unchanged
        ({"monthlyLimit": None}, b'{"monthlyLimit":null}'),  # null: limit removed
        ({"monthlyLimit": 50}, b'{"monthlyLimit":50}'),
    ],
)
async def test_update_tells_absent_from_null(params: Any, wire: bytes) -> None:
    route = respx.patch(f"{V1}/workspaces/{WS_A}").mock(
        return_value=httpx.Response(200, json={"data": WORKSPACE})
    )
    _, error = await client(WS_B).workspaces.update(WS_A, params)
    assert error is None
    request = route.calls.last.request
    assert request.content.replace(b": ", b":") == wire
    assert HEADER not in request.headers


@respx.mock
async def test_header_from_client_override_and_absent() -> None:
    route = respx.get(f"{V1}/invoices/inv_1").mock(
        return_value=httpx.Response(200, json={"data": None})
    )
    await client(WS_A).invoices.get("inv_1")
    await client(WS_A).invoices.get("inv_1", workspace_id=WS_B)
    await client().invoices.get("inv_1", workspace_id=WS_B)
    await client().invoices.get("inv_1")
    sent = [call.request.headers.get(HEADER) for call in route.calls]
    assert sent == [WS_A, WS_B, WS_B, None]


@respx.mock
async def test_routes_outside_the_contract_header_never_get_it() -> None:
    route = respx.route().mock(return_value=httpx.Response(200, json={"data": None}))
    corvo = client(WS_A)
    await corvo.health.live()
    await corvo.health.ready()
    await corvo.plans.list()
    await corvo.plans.get("solo")
    await corvo.plans.quote(10)
    assert all(HEADER not in call.request.headers for call in route.calls)


@respx.mock
async def test_with_workspace_shares_the_pool_and_leaves_the_parent_alone() -> None:
    route = respx.get(f"{V1}/credits").mock(return_value=httpx.Response(200, json={"data": None}))
    parent = client()
    bound = parent.with_workspace(WS_A)
    other = bound.with_workspace(WS_B)
    assert bound._transport.client is parent._transport.client
    assert bound.base_url == parent.base_url

    for corvo in (bound, other, parent):
        await corvo.credits.balance()
    assert [call.request.headers.get(HEADER) for call in route.calls] == [WS_A, WS_B, None]
    assert {call.request.headers["X-API-Key"] for call in route.calls} == {API_KEY}

    async with bound:
        pass
    assert not parent._transport.client.is_closed
    await parent.aclose()
    assert parent._transport.client.is_closed


@pytest.mark.parametrize("empty", ["", "  "])
async def test_empty_workspace_id_is_refused(empty: str) -> None:
    with pytest.raises(ValueError):
        client(empty)
    with pytest.raises(ValueError):
        client().with_workspace(empty)
    with pytest.raises(ValueError):
        await client(WS_A).credits.balance(workspace_id=empty)


@respx.mock
async def test_pagination_keeps_the_workspace_on_every_page() -> None:
    route = respx.get(f"{V1}/invoices").mock(
        side_effect=[page([{"id": "1"}], "c1"), page([{"id": "2"}])] * 2
    )
    await collect(client(WS_A).invoices.iterate())
    await collect(client(WS_A).invoices.iterate(workspace_id=WS_B))
    assert [call.request.headers[HEADER] for call in route.calls] == [WS_A, WS_A, WS_B, WS_B]


@respx.mock
async def test_retry_after_a_rate_limit_keeps_the_workspace() -> None:
    # The SDK does not retry by itself: the caller repeats the call on the same client.
    route = respx.post(f"{V1}/invoices").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "0"}, json={"code": "ERROR_RATE_LIMIT"}),
            httpx.Response(202, json={"data": {"id": "inv_1"}}),
        ]
    )
    corvo = client().with_workspace(WS_A)
    params: Any = {"companyId": "c_1", "amount": 100}
    _, error = await corvo.invoices.create(params, idempotency_key="pedido-1")
    assert error is not None and error.status == 429
    _, error = await corvo.invoices.create(params, idempotency_key="pedido-1")
    assert error is None
    assert [call.request.headers[HEADER] for call in route.calls] == [WS_A, WS_A]


@respx.mock
async def test_downloads_and_uploads_carry_the_workspace() -> None:
    route = respx.route().mock(return_value=httpx.Response(200, content=b"%PDF"))
    await client(WS_A).invoices.pdf("inv_1")
    await client().imports.download_template(workspace_id=WS_B)
    await client(WS_A).imports.start(b"a;b", workspace_id=WS_B)
    assert [call.request.headers[HEADER] for call in route.calls] == [WS_A, WS_B, WS_B]


async def test_concurrent_calls_do_not_mix_workspaces() -> None:
    seen: List[tuple[str, str | None]] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(0)  # let the other calls interleave
        seen.append((request.url.params["externalId"], request.headers.get(HEADER)))
        cursor = None if "cursor" in request.url.params else "c1"
        return page([{}], cursor)

    async with Corvo(
        api_key=API_KEY, http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler))
    ) as corvo:
        calls: List[Any] = []
        for i in range(20):
            workspace = f"ws-{i}"
            calls.append(
                collect(corvo.invoices.iterate(externalId=workspace, workspace_id=workspace))
            )
            calls.append(
                collect(corvo.with_workspace(workspace).invoices.iterate(externalId=workspace))
            )
        await asyncio.gather(*calls)
    assert len(seen) == 80
    assert all(external_id == sent for external_id, sent in seen)


@respx.mock
@pytest.mark.parametrize(
    "status, code",
    [
        (404, "ERROR_WORKSPACE_NOT_FOUND"),
        (403, "ERROR_WORKSPACE_PLAN_REQUIRED"),
        (409, "ERROR_WORKSPACE_EXTERNAL_ID_TAKEN"),
    ],
)
async def test_workspace_errors_reach_the_caller(status: int, code: str) -> None:
    respx.post(f"{V1}/workspaces").mock(
        return_value=httpx.Response(status, json={"code": code, "message": "Recusado"})
    )
    data, error = await client().workspaces.create({"name": "Cliente Exemplo"})
    assert data is None
    assert isinstance(error, CorvoApiError)
    assert (error.status, error.code, error.message) == (status, code, "Recusado")
