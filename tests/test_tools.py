from backend.tools import extract_job_details, draft_email

# Test extraction
details = extract_job_details("""
We are hiring a Senior Java Developer at TechCorp in Sunrise, FL.
Strong Spring Boot and Kafka experience required.
Relocation assistance available.
Send your resume to careers@techcorp.com
""")
print("Extracted:", details)

# Test drafting
body = draft_email(
    role=details["role"],
    company=details["company"],
    relocation=details["relocation"]
)
print("\nDraft:\n", body)
