import json
from typing import Dict, List
from unittest.mock import patch

import httpx
import pytest

import resend
from resend.exceptions import NoContentError
from tests.conftest import AsyncResendBaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


def _make_async_client(
    requests: List[httpx.Request], payload: Dict[str, object]
) -> httpx.AsyncClient:
    def respond(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=payload)

    return httpx.AsyncClient(transport=httpx.MockTransport(respond))


class TestResendEmailsAsync(AsyncResendBaseTest):
    async def test_email_list_async(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
                        "to": ["james@bond.com"],
                        "from": "onboarding@resend.dev",
                        "created_at": "2023-04-03 22:13:42.674981+00",
                        "subject": "Hello World",
                        "html": "Hello",
                        "text": None,
                        "bcc": [None],
                        "cc": [None],
                        "reply_to": [None],
                        "last_event": "delivered",
                    }
                ],
            }
        )
        emails: resend.Emails.ListResponse = await resend.Emails.list_async()
        assert emails["object"] == "list"
        assert len(emails["data"]) == 1
        self.mock.assert_awaited_once_with(url="https://api.resend.com/emails")

    async def test_email_list_async_with_params(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [],
            }
        )
        list_params: resend.Emails.ListParams = {
            "limit": 5,
            "before": "cursor456",
        }
        emails: resend.Emails.ListResponse = await resend.Emails.list_async(
            params=list_params
        )
        assert emails["object"] == "list"
        assert emails["data"] == []
        self.mock.assert_awaited_once_with(
            url="https://api.resend.com/emails?limit=5&before=cursor456"
        )

    async def test_email_list_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await resend.Emails.list_async()


class TestEmailsAsyncRequestBody:
    async def test_share_async_defaults_to_empty_json_body(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        requests: List[httpx.Request] = []
        payload: Dict[str, object] = {
            "object": "email",
            "id": "49a3999c-0ce1-4ea6-ab68-afcd6dc2e794",
            "url": "https://resend.com/share/49a3999c-0ce1-4ea6-ab68-afcd6dc2e794",
        }
        monkeypatch.setattr(resend, "api_key", "re_123")
        async with _make_async_client(requests, payload) as raw_client:
            with patch(
                "resend.default_async_http_client",
                resend.HTTPXClient(client=raw_client),
            ):
                shared = await resend.Emails.share_async(
                    email_id="49a3999c-0ce1-4ea6-ab68-afcd6dc2e794"
                )

        assert shared["id"] == "49a3999c-0ce1-4ea6-ab68-afcd6dc2e794"
        assert len(requests) == 1
        assert requests[0].method == "POST"
        assert (
            str(requests[0].url)
            == "https://api.resend.com/emails/49a3999c-0ce1-4ea6-ab68-afcd6dc2e794/share"
        )
        assert json.loads(requests[0].content.decode("utf-8")) == {}

    async def test_share_async_sends_expires_in_body(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        requests: List[httpx.Request] = []
        payload: Dict[str, object] = {
            "object": "email",
            "id": "49a3999c-0ce1-4ea6-ab68-afcd6dc2e794",
            "url": "https://resend.com/share/49a3999c-0ce1-4ea6-ab68-afcd6dc2e794",
        }
        monkeypatch.setattr(resend, "api_key", "re_123")
        params: resend.Emails.ShareParams = {"expires_in": "10m"}
        async with _make_async_client(requests, payload) as raw_client:
            with patch(
                "resend.default_async_http_client",
                resend.HTTPXClient(client=raw_client),
            ):
                shared = await resend.Emails.share_async(
                    email_id="49a3999c-0ce1-4ea6-ab68-afcd6dc2e794",
                    params=params,
                )

        assert shared["url"] == (
            "https://resend.com/share/49a3999c-0ce1-4ea6-ab68-afcd6dc2e794"
        )
        assert len(requests) == 1
        assert requests[0].method == "POST"
        assert (
            str(requests[0].url)
            == "https://api.resend.com/emails/49a3999c-0ce1-4ea6-ab68-afcd6dc2e794/share"
        )
        assert json.loads(requests[0].content.decode("utf-8")) == {"expires_in": "10m"}
