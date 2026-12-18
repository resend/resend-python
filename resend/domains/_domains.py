from typing import Any, Dict, List, Optional, Union, cast

from typing_extensions import Literal, NotRequired, TypedDict

from resend import request
from resend._base_response import BaseResponse
from resend.domains._domain import (Domain, DomainCapabilities,
                                    DomainCapabilityStatus, DomainConnectLink)
from resend.domains._record import Record
from resend.domains.claims._domain_claims import DomainClaims
from resend.domains.forge._domain_forge import DomainForge
from resend.pagination_helper import PaginationHelper, warn_list_without_limit

# Async imports (optional - only available with pip install resend[async])
try:
    from resend.async_request import AsyncRequest
except ImportError:
    pass

TlsOptions = Literal["enforced", "opportunistic"]

VerifyDomainScope = Literal["forge"]


class Domains:

    class Claims(DomainClaims):
        pass

    class Forge(DomainForge):
        pass

    class ListParams(TypedDict):
        limit: NotRequired[int]
        """
        Number of domains to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The ID after which we'll retrieve more domains (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the before parameter.
        """
        before: NotRequired[str]
        """
        The ID before which we'll retrieve more domains (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the after parameter.
        """

    class ListResponse(BaseResponse):
        """
        ListResponse type that wraps a list of domain objects with pagination metadata

        Attributes:
            object (str): The object type, always "list"
            data (List[Domain]): A list of domain objects
            has_more (bool): Whether there are more results available
        """

        object: str
        """
        The object type, always "list"
        """
        data: List[Domain]
        """
        A list of domain objects
        """
        has_more: bool
        """
        Whether there are more results available for pagination
        """

    class CreateDomainResponse(BaseResponse):
        """
        CreateDomainResponse is the type that wraps the response of the domain that was created

        Attributes:
            id (str): The ID of the created domain
            name (str): The name of the created domain
            created_at (str): When the domain was created
            status (str): Status of the domain
            region (str): The region where emails will be sent from
            records (Union[List[Record], None]): The list of domain records
            open_tracking (bool): Whether open tracking is enabled
            click_tracking (bool): Whether click tracking is enabled
            tracking_subdomain (str): The custom subdomain for tracking links
            capabilities (DomainCapabilities): The sending and receiving capabilities of the domain
        """

        id: str
        """
        The ID of the created domain
        """
        name: str
        """
        The name of the created domain
        """
        created_at: str
        """
        When the domain was created
        """
        status: str
        """
        Status of the domain
        """
        region: str
        """
        The region where emails will be sent from
        """
        records: Union[List[Record], None]
        """
        The list of domain records
        """
        open_tracking: NotRequired[bool]
        """
        Track email opens
        """
        click_tracking: NotRequired[bool]
        """
        Track clicks within the body of HTML emails
        """
        tracking_subdomain: NotRequired[str]
        """
        The custom subdomain used for click and open tracking links (e.g., "links")
        """
        capabilities: NotRequired[DomainCapabilities]
        """
        The sending and receiving capabilities of the domain
        """

    class UpdateDomainResponse(BaseResponse):
        """Response from updating a domain."""

        object: str
        id: str

    class VerifyDomainResponse(BaseResponse):
        """Response from requesting verification of a domain."""

        object: str
        id: str

    class ConnectLinkNotSupportedResponse(BaseResponse):
        """Response when the domain's DNS provider does not support Domain Connect."""

        object: Literal["connect_link"]
        supported: Literal[False]

    class ConnectLinkSupportedResponse(BaseResponse):
        """Response when the domain's DNS provider supports Domain Connect."""

        object: Literal["connect_link"]
        supported: Literal[True]
        dns_provider: str
        """
        The name of the domain's DNS provider (e.g., "Cloudflare")
        """
        links: List[DomainConnectLink]
        """
        The links that open the DNS provider to apply the domain's records
        """

    GetConnectLinkResponse = Union[
        ConnectLinkNotSupportedResponse, ConnectLinkSupportedResponse
    ]

    class RemoveDomainResponse(BaseResponse):
        """Response from removing a domain."""

        object: str
        id: str
        deleted: bool

    class CapabilitiesParams(TypedDict, total=False):
        """
        CapabilitiesParams sets which capabilities of a domain are enabled.
        At least one capability must stay enabled.
        """

        sending: DomainCapabilityStatus
        """
        Enable or disable sending emails from this domain.
        On create, the default is "enabled".
        """
        receiving: DomainCapabilityStatus
        """
        Enable or disable receiving emails to this domain.
        On create, the default is "disabled".
        """

    class UpdateParams(TypedDict):
        id: str
        """
        The domain ID.
        """
        click_tracking: NotRequired[bool]
        """
        Track clicks within the body of each HTML email.
        """
        open_tracking: NotRequired[bool]
        """
        Track the open rate of each email.
        """
        tls: NotRequired[TlsOptions]
        """
        default: "opportunistic"
        opportunistic: Opportunistic TLS means that it always attempts to make a
        secure connection to the receiving mail server.
        If it can't establish a secure connection, it sends the message unencrypted.

        enforced: Enforced TLS on the other hand, requires that the email
        communication must use TLS no matter what.
        If the receiving server does not support TLS, the email will not be sent.
        """
        tracking_subdomain: NotRequired[str]
        """
        The custom subdomain used for click and open tracking links (e.g., "links").
        """
        capabilities: NotRequired["Domains.CapabilitiesParams"]
        """
        The capabilities to change. A capability that is left out keeps its current value.
        """

    class VerifyParams(TypedDict):
        scope: NotRequired[List[VerifyDomainScope]]
        """
        Limit the check to specific records. Pass `["forge"]` to verify only
        the Forge record and leave the other records untouched. Requires Forge
        to be enabled on the domain. When omitted, all records are checked.
        """

    class CreateParams(TypedDict):
        name: str
        """
        The domain name.
        """
        region: NotRequired[str]
        """
        The region where emails will be sent from.
        Possible values: us-east-1' | 'eu-west-1' | 'sa-east-1' | 'ap-northeast-1'
        """
        custom_return_path: NotRequired[str]
        """
        By default, Resend will use the `send` subdomain for the Return-Path address.
        You can change this by setting the optional `custom_return_path` parameter
        when creating a domain via the API or under Advanced options in the dashboard.
        """
        tracking_subdomain: NotRequired[str]
        """
        The custom subdomain used for click and open tracking links (e.g., "links").
        """
        click_tracking: NotRequired[bool]
        """
        Track clicks within the body of each HTML email.
        """
        open_tracking: NotRequired[bool]
        """
        Track the open rate of each email.
        """
        tls: NotRequired[TlsOptions]
        """
        default: "opportunistic"
        opportunistic: Opportunistic TLS means that it always attempts to make a
        secure connection to the receiving mail server.
        If it can't establish a secure connection, it sends the message unencrypted.

        enforced: Enforced TLS on the other hand, requires that the email
        communication must use TLS no matter what.
        If the receiving server does not support TLS, the email will not be sent.
        """
        capabilities: NotRequired["Domains.CapabilitiesParams"]
        """
        The capabilities to enable for the domain.
        """

    @classmethod
    def create(cls, params: CreateParams) -> CreateDomainResponse:
        """
        Create a domain through the Resend Email API.
        see more: https://resend.com/docs/api-reference/domains/create-domain

        Args:
            params (CreateParams): The domain creation parameters

        Returns:
            CreateDomainResponse: The created domain response
        """
        path = "/domains"
        resp = request.Request[Domains.CreateDomainResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    def update(cls, params: UpdateParams) -> UpdateDomainResponse:
        """
        Update an existing domain.
        see more: https://resend.com/docs/api-reference/domains/update-domain

        Args:
            params (UpdateParams): The domain update parameters

        Returns:
            UpdateDomainResponse: The domain update acknowledgment
        """
        path = f"/domains/{params['id']}"
        resp = request.Request[Domains.UpdateDomainResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    def get(cls, domain_id: str) -> Domain:
        """
        Retrieve a single domain for the authenticated user.
        see more: https://resend.com/docs/api-reference/domains/get-domain

        Args:
            domain_id (str): The domain ID

        Returns:
            Domain: The domain object
        """
        path = f"/domains/{domain_id}"
        resp = request.Request[Domain](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def list(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of domains for the authenticated user.
        see more: https://resend.com/docs/api-reference/domains/list-domains

        Args:
            params (Optional[ListParams]): Optional pagination parameters
                - limit: Number of domains to retrieve (max 100, min 1).
                  If not provided, all domains will be returned without pagination.
                - after: ID after which to retrieve more domains
                - before: ID before which to retrieve more domains

        Returns:
            ListResponse: A list of domain objects
        """
        warn_list_without_limit("resend.Domains.list", params)
        base_path = "/domains"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = request.Request[Domains.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def remove(cls, domain_id: str) -> RemoveDomainResponse:
        """
        Remove an existing domain.
        see more: https://resend.com/docs/api-reference/domains/delete-domain

        Args:
            domain_id (str): The domain ID

        Returns:
            RemoveDomainResponse: The domain ID and deletion result
        """
        path = f"/domains/{domain_id}"
        resp = request.Request[Domains.RemoveDomainResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp

    @classmethod
    def verify(
        cls, domain_id: str, params: Optional[VerifyParams] = None
    ) -> VerifyDomainResponse:
        """
        Request verification of an existing domain.
        see more: https://resend.com/docs/api-reference/domains/verify-domain

        Args:
            domain_id (str): The domain ID
            params (Optional[VerifyParams]): Optional verification parameters
                - scope: Pass ["forge"] to re-check only the Forge record

        Returns:
            VerifyDomainResponse: The domain verification acknowledgment
        """
        path = f"/domains/{domain_id}/verify"
        resp = request.Request[Domains.VerifyDomainResponse](
            path=path,
            params=cast(Dict[Any, Any], params) if params else {},
            verb="post",
        ).perform_with_content()
        return resp

    @classmethod
    def get_connect_link(cls, domain_id: str) -> GetConnectLinkResponse:
        """
        Retrieve the Domain Connect links that set up a domain's DNS records
        at its DNS provider.
        see more: https://resend.com/docs/api-reference/domains/get-domain-connect-link

        Args:
            domain_id (str): The domain ID

        Returns:
            GetConnectLinkResponse: Whether the DNS provider is supported and,
                when it is, the provider name and its links
        """
        path = f"/domains/{domain_id}/connect-link"
        resp = request.Request[Domains.GetConnectLinkResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def create_async(cls, params: CreateParams) -> CreateDomainResponse:
        """
        Create a domain through the Resend Email API (async).
        see more: https://resend.com/docs/api-reference/domains/create-domain

        Args:
            params (CreateParams): The domain creation parameters

        Returns:
            CreateDomainResponse: The created domain response
        """
        path = "/domains"
        resp = await AsyncRequest[Domains.CreateDomainResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def update_async(cls, params: UpdateParams) -> UpdateDomainResponse:
        """
        Update an existing domain (async).
        see more: https://resend.com/docs/api-reference/domains/update-domain

        Args:
            params (UpdateParams): The domain update parameters

        Returns:
            UpdateDomainResponse: The domain update acknowledgment
        """
        path = f"/domains/{params['id']}"
        resp = await AsyncRequest[Domains.UpdateDomainResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    async def get_async(cls, domain_id: str) -> Domain:
        """
        Retrieve a single domain for the authenticated user (async).
        see more: https://resend.com/docs/api-reference/domains/get-domain

        Args:
            domain_id (str): The domain ID

        Returns:
            Domain: The domain object
        """
        path = f"/domains/{domain_id}"
        resp = await AsyncRequest[Domain](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def list_async(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of domains for the authenticated user (async).
        see more: https://resend.com/docs/api-reference/domains/list-domains

        Args:
            params (Optional[ListParams]): Optional pagination parameters

        Returns:
            ListResponse: A list of domain objects
        """
        warn_list_without_limit("resend.Domains.list_async", params)
        base_path = "/domains"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = await AsyncRequest[Domains.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def remove_async(cls, domain_id: str) -> RemoveDomainResponse:
        """
        Remove an existing domain (async).
        see more: https://resend.com/docs/api-reference/domains/delete-domain

        Args:
            domain_id (str): The domain ID

        Returns:
            RemoveDomainResponse: The domain ID and deletion result
        """
        path = f"/domains/{domain_id}"
        resp = await AsyncRequest[Domains.RemoveDomainResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp

    @classmethod
    async def verify_async(
        cls, domain_id: str, params: Optional[VerifyParams] = None
    ) -> VerifyDomainResponse:
        """
        Request verification of an existing domain (async).
        see more: https://resend.com/docs/api-reference/domains/verify-domain

        Args:
            domain_id (str): The domain ID
            params (Optional[VerifyParams]): Optional verification parameters
                - scope: Pass ["forge"] to re-check only the Forge record

        Returns:
            VerifyDomainResponse: The domain verification acknowledgment
        """
        path = f"/domains/{domain_id}/verify"
        resp = await AsyncRequest[Domains.VerifyDomainResponse](
            path=path,
            params=cast(Dict[Any, Any], params) if params else {},
            verb="post",
        ).perform_with_content()
        return resp

    @classmethod
    async def get_connect_link_async(cls, domain_id: str) -> GetConnectLinkResponse:
        """
        Retrieve the Domain Connect links that set up a domain's DNS records
        at its DNS provider (async).
        see more: https://resend.com/docs/api-reference/domains/get-domain-connect-link

        Args:
            domain_id (str): The domain ID

        Returns:
            GetConnectLinkResponse: Whether the DNS provider is supported and,
                when it is, the provider name and its links
        """
        path = f"/domains/{domain_id}/connect-link"
        resp = await AsyncRequest[Domains.GetConnectLinkResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp
