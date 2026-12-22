from typing import List
from urllib.parse import quote

from typing_extensions import Literal

from resend import request
from resend._base_response import BaseResponse
from resend.security_checks._security_check import (SecurityCheck,
                                                    SecurityCheckFinding,
                                                    SecurityCheckId)

# Async imports (optional - only available with pip install resend[async])
try:
    from resend.async_request import AsyncRequest
except ImportError:
    pass


class SecurityChecks:

    class GetResponse(SecurityCheck, BaseResponse):
        """
        GetResponse type that wraps a single security check
        """

    class ListResponse(BaseResponse):
        """
        ListResponse type that wraps every security check of the team

        Attributes:
            object (str): The object type, always "list"
            data (List[SecurityCheck]): Every security check
            has_more (bool): Always False. The list is never paginated
        """

        object: Literal["list"]
        data: List[SecurityCheck]
        has_more: Literal[False]

    class ListFindingsResponse(BaseResponse):
        """
        ListFindingsResponse type that wraps the findings of a security check

        Attributes:
            object (str): The object type, always "list"
            data (List[SecurityCheckFinding]): Up to 250 findings. finding_count on the check is the full number
            has_more (bool): Always False, even when the check has more than 250 findings
        """

        object: Literal["list"]
        data: List[SecurityCheckFinding]
        has_more: Literal[False]

    class RecheckResponse(BaseResponse):
        """
        RecheckResponse type returned when the checks are queued to run again

        Attributes:
            object (str): The object type, always "security_check_recheck"
        """

        object: Literal["security_check_recheck"]

    @classmethod
    def list(cls) -> ListResponse:
        """
        Retrieve every security check of your team, with its status and number of findings.
        see more: https://resend.com/docs/api-reference/security-checks/list-security-checks

        Returns:
            ListResponse: Every security check
        """
        resp = request.Request[SecurityChecks.ListResponse](
            path="/security-checks", params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def get(cls, security_check_id: SecurityCheckId) -> GetResponse:
        """
        Retrieve one security check, with its status and number of findings.
        see more: https://resend.com/docs/api-reference/security-checks/retrieve-security-check

        Args:
            security_check_id (str): The security check ID, like "api_keys.recently_used"

        Returns:
            GetResponse: The security check
        """
        resp = request.Request[SecurityChecks.GetResponse](
            path=f"/security-checks/{quote(security_check_id, safe='')}",
            params={},
            verb="get",
        ).perform_with_content()
        return resp

    @classmethod
    def list_findings(cls, security_check_id: SecurityCheckId) -> ListFindingsResponse:
        """
        Retrieve the API keys, apps, or client versions that a security check flags.
        see more: https://resend.com/docs/api-reference/security-checks/list-security-check-findings

        Args:
            security_check_id (str): The security check ID, like "api_keys.recently_used"

        Returns:
            ListFindingsResponse: The findings of the check
        """
        resp = request.Request[SecurityChecks.ListFindingsResponse](
            path=f"/security-checks/{quote(security_check_id, safe='')}/findings",
            params={},
            verb="get",
        ).perform_with_content()
        return resp

    @classmethod
    def recheck(cls) -> RecheckResponse:
        """
        Run every security check again, in the background.
        Results are usually ready within a minute: poll list() until updated_at changes.
        If a recheck was requested or finished in the last 15 seconds, no new run starts.
        see more: https://resend.com/docs/api-reference/security-checks/run-security-checks

        Returns:
            RecheckResponse: The recheck object
        """
        resp = request.Request[SecurityChecks.RecheckResponse](
            path="/security-checks/recheck", params={}, verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def list_async(cls) -> ListResponse:
        """
        Retrieve every security check of your team, with its status and number of findings (async).
        see more: https://resend.com/docs/api-reference/security-checks/list-security-checks

        Returns:
            ListResponse: Every security check
        """
        resp = await AsyncRequest[SecurityChecks.ListResponse](
            path="/security-checks", params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def get_async(cls, security_check_id: SecurityCheckId) -> GetResponse:
        """
        Retrieve one security check, with its status and number of findings (async).
        see more: https://resend.com/docs/api-reference/security-checks/retrieve-security-check

        Args:
            security_check_id (str): The security check ID, like "api_keys.recently_used"

        Returns:
            GetResponse: The security check
        """
        resp = await AsyncRequest[SecurityChecks.GetResponse](
            path=f"/security-checks/{quote(security_check_id, safe='')}",
            params={},
            verb="get",
        ).perform_with_content()
        return resp

    @classmethod
    async def list_findings_async(
        cls, security_check_id: SecurityCheckId
    ) -> ListFindingsResponse:
        """
        Retrieve the API keys, apps, or client versions that a security check flags (async).
        see more: https://resend.com/docs/api-reference/security-checks/list-security-check-findings

        Args:
            security_check_id (str): The security check ID, like "api_keys.recently_used"

        Returns:
            ListFindingsResponse: The findings of the check
        """
        resp = await AsyncRequest[SecurityChecks.ListFindingsResponse](
            path=f"/security-checks/{quote(security_check_id, safe='')}/findings",
            params={},
            verb="get",
        ).perform_with_content()
        return resp

    @classmethod
    async def recheck_async(cls) -> RecheckResponse:
        """
        Run every security check again, in the background (async).
        Results are usually ready within a minute: poll list_async() until updated_at changes.
        If a recheck was requested or finished in the last 15 seconds, no new run starts.
        see more: https://resend.com/docs/api-reference/security-checks/run-security-checks

        Returns:
            RecheckResponse: The recheck object
        """
        resp = await AsyncRequest[SecurityChecks.RecheckResponse](
            path="/security-checks/recheck", params={}, verb="post"
        ).perform_with_content()
        return resp
