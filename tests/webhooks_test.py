import base64
import hmac
import time
from hashlib import sha256
from typing import Any, Dict
from unittest import TestCase
from unittest.mock import create_autospec

import pytest

import resend
from resend.exceptions import NoContentError
from resend.http_client import HTTPClient
from tests.conftest import ResendBaseTest


class TestWebhooks(ResendBaseTest):
    def test_webhooks_create(self) -> None:
        create_webhook_response = {
            "object": "webhook",
            "id": "wh_123",
            "signing_secret": "whsec_test123",
        }
        self.set_mock_json(create_webhook_response)

        params: resend.Webhooks.CreateParams = {
            "endpoint": "https://example.com/webhook",
            "events": ["email.sent", "email.delivered"],
        }

        webhook = resend.Webhooks.create(params)
        assert webhook["id"] == "wh_123"
        assert webhook["signing_secret"] == "whsec_test123"

    def test_webhooks_get(self) -> None:
        webhook_response = {
            "id": "wh_123",
            "object": "webhook",
            "created_at": "2024-01-01 00:00:00+00",
            "status": "enabled",
            "endpoint": "https://example.com/webhook",
            "events": ["email.sent"],
            "signing_secret": None,
        }
        self.set_mock_json(webhook_response)

        webhook = resend.Webhooks.get("wh_123")
        assert webhook["id"] == "wh_123"
        assert webhook["endpoint"] == "https://example.com/webhook"
        assert webhook["status"] == "enabled"

    def test_webhooks_update(self) -> None:
        update_response = {"object": "webhook", "id": "wh_123"}
        self.set_mock_json(update_response)

        params: resend.Webhooks.UpdateParams = {
            "webhook_id": "wh_123",
            "endpoint": "https://new-endpoint.com/webhook",
            "status": "disabled",
        }

        webhook = resend.Webhooks.update(params)
        assert webhook["id"] == "wh_123"

    def test_webhooks_list(self) -> None:
        list_response = {
            "object": "list",
            "data": [
                {
                    "id": "wh_123",
                    "object": "webhook",
                    "created_at": "2024-01-01 00:00:00+00",
                    "status": "enabled",
                    "endpoint": "https://example.com/webhook",
                    "events": ["email.sent"],
                    "signing_secret": None,
                }
            ],
            "has_more": False,
        }
        self.set_mock_json(list_response)

        webhooks = resend.Webhooks.list()
        assert webhooks["object"] == "list"
        assert len(webhooks["data"]) == 1
        assert webhooks["data"][0]["id"] == "wh_123"

    def test_webhooks_list_events(self) -> None:
        response = {
            "object": "list",
            "has_more": True,
            "data": [
                {
                    "id": "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2",
                    "type": "email.sent",
                    "created_at": "2024-01-01T00:00:00.000Z",
                    "status": "success",
                }
            ],
        }
        self.set_mock_json(response)
        params: resend.Webhooks.ListEventsParams = {
            "limit": 10,
            "after": "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2",
        }

        events = resend.Webhooks.list_events("wh_123", params)

        assert events == response
        self.mock.assert_called_once_with(
            url="https://api.resend.com/webhooks/wh_123/events?limit=10&after=msg_1srOrx2ZWZBpBUvZwXKQmoEYga2"
        )

    def test_webhooks_get_event(self) -> None:
        response = {
            "object": "webhook_event",
            "id": "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2",
            "type": "email.sent",
            "created_at": "2024-01-01T00:00:00.000Z",
            "status": "pending",
            "next_attempt_at": None,
            "payload": {
                "type": "email.sent",
                "created_at": "2024-01-01T00:00:00.000Z",
                "data": {},
            },
        }
        self.set_mock_json(response)

        event = resend.Webhooks.get_event(
            "wh_123", "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2"
        )

        assert event == response
        self.mock.assert_called_once_with(
            url="https://api.resend.com/webhooks/wh_123/events/msg_1srOrx2ZWZBpBUvZwXKQmoEYga2"
        )

    def test_replay_event_raises_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = resend.Webhooks.replay_event(
                "wh_123", "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2"
            )

    def test_webhooks_list_event_attempts(self) -> None:
        response = {
            "object": "list",
            "has_more": False,
            "data": [
                {
                    "id": "atmpt_2ZbUCwvGmIT4mLIN6d3Yz0Ainbd",
                    "http_status_code": 200,
                    "response": "OK",
                    "sent_at": "2024-01-01T00:00:00.000Z",
                }
            ],
        }
        self.set_mock_json(response)
        params: resend.Webhooks.ListEventAttemptsParams = {
            "limit": 5,
            "after": "atmpt_2ZbUCwvGmIT4mLIN6d3Yz0Ainbd",
        }

        attempts = resend.Webhooks.list_event_attempts(
            "wh_123", "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2", params
        )

        assert attempts == response
        self.mock.assert_called_once_with(
            url="https://api.resend.com/webhooks/wh_123/events/msg_1srOrx2ZWZBpBUvZwXKQmoEYga2/attempts?limit=5&after=atmpt_2ZbUCwvGmIT4mLIN6d3Yz0Ainbd"
        )

    def test_webhooks_remove(self) -> None:
        delete_response = {"object": "webhook", "id": "wh_123", "deleted": True}
        self.set_mock_json(delete_response)

        result = resend.Webhooks.remove("wh_123")
        assert result["id"] == "wh_123"
        assert result["deleted"] is True

    def test_rotate_signing_secret_raises_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = resend.Webhooks.rotate_signing_secret("wh_123")


