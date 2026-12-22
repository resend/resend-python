import asyncio
import os

import resend

if not os.environ["RESEND_API_KEY"]:
    raise EnvironmentError("RESEND_API_KEY is missing")


async def main() -> None:
    checks: resend.SecurityChecks.ListResponse = (
        await resend.SecurityChecks.list_async()
    )
    for check in checks["data"]:
        print(f"{check['id']}: {check['status']} ({check['finding_count']} findings)")

    one: resend.SecurityChecks.GetResponse = await resend.SecurityChecks.get_async(
        "sdks.up_to_date"
    )
    print(f"{one['name']}: {one['description']}")

    findings: resend.SecurityChecks.ListFindingsResponse = (
        await resend.SecurityChecks.list_findings_async("sdks.up_to_date")
    )
    for finding in findings["data"]:
        print(f"{finding['object']}: {finding['name']}")

    recheck: resend.SecurityChecks.RecheckResponse = (
        await resend.SecurityChecks.recheck_async()
    )
    print(f"Recheck requested: {recheck['object']}")


if __name__ == "__main__":
    asyncio.run(main())
