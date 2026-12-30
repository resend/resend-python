import subprocess
import sys
from typing import Any, List

import httpx
import httpx2
import pytest

import resend
from resend.exceptions import ResendError

pytestmark = pytest.mark.asyncio

PARAMS: resend.Emails.SendParams = {
    "from": "team@example.com",
    "to": ["user@example.com"],
    "subject": "Test",
    "text": "Hello",
}


@pytest.fixture(autouse=True)  # type: ignore
def configure(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(resend, "api_key", "re_test")
    monkeypatch.setattr(resend, "api_url", "https://test.invalid")
    monkeypatch.setattr(
        resend, "default_async_http_client", resend.default_async_http_client
    )


def recording_transport(requests: List[httpx.Request]) -> httpx.MockTransport:
    def respond(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"id": "email_1"})

    return httpx.MockTransport(respond)


async def test_provided_client_is_reused_and_left_open(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requests: List[httpx.Request] = []
    client = httpx.AsyncClient(transport=recording_transport(requests))

    def no_new_client(*args: Any, **kwargs: Any) -> httpx.AsyncClient:
        raise AssertionError("HTTPXClient created its own httpx.AsyncClient")

    monkeypatch.setattr(httpx, "AsyncClient", no_new_client)
    resend.default_async_http_client = resend.HTTPXClient(client=client)

    for _ in range(3):
        email = await resend.Emails.send_async(PARAMS)
        assert email["id"] == "email_1"

    assert len(requests) == 3
    assert all(r.url == "https://test.invalid/emails" for r in requests)
    assert not client.is_closed
    await client.aclose()


async def test_provided_client_sends_files() -> None:
    requests: List[httpx.Request] = []
    async with httpx.AsyncClient(transport=recording_transport(requests)) as client:
        content, status_code, _ = await resend.HTTPXClient(client=client).request(
            method="post",
            url="https://test.invalid/upload",
            headers={},
            files={"file": ("a.csv", b"email\n", "text/csv")},
            data={"name": "a"},
        )

    assert status_code == 200
    assert b"email_1" in content
    assert requests[0].headers["content-type"].startswith("multipart/form-data")
    assert b'name="name"' in requests[0].content


async def test_provided_client_request_error_raises_resend_error() -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    async with httpx.AsyncClient(transport=httpx.MockTransport(fail)) as client:
        resend.default_async_http_client = resend.HTTPXClient(client=client)

        with pytest.raises(ResendError) as error:
            await resend.Emails.send_async(PARAMS)

    assert error.value.error_type == "HttpClientError"
    assert "connection refused" in error.value.message


async def test_without_client_a_new_client_is_created_per_request(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requests: List[httpx.Request] = []
    created: List[Any] = []
    real_async_client = httpx.AsyncClient

    def counting_client(*args: Any, **kwargs: Any) -> httpx.AsyncClient:
        created.append(kwargs.get("timeout"))
        kwargs["transport"] = recording_transport(requests)
        return real_async_client(*args, **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", counting_client)
    resend.default_async_http_client = resend.HTTPXClient(timeout=60)

    await resend.Emails.send_async(PARAMS)
    await resend.Emails.send_async(PARAMS)

    assert created == [60, 60]
    assert len(requests) == 2


async def test_explicit_timeout_overrides_provided_client_timeout() -> None:
    requests: List[httpx.Request] = []
    async with httpx.AsyncClient(
        timeout=30, transport=recording_transport(requests)
    ) as client:
        resend.default_async_http_client = resend.HTTPXClient(
            timeout=7, client=client
        )
        await resend.Emails.send_async(PARAMS)

    assert requests[0].extensions["timeout"]["read"] == 7


async def test_provided_client_timeout_is_kept_without_explicit_timeout() -> None:
    requests: List[httpx.Request] = []
    async with httpx.AsyncClient(
        timeout=30, transport=recording_transport(requests)
    ) as client:
        resend.default_async_http_client = resend.HTTPXClient(client=client)
        await resend.Emails.send_async(PARAMS)

    assert requests[0].extensions["timeout"]["read"] == 30


async def test_provided_httpx2_client_is_used_with_its_own_timeout() -> None:
    requests: List[httpx2.Request] = []

    def respond(request: httpx2.Request) -> httpx2.Response:
        requests.append(request)
        return httpx2.Response(200, json={"id": "email_1"})

    async with httpx2.AsyncClient(
        timeout=30, transport=httpx2.MockTransport(respond)
    ) as client:
        resend.default_async_http_client = resend.HTTPXClient(client=client)
        email = await resend.Emails.send_async(PARAMS)

    assert email["id"] == "email_1"
    assert requests[0].extensions["timeout"]["read"] == 30


async def test_provided_httpx2_client_request_error_raises_runtime_error() -> None:
    def fail(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("connection refused", request=request)

    async with httpx2.AsyncClient(transport=httpx2.MockTransport(fail)) as client:
        with pytest.raises(RuntimeError):
            await resend.HTTPXClient(client=client).request(
                method="get", url="https://test.invalid/emails", headers={}
            )


def test_async_calls_work_when_only_httpx2_is_installed() -> None:
    script = """
import asyncio, sys
sys.modules["httpx"] = None
import httpx2, resend

def respond(request):
    return httpx2.Response(200, json={"id": "email_1"})

real_async_client = httpx2.AsyncClient
httpx2.AsyncClient = lambda **kwargs: real_async_client(
    transport=httpx2.MockTransport(respond), **kwargs
)
resend.api_key = "re_test"
email = asyncio.run(resend.Emails.send_async(%r))
assert email["id"] == "email_1"
""" % (PARAMS,)
    subprocess.run([sys.executable, "-c", script], check=True)
