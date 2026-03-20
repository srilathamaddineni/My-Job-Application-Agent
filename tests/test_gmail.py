from backend.gmail_client import GmailClient

client = GmailClient()
result = client.send(
    to="srilathamaddineni78@gmail.com",
    subject="Agent test",
    body="Gmail client is working."
)
print(result)