class TestWebhooksRequest(TestCase):
    def setUp(self) -> None:
        resend.api_key = "re_123"
        self.mock_client = create_autospec(HTTPClient, instance=True)
        self.mock_client.name = "mock"
        self.mock_client.request.return_value = (
            b'{"object": "webhook_event", "id": "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2"}',
            200,
            {"Content-Type": "application/json"},
        )
        self.previous_http_client = resend.default_http_client
        resend.default_http_client = self.mock_client

    def tearDown(self) -> None:
        resend.default_http_client = self.previous_http_client

    def test_replay_event_posts_to_the_replay_path(self) -> None:
        event = resend.Webhooks.replay_event(
            "wh_123", "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2"
        )

        assert event["object"] == "webhook_event"
        assert event["id"] == "msg_1srOrx2ZWZBpBUvZwXKQmoEYga2"
        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert (
            kwargs["url"]
            == "https://api.resend.com/webhooks/wh_123/events/msg_1srOrx2ZWZBpBUvZwXKQmoEYga2/replay"
        )

    def test_rotate_signing_secret_posts_to_the_rotate_path(self) -> None:
        self.mock_client.request.return_value = (
            b'{"object": "webhook", "id": "wh_123", "signing_secret": "whsec_new"}',
            200,
            {"Content-Type": "application/json"},
        )

        webhook = resend.Webhooks.rotate_signing_secret("wh_123")

        assert webhook["object"] == "webhook"
        assert webhook["id"] == "wh_123"
        assert webhook["signing_secret"] == "whsec_new"
        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert (
            kwargs["url"]
            == "https://api.resend.com/webhooks/wh_123/signing-secret/rotate"
        )


