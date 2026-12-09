import os

import resend

if not os.environ["RESEND_API_KEY"]:
    raise EnvironmentError("RESEND_API_KEY is missing")

# replace with some existing audience id
audience_id: str = "78b8d3bc-a55a-45a3-aee6-6ec0a5e13d7e"

create_params: resend.Broadcasts.CreateParams = {
    "audience_id": audience_id,
    "from": "onboarding@resend.dev",
    "subject": "Hello, world!",
    "html": "<p>Hello, world!</p>",
    "text": "Hello, world!",
    "reply_to": ["foo@resend.dev", "bar@resend.dev"],
    "name": "Hello, world!",
}

broadcast: resend.Broadcasts.CreateResponse = resend.Broadcasts.create(create_params)
print("Created broadcast with ID: {}".format(broadcast["id"]))
print(broadcast)

update_params: resend.Broadcasts.UpdateParams = {
    "broadcast_id": broadcast["id"],
    "html": "<p>Hello, world! Updated</p>",
    "text": "Hello, world! Updated",
    "name": "Hello, world! Updated",
}

updated_broadcast: resend.Broadcasts.UpdateResponse = resend.Broadcasts.update(
    update_params
)
print("Updated broadcast!")
print(updated_broadcast)

duplicated: resend.Broadcasts.DuplicateResponse = resend.Broadcasts.duplicate(
    id=broadcast["id"]
)
print("Duplicated broadcast with ID: {}".format(duplicated["id"]))
print(duplicated)
resend.Broadcasts.remove(id=duplicated["id"])
print("Removed the duplicate!")

send_params: resend.Broadcasts.SendParams = {
    "broadcast_id": broadcast["id"],
}
sent: resend.Broadcasts.SendResponse = resend.Broadcasts.send(send_params)
print("Sent broadcast !\n")
print(sent)

retrieved: resend.Broadcast = resend.Broadcasts.get(id=broadcast["id"])
print("retrieved broadcast !\n")
print(retrieved)

recipients_params: resend.Broadcasts.RecipientsParams = {
    "type": "delivered",
}
recipients: resend.Broadcasts.RecipientsResponse = resend.Broadcasts.recipients(
    broadcast["id"], recipients_params
)
print("Broadcast recipients !\n")
print(f"Found {len(recipients['data'])} recipients")
print(f"Has more recipients: {recipients['has_more']}")

if retrieved["status"] == "draft":
    removed: resend.Broadcasts.RemoveResponse = resend.Broadcasts.remove(
        id=broadcast["id"]
    )
    print("Removed broadcast !\n")
    print(removed)
    print("\n")
else:
    print("Broadcast is not in draft status, cannot remove it.\n")

list_response: resend.Broadcasts.ListResponse = resend.Broadcasts.list({"limit": 10})
print("List of broadcasts !\n")
print(f"Found {len(list_response['data'])} broadcasts")
print(f"Has more broadcasts: {list_response['has_more']}")

print("\n--- Using pagination parameters ---")
if list_response["data"]:
    paginated_params: resend.Broadcasts.ListParams = {
        "limit": 3,
        "after": list_response["data"][0]["id"],
    }
    paginated_broadcasts: resend.Broadcasts.ListResponse = resend.Broadcasts.list(
        params=paginated_params
    )
    print(f"Retrieved {len(paginated_broadcasts['data'])} broadcasts with pagination")
    print(f"Has more broadcasts: {paginated_broadcasts['has_more']}")
else:
    print("No broadcasts available for pagination example")

print("\n--- Iterating every broadcast with list_all ---")
for listed_broadcast in resend.Broadcasts.list_all():
    print(listed_broadcast["id"])

print("\n--- Clicked links ---")
clicked_links: resend.Broadcasts.ListClickedLinksResponse = (
    resend.Broadcasts.clicked_links(id=broadcast["id"])
)
print(f"Found {len(clicked_links['data'])} clicked links")
print(f"Has more clicked links: {clicked_links['has_more']}")
for link in clicked_links["data"]:
    print(f"{link['url']}: {link['clicks']} clicks, {link['unique_clicks']} unique")
