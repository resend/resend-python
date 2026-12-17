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
        "api_keys.recently_used"
    )
    print(f"{one['title']}: {one['description']}")

    recheck: resend.SecurityChecks.RecheckResponse = (
        await resend.SecurityChecks.recheck_async()
    )
    print(f"Recheck requested: {recheck['object']}")


if __name__ == "__main__":
    asyncio.run(main())