class TestWebhookVerification:
    """Test webhook signature verification"""

    def _generate_test_signature(
        self, secret: str, msg_id: str, timestamp: str, payload: str
    ) -> str:
        """Generate a valid signature for testing"""
        # Remove whsec_ prefix and decode
        secret_bytes = base64.b64decode(secret.replace("whsec_", ""))

        # Construct signed content
        signed_content = f"{msg_id}.{timestamp}.{payload}"

        # Generate signature
        h = hmac.new(secret_bytes, signed_content.encode("utf-8"), sha256)
        signature = base64.b64encode(h.digest()).decode("utf-8")

        return f"v1,{signature}"

    def test_verify_valid_webhook(self) -> None:
        """Test successful webhook verification returns the parsed payload"""
        # Use a base64-encoded secret
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_123"
        timestamp = str(int(time.time()))
        payload = (
            '{"type":"email.sent","created_at":"2026-02-22T23:41:12.126Z",'
            '"data":{"email_id":"123","message_id":"<111@example.com>",'
            '"from":"Acme <onboarding@resend.dev>","to":["delivered@resend.dev"],'
            '"subject":"Hello","created_at":"2026-02-22T23:41:11.894Z"}}'
        )

        signature = self._generate_test_signature(secret, msg_id, timestamp, payload)

        headers: resend.WebhookHeaders = {
            "id": msg_id,
            "timestamp": timestamp,
            "signature": signature,
        }

        options: resend.VerifyWebhookOptions = {
            "payload": payload,
            "headers": headers,
            "webhook_secret": secret,
        }

        event = resend.Webhooks.verify(options)
        assert event["type"] == "email.sent"
        assert event["data"]["email_id"] == "123"
        assert event["data"]["message_id"] == "<111@example.com>"
        assert event["data"]["from"] == "Acme <onboarding@resend.dev>"

    def test_verify_invalid_signature(self) -> None:
        """Test webhook verification with invalid signature"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_123"
        timestamp = str(int(time.time()))
        payload = '{"type":"email.sent","data":{"email_id":"123"}}'

        headers: resend.WebhookHeaders = {
            "id": msg_id,
            "timestamp": timestamp,
            "signature": "v1,invalid_signature",
        }

        options: resend.VerifyWebhookOptions = {
            "payload": payload,
            "headers": headers,
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="no matching signature found"):
            resend.Webhooks.verify(options)

    def test_verify_non_ascii_signature(self) -> None:
        """Test webhook verification rejects a non-ASCII signature with ValueError"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")

        options: resend.VerifyWebhookOptions = {
            "payload": '{"type":"email.sent","data":{"email_id":"123"}}',
            "headers": {
                "id": "msg_123",
                "timestamp": str(int(time.time())),
                "signature": "v1,\u00e9\u00e8",
            },
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="no matching signature found"):
            resend.Webhooks.verify(options)

    def test_verify_unpaired_surrogate_signature(self) -> None:
        """Test webhook verification rejects a signature with an unpaired surrogate with ValueError"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")

        options: resend.VerifyWebhookOptions = {
            "payload": '{"type":"email.sent","data":{"email_id":"123"}}',
            "headers": {
                "id": "msg_123",
                "timestamp": str(int(time.time())),
                # A raw 0xE9 header byte decoded with errors="surrogateescape"
                "signature": "v1,\udce9",
            },
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="no matching signature found"):
            resend.Webhooks.verify(options)

    def test_verify_expired_timestamp(self) -> None:
        """Test webhook verification with expired timestamp"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_123"
        # Timestamp from 10 minutes ago (beyond the 5-minute tolerance)
        timestamp = str(int(time.time()) - 600)
        payload = '{"type":"email.sent","data":{"email_id":"123"}}'

        signature = self._generate_test_signature(secret, msg_id, timestamp, payload)

        headers: resend.WebhookHeaders = {
            "id": msg_id,
            "timestamp": timestamp,
            "signature": signature,
        }

        options: resend.VerifyWebhookOptions = {
            "payload": payload,
            "headers": headers,
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="timestamp outside tolerance window"):
            resend.Webhooks.verify(options)

    def test_verify_missing_payload(self) -> None:
        """Test webhook verification with missing payload"""
        secret = "whsec_test123"

        headers: resend.WebhookHeaders = {
            "id": "msg_123",
            "timestamp": str(int(time.time())),
            "signature": "v1,sig",
        }

        options: Dict[str, Any] = {
            "payload": "",
            "headers": headers,
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="payload cannot be empty"):
            resend.Webhooks.verify(options)  # type: ignore

    def test_verify_missing_webhook_secret(self) -> None:
        """Test webhook verification with missing webhook secret"""
        headers: resend.WebhookHeaders = {
            "id": "msg_123",
            "timestamp": str(int(time.time())),
            "signature": "v1,sig",
        }

        options: Dict[str, Any] = {
            "payload": "test",
            "headers": headers,
            "webhook_secret": "",
        }

        with pytest.raises(ValueError, match="webhook_secret cannot be empty"):
            resend.Webhooks.verify(options)  # type: ignore

    def test_verify_missing_headers(self) -> None:
        """Test webhook verification with missing headers"""
        secret = "whsec_test123"

        # Test missing svix-id
        headers: resend.WebhookHeaders = {
            "id": "",
            "timestamp": str(int(time.time())),
            "signature": "v1,sig",
        }

        options: resend.VerifyWebhookOptions = {
            "payload": "test",
            "headers": headers,
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="svix-id header is required"):
            resend.Webhooks.verify(options)

    def test_verify_invalid_timestamp_format(self) -> None:
        """Test webhook verification with invalid timestamp format"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")

        headers: resend.WebhookHeaders = {
            "id": "msg_123",
            "timestamp": "not_a_number",
            "signature": "v1,sig",
        }

        options: resend.VerifyWebhookOptions = {
            "payload": "test",
            "headers": headers,
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="invalid timestamp format"):
            resend.Webhooks.verify(options)

    def test_verify_multiple_signatures(self) -> None:
        """Test webhook verification with multiple signatures (one valid)"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_123"
        timestamp = str(int(time.time()))
        payload = '{"type":"email.sent","data":{"email_id":"123"}}'

        valid_signature = self._generate_test_signature(
            secret, msg_id, timestamp, payload
        )

        # Create signature header with multiple signatures (Svix format)
        headers: resend.WebhookHeaders = {
            "id": msg_id,
            "timestamp": timestamp,
            "signature": f"v1,invalid_sig1 {valid_signature} v1,invalid_sig2",
        }

        options: resend.VerifyWebhookOptions = {
            "payload": payload,
            "headers": headers,
            "webhook_secret": secret,
        }

        # Should not raise an exception (finds the valid signature)
        event = resend.Webhooks.verify(options)
        assert event["type"] == "email.sent"

    def test_verify_returns_received_email_payload(self) -> None:
        """Test verify returns typed inbound email fields including message_id"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_456"
        timestamp = str(int(time.time()))
        payload = (
            '{"type":"email.received","created_at":"2026-02-22T23:41:12.126Z",'
            '"data":{"email_id":"567","created_at":"2026-02-22T23:41:11.894Z",'
            '"from":"onboarding@resend.dev","to":["delivered@resend.dev"],'
            '"bcc":[],"cc":[],"received_for":["forwarded@example.com"],'
            '"message_id":"<111-222-333@email.example.com>",'
            '"subject":"Inbound","attachments":[]}}'
        )

        signature = self._generate_test_signature(secret, msg_id, timestamp, payload)
        options: resend.VerifyWebhookOptions = {
            "payload": payload,
            "headers": {
                "id": msg_id,
                "timestamp": timestamp,
                "signature": signature,
            },
            "webhook_secret": secret,
        }

        event = resend.Webhooks.verify(options)
        assert event["type"] == "email.received"
        assert event["data"]["message_id"] == "<111-222-333@email.example.com>"
        assert event["data"]["received_for"] == ["forwarded@example.com"]

    def test_verify_returns_bounced_payload(self) -> None:
        """Test verify returns the nested bounce object including diagnosticCode"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_bounce"
        timestamp = str(int(time.time()))
        payload = (
            '{"type":"email.bounced","created_at":"2026-02-22T23:41:12.126Z",'
            '"data":{"email_id":"123","message_id":"<111@example.com>",'
            '"from":"Acme <onboarding@resend.dev>","to":["bounced@resend.dev"],'
            '"subject":"Hello","created_at":"2026-02-22T23:41:11.894Z",'
            '"bounce":{"diagnosticCode":"smtp; 550 5.1.1 user unknown",'
            '"message":"The recipient does not exist.",'
            '"subType":"General","type":"Permanent"}}}'
        )

        signature = self._generate_test_signature(secret, msg_id, timestamp, payload)
        options: resend.VerifyWebhookOptions = {
            "payload": payload,
            "headers": {
                "id": msg_id,
                "timestamp": timestamp,
                "signature": signature,
            },
            "webhook_secret": secret,
        }

        event = resend.Webhooks.verify(options)
        assert event["type"] == "email.bounced"
        bounce = event["data"]["bounce"]
        assert bounce["diagnosticCode"] == "smtp; 550 5.1.1 user unknown"
        assert bounce["type"] == "Permanent"
        assert bounce["subType"] == "General"

    def test_verify_invalid_json_payload(self) -> None:
        """Test verify raises when the signature is valid but the body is not JSON"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_789"
        timestamp = str(int(time.time()))
        payload = "not-json"

        signature = self._generate_test_signature(secret, msg_id, timestamp, payload)
        options: resend.VerifyWebhookOptions = {
            "payload": payload,
            "headers": {
                "id": msg_id,
                "timestamp": timestamp,
                "signature": signature,
            },
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="failed to parse webhook payload"):
            resend.Webhooks.verify(options)

    def test_verify_tampered_payload(self) -> None:
        """Test webhook verification with tampered payload"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_123"
        timestamp = str(int(time.time()))
        original_payload = '{"type":"email.sent","data":{"email_id":"123"}}'

        # Generate signature with original payload
        signature = self._generate_test_signature(
            secret, msg_id, timestamp, original_payload
        )

        # But try to verify with tampered payload
        tampered_payload = '{"type":"email.sent","data":{"email_id":"456"}}'

        headers: resend.WebhookHeaders = {
            "id": msg_id,
            "timestamp": timestamp,
            "signature": signature,
        }

        options: resend.VerifyWebhookOptions = {
            "payload": tampered_payload,
            "headers": headers,
            "webhook_secret": secret,
        }

        with pytest.raises(ValueError, match="no matching signature found"):
            resend.Webhooks.verify(options)

    def test_verify_rejects_non_v1_signature_prefix(self) -> None:
        """Test webhook verification requires the v1 signature version prefix"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_123"
        timestamp = str(int(time.time()))
        payload = '{"type":"email.sent","data":{"email_id":"123"}}'

        valid_v1 = self._generate_test_signature(secret, msg_id, timestamp, payload)
        _, valid_digest = valid_v1.split(",", 1)

        for prefix in ("v0", "v2"):
            with pytest.raises(ValueError, match="no matching signature found"):
                resend.Webhooks.verify(
                    {
                        "payload": payload,
                        "headers": {
                            "id": msg_id,
                            "timestamp": timestamp,
                            "signature": f"{prefix},{valid_digest}",
                        },
                        "webhook_secret": secret,
                    }
                )

        event = resend.Webhooks.verify(
            {
                "payload": payload,
                "headers": {
                    "id": msg_id,
                    "timestamp": timestamp,
                    "signature": f"v0,{valid_digest} {valid_v1}",
                },
                "webhook_secret": secret,
            }
        )
        assert event["type"] == "email.sent"

    def test_verify_rejects_empty_secret_after_prefix(self) -> None:
        """Test webhook verification rejects secrets that are empty after stripping whitespace/prefix"""
        msg_id = "msg_123"
        timestamp = str(int(time.time()))
        payload = '{"type":"email.sent","data":{"email_id":"123"}}'
        signed_content = f"{msg_id}.{timestamp}.{payload}".encode("utf-8")
        empty_key_digest = base64.b64encode(
            hmac.new(b"", signed_content, sha256).digest()
        ).decode("utf-8")

        for empty_secret in ("whsec_", "   ", "whsec_   ", "  whsec_  \n"):
            options: resend.VerifyWebhookOptions = {
                "payload": payload,
                "headers": {
                    "id": msg_id,
                    "timestamp": timestamp,
                    "signature": f"v1,{empty_key_digest}",
                },
                "webhook_secret": empty_secret,
            }

            with pytest.raises(ValueError, match="webhook_secret cannot be empty"):
                resend.Webhooks.verify(options)

    def test_verify_rejects_malformed_base64_secret(self) -> None:
        """Test webhook verification rejects malformed base64 secrets instead of silently stripping characters"""
        msg_id = "msg_123"
        timestamp = str(int(time.time()))
        payload = '{"type":"email.sent","data":{"email_id":"123"}}'
        signed_content = f"{msg_id}.{timestamp}.{payload}".encode("utf-8")

        malformed_secrets = (
            "whsec_!!!",
            "whsec_==",
            "whsec_====",
            "whsec_not-valid-b64a!",
            "whsec_ dGVzdF9zZWNyZXRfa2V5",
            "whsec_dGVzdF9z\nZWNyZXRfa2V5",
            "whsec_whsec_dGVzdGE=",
            "whsec_dGVzdA==AAAA",
        )
        for malformed_secret in malformed_secrets:
            permissive_key = (
                b"test"
                if malformed_secret == "whsec_dGVzdA==AAAA"
                else base64.b64decode(malformed_secret[6:])
            )
            forged_digest = base64.b64encode(
                hmac.new(permissive_key, signed_content, sha256).digest()
            ).decode("utf-8")

            options: resend.VerifyWebhookOptions = {
                "payload": payload,
                "headers": {
                    "id": msg_id,
                    "timestamp": timestamp,
                    "signature": f"v1,{forged_digest}",
                },
                "webhook_secret": malformed_secret,
            }

            with pytest.raises(ValueError, match="failed to decode webhook secret"):
                resend.Webhooks.verify(options)

    def test_verify_trims_surrounding_whitespace_on_secret(self) -> None:
        """Test webhook verification tolerates leading/trailing whitespace around a valid secret"""
        secret = "whsec_" + base64.b64encode(b"test_secret_key").decode("utf-8")
        msg_id = "msg_123"
        timestamp = str(int(time.time()))
        payload = '{"type":"email.sent","data":{"email_id":"123"}}'
        signature = self._generate_test_signature(secret, msg_id, timestamp, payload)

        for padded_secret in (f"  {secret}\n", f"{secret}\n"):
            event = resend.Webhooks.verify(
                {
                    "payload": payload,
                    "headers": {
                        "id": msg_id,
                        "timestamp": timestamp,
                        "signature": signature,
                    },
                    "webhook_secret": padded_secret,
                }
            )
            assert event["type"] == "email.sent"
