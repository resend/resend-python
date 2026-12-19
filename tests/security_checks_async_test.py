import pytest

import resend
from resend.exceptions import NoContentError
from tests.conftest import AsyncResendBaseTest
from tests.security_checks_test import SDK_CHECK, UNKNOWN_CHECK

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestResendSecurityChecksAsync(AsyncResendBaseTest):
    async def test_security_checks_list_async(self) -> None:
        self.set_mock_json(
            {"object": "list", "has_more": False, "data": [SDK_CHECK, UNKNOWN_CHECK]}
        )

        checks: resend.SecurityChecks.ListResponse = (
            await resend.SecurityChecks.list_async()
        )
        assert checks["object"] == "list"
        assert len(checks["data"]) == 2
        self.mock.assert_called_with(url="https://api.resend.com/security-checks")

    async def test_should_list_security_checks_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await resend.SecurityChecks.list_async()

    async def test_security_checks_get_async(self) -> None:
        self.set_mock_json(SDK_CHECK)

        check: resend.SecurityChecks.GetResponse = (
            await resend.SecurityChecks.get_async("sdks.up_to_date")
        )
        assert check["id"] == "sdks.up_to_date"
        assert check["findings"][0]["object"] == "sdk_version"
        self.mock.assert_called_with(
            url="https://api.resend.com/security-checks/sdks.up_to_date"
        )

    async def test_should_get_security_check_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await resend.SecurityChecks.get_async("sdks.up_to_date")

    async def test_security_checks_recheck_async(self) -> None:
        self.set_mock_json({"object": "security_check_recheck"})

        resp: resend.SecurityChecks.RecheckResponse = (
            await resend.SecurityChecks.recheck_async()
        )
        assert resp["object"] == "security_check_recheck"
        self.mock.assert_called_with(
            url="https://api.resend.com/security-checks/recheck"
        )

    async def test_should_recheck_security_checks_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await resend.SecurityChecks.recheck_async()
