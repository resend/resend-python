import asyncio
import os

import resend

if not os.environ["RESEND_API_KEY"]:
    raise EnvironmentError("RESEND_API_KEY is missing")

# Set up async HTTP client


async def main() -> None:
    create_params: resend.Domains.CreateParams = {
        "name": "example.com",
        "region": "us-east-1",
        "custom_return_path": "outbound",
        "tls": "enforced",
        "capabilities": {"sending": "enabled", "receiving": "enabled"},
    }
    domain: resend.Domains.CreateDomainResponse = await resend.Domains.create_async(
        params=create_params
    )
    print(domain)
    print(f"Capabilities: {domain['capabilities']}")

    retrieved: resend.Domain = await resend.Domains.get_async(domain_id=domain["id"])
    if retrieved["records"] is not None:
        for record in retrieved["records"]:
            print(record)

    update_params: resend.Domains.UpdateParams = {
        "id": domain["id"],
        "open_tracking": True,
        "click_tracking": True,
        "tls": "enforced",
    }

    updated_domain: resend.Domains.UpdateDomainResponse = (
        await resend.Domains.update_async(update_params)
    )
    print(f"Updated domain: {updated_domain['id']}")

    domains: resend.Domains.ListResponse = await resend.Domains.list_async(
        {"limit": 10}
    )
    if not domains:
        print("No domains found")
    for d in domains["data"]:
        print(d)

    connect_link: resend.Domains.GetConnectLinkResponse = (
        await resend.Domains.get_connect_link_async(domain_id=domain["id"])
    )
    if connect_link["supported"]:
        print(f"Set up DNS records at {connect_link['dns_provider']}:")
        for link in connect_link["links"]:
            print(f"{link['purpose']}: {link['url']}")
    else:
        print("The DNS provider does not support Domain Connect")

    verified_domain: resend.Domains.VerifyDomainResponse = (
        await resend.Domains.verify_async(domain_id=domain["id"])
    )
    print("Verification requested")
    print(verified_domain)

    rm_domain: resend.Domains.RemoveDomainResponse = await resend.Domains.remove_async(
        domain_id=domain["id"]
    )
    print(rm_domain)


if __name__ == "__main__":
    asyncio.run(main())
