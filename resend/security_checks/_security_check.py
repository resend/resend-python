from typing import List, Optional, Union

from typing_extensions import Literal, TypedDict

SecurityCheckId = Union[
    Literal[
        "team.mfa_required",
        "team.owner_ratio",
        "members.mfa_enabled",
        "members.recently_signed_in",
        "api_keys.recently_used",
        "api_keys.least_privilege",
        "oauth_grants.recently_used",
        "sdks.up_to_date",
    ],
    str,
]


class SecurityCheckApiKeyFinding(TypedDict):
    object: Literal["api_key"]
    id: str
    """
    The API key ID
    """
    name: str
    """
    The API key name
    """


class SecurityCheckOAuthGrantFinding(TypedDict):
    object: Literal["oauth_grant"]
    id: str
    """
    The OAuth grant ID
    """
    name: str
    """
    The name of the app the grant was issued to
    """


class SecurityCheckSdkVersionFinding(TypedDict):
    object: Literal["sdk_version"]
    id: str
    """
    The SDK and version, like "resend-node@3.2.0"
    """
    name: str
    """
    The SDK name and version
    """
    latest_version: Optional[str]
    """
    The latest release of that SDK, or None for a result saved before the check recorded it
    """
    api_key_names: Optional[List[str]]
    """
    Up to 10 API keys that sent requests with that version, or None for a result saved before the check recorded it
    """
    caller_count: Optional[int]
    """
    Every API key, app and Vercel OIDC identity that sent requests with that version,
    or None for a result saved before the check recorded it
    """


SecurityCheckFinding = Union[
    SecurityCheckApiKeyFinding,
    SecurityCheckOAuthGrantFinding,
    SecurityCheckSdkVersionFinding,
]


class SecurityCheck(TypedDict):
    object: Literal["security_check"]
    id: SecurityCheckId
    """
    The security check ID, like "api_keys.recently_used"
    """
    severity: Literal["high", "medium", "low"]
    """
    How much the check counts toward the security score
    """
    status: Literal["passed", "failed", "unknown"]
    """
    "unknown" means the check hasn't run yet, or couldn't reach a result
    """
    title: str
    """
    The check's name
    """
    description: str
    """
    What the current status means
    """
    criteria: str
    """
    How the check decides: what counts and what doesn't. The same for every status
    """
    dashboard_url: Optional[str]
    """
    The dashboard page where you can fix the check, or None
    """
    evaluated_at: Optional[str]
    """
    When the check last ran, or None if it hasn't run yet
    """
    status_changed_at: Optional[str]
    """
    When the status last changed, or None if the check hasn't run yet
    """
    finding_count: int
    """
    How many things make the check fail, including ones not listed in findings
    """
    findings: List[SecurityCheckFinding]
    """
    Up to 100 of the things that make the check fail. Findings about members are never listed.
    For api_keys.recently_used and oauth_grants.recently_used, a key or app used since the check last ran is left out.
    """
