from typing import Any, Dict
from unittest import TestCase
from unittest.mock import create_autospec

import resend
from resend.exceptions import NoContentError, ValidationError
from resend.http_client import HTTPClient
from tests.conftest import ResendBaseTest

# flake8: noqa

SDK_CHECK: Dict[str, Any] = {
    "object": "security_check",
    "id": "sdks.up_to_date",
    "severity": "medium",
    "status": "failed",
    "name": "Resend client versions",
    "description": "Some requests use an old Resend SDK or CLI.",
    "criteria": "Every SDK and CLI version that sent requests in the last 30 days needs to be current.",
    "dashboard_url": "https://resend.com/settings/security",
    "updated_at": "2026-12-10 03:00:00+00",
    "status_changed_at": "2026-12-03 03:00:00+00",
    "finding_count": 2,
}

UNKNOWN_CHECK: Dict[str, Any] = {
    "object": "security_check",
    "id": "api_keys.least_privilege",
    "severity": "medium",
    "status": "unknown",
    "name": "API key permissions",
    "description": "This check hasn't run yet.",
    "criteria": "Every API key needs the least access it uses.",
    "dashboard_url": None,
    "updated_at": None,
    "status_changed_at": None,
    "finding_count": 0,
}

SDK_FINDINGS: Dict[str, Any] = {
    "object": "list",
    "has_more": False,
    "data": [
        {
            "object": "sdk_version",
            "id": "resend-node@5.1.0",
            "name": "Node.js SDK 5.1.0",
            "latest_version": "6.48.0",
            "api_key_names": ["billing-worker"],
            "caller_count": 1,
        },
        {
            "object": "sdk_version",
            "id": "resend-python@1.0.0",
            "name": "Python SDK 1.0.0",
            "latest_version": None,
            "api_key_names": None,
            "caller_count": None,
        },
    ],
}

MEMBER_FINDINGS_ERROR: Dict[str, Any] = {
    "statusCode": 403,
    "name": "validation_error",
    "message": "Member findings aren't available through the API. View them in the dashboard, at the check's dashboard_url.",
}


class TestResendSecurityChecks(ResendBaseTest):
    def test_security_checks_list(self) -> None:
        self.set_mock_json(
            {"object": "list", "has_more": False, "data": [SDK_CHECK, UNKNOWN_CHECK]}
        )

        checks: resend.SecurityChecks.ListResponse = resend.SecurityChecks.list()
        assert checks["object"] == "list"
        assert checks["has_more"] is False
        assert [c["id"] for c in checks["data"]] == [
            "sdks.up_to_date",
            "api_keys.least_privilege",
        ]
        assert checks["data"][1]["updated_at"] is None
        assert checks["data"][1]["dashboard_url"] is None
        self.mock.assert_called_with(url="https://api.resend.com/security-checks")

    def test_should_list_security_checks_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = resend.SecurityChecks.list()

    def test_security_checks_get(self) -> None:
        self.set_mock_json(SDK_CHECK)

        check: resend.SecurityChecks.GetResponse = resend.SecurityChecks.get(
            "sdks.up_to_date"
        )
        assert check["id"] == "sdks.up_to_date"
        assert check["name"] == "Resend client versions"
        assert check["updated_at"] == "2026-12-10 03:00:00+00"
        assert check["finding_count"] == 2
        self.mock.assert_called_with(
            url="https://api.resend.com/security-checks/sdks.up_to_date"
        )

    def test_security_checks_get_encodes_the_id(self) -> None:
        self.set_mock_json(SDK_CHECK)

        resend.SecurityChecks.get("a/b?c")
        self.mock.assert_called_with(
            url="https://api.resend.com/security-checks/a%2Fb%3Fc"
        )

    def test_should_get_security_check_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = resend.SecurityChecks.get("sdks.up_to_date")

    def test_security_checks_list_findings(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "object": "api_key",
                        "id": "4f1c2b9e-0ce1-4ea6-ab68-afcd6dc2e794",
                        "name": "ci-deploy",
                    }
                ],
            }
        )

        findings: resend.SecurityChecks.ListFindingsResponse = (
            resend.SecurityChecks.list_findings("api_keys.recently_used")
        )
        assert findings["object"] == "list"
        assert findings["has_more"] is False
        assert len(findings["data"]) == 1
        finding = findings["data"][0]
        assert finding["object"] == "api_key"
        assert finding["id"] == "4f1c2b9e-0ce1-4ea6-ab68-afcd6dc2e794"
        assert finding["name"] == "ci-deploy"
        self.mock.assert_called_with(
            url="https://api.resend.com/security-checks/api_keys.recently_used/findings"
        )

    def test_security_checks_list_findings_sdk_versions(self) -> None:
        self.set_mock_json(SDK_FINDINGS)

        first, second = resend.SecurityChecks.list_findings("sdks.up_to_date")["data"]
        assert first["object"] == "sdk_version"
        assert first["latest_version"] == "6.48.0"
        assert first["api_key_names"] == ["billing-worker"]
        assert first["caller_count"] == 1
        assert second["object"] == "sdk_version"
        assert second["latest_version"] is None
        assert second["api_key_names"] is None
        assert second["caller_count"] is None

    def test_security_checks_list_findings_encodes_the_id(self) -> None:
        self.set_mock_json(SDK_FINDINGS)

        resend.SecurityChecks.list_findings("a/b?c")
        self.mock.assert_called_with(
            url="https://api.resend.com/security-checks/a%2Fb%3Fc/findings"
        )

    def test_list_findings_of_a_member_check_raises_validation_error(self) -> None:
        self.set_mock_json(MEMBER_FINDINGS_ERROR)
        with self.assertRaises(ValidationError) as ctx:
            _ = resend.SecurityChecks.list_findings("members.mfa_enabled")
        assert ctx.exception.code == 403
        assert ctx.exception.message == MEMBER_FINDINGS_ERROR["message"]

    def test_should_list_findings_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = resend.SecurityChecks.list_findings("sdks.up_to_date")

    def test_security_checks_recheck(self) -> None:
        self.set_mock_json({"object": "security_check_recheck"})

        resp: resend.SecurityChecks.RecheckResponse = resend.SecurityChecks.recheck()
        assert resp["object"] == "security_check_recheck"
        self.mock.assert_called_with(
            url="https://api.resend.com/security-checks/recheck"
        )

    def test_should_recheck_security_checks_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = resend.SecurityChecks.recheck()


class TestSecurityChecksRecheckRequest(TestCase):
    def setUp(self) -> None:
        self.previous_api_key = resend.api_key
        resend.api_key = "re_123"
        self.mock_client = create_autospec(HTTPClient, instance=True)
        self.mock_client.request.return_value = (
            b'{"object": "security_check_recheck"}',
            202,
            {"Content-Type": "application/json"},
        )
        self.previous_http_client = resend.default_http_client
        resend.default_http_client = self.mock_client

    def tearDown(self) -> None:
        resend.default_http_client = self.previous_http_client
        resend.api_key = self.previous_api_key

    def test_recheck_posts(self) -> None:
        resend.SecurityChecks.recheck()

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["url"] == f"{resend.api_url}/security-checks/recheck"
