import os

import resend

if not os.environ["RESEND_API_KEY"]:
    raise EnvironmentError("RESEND_API_KEY is missing")

checks: resend.SecurityChecks.ListResponse = resend.SecurityChecks.list()
for check in checks["data"]:
    print(f"{check['id']}: {check['status']} ({check['finding_count']} findings)")

one: resend.SecurityChecks.GetResponse = resend.SecurityChecks.get(
    "sdks.up_to_date"
)
print(f"{one['name']}: {one['description']}")

findings: resend.SecurityChecks.ListFindingsResponse = (
    resend.SecurityChecks.list_findings("sdks.up_to_date")
)
for finding in findings["data"]:
    print(f"{finding['object']}: {finding['name']}")

recheck: resend.SecurityChecks.RecheckResponse = resend.SecurityChecks.recheck()
print(f"Recheck requested: {recheck['object']}")
