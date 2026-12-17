import os

import resend

if not os.environ["RESEND_API_KEY"]:
    raise EnvironmentError("RESEND_API_KEY is missing")

checks: resend.SecurityChecks.ListResponse = resend.SecurityChecks.list()
for check in checks["data"]:
    print(f"{check['id']}: {check['status']} ({check['finding_count']} findings)")

one: resend.SecurityChecks.GetResponse = resend.SecurityChecks.get(
    "api_keys.recently_used"
)
print(f"{one['title']}: {one['description']}")

recheck: resend.SecurityChecks.RecheckResponse = resend.SecurityChecks.recheck()
print(f"Recheck requested: {recheck['object']}")
