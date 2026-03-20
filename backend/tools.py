import anthropic
from .config import ANTHROPIC_API_KEY, RESUME_PATH
from .gmail_client import GmailClient

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
gmail = GmailClient()


# ── Tool functions ─────────────────────────────────────────────

def extract_job_details(post_text: str) -> dict:
    """
    Uses Claude to parse the LinkedIn post and extract
    structured job details.
    """
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": f"""Extract the following from this LinkedIn job post and
return ONLY a JSON object with these exact keys:
- role (job title)
- company (company name)
- email (contact email, or null if not found)
- relocation (true if relocation is mentioned, false otherwise)

Post:
{post_text}

Return only valid JSON, no explanation."""
            }
        ]
    )

    import json
    raw = message.content[0].text
    clean = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(clean)


def draft_email(role: str, company: str, relocation: bool, hiring_manager: str = "") -> str:
    print(f"[DEBUG] hiring_manager received: '{hiring_manager}'")
    """
    Uses Claude to draft a tailored application email body
    based on the role and Srilatha's experience.
    """
    relocation_line = (
        "I am also open to relocation for the right opportunity."
        if relocation else ""
    )

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=600,
        messages=[
            {
                "role": "user",
                "content": f"""Write a professional job application email for Srilatha Maddineni
applying for the {role} role at {company}.

IMPORTANT: You must start the email with exactly this greeting on its own line:
{"Dear " + hiring_manager.capitalize() + "," if hiring_manager else "Dear Hiring Team,"}

Structure the email in exactly this format:

PARAGRAPH 1 (2 sentences max):
Mention you came across the posting for the {role} position and express interest.
State you have 3+ years of experience building enterprise Java applications.

BULLET POINTS (3-4 bullets, most relevant to the role):
Pick from these based on relevance to {role}:
- Built event-driven microservices with Kafka (DLQ, consumer groups) deployed on AWS ECS
- Developed Spring Boot REST APIs at Optum serving 2.2M+ provider records with 30% performance improvement
- Implemented AWS Lambda, S3, DynamoDB integrations and GenAI pipeline using Amazon Bedrock
- Led DB2-to-Azure SQL migration and PostgreSQL query optimization achieving 25-30% improvement
- Built NASA Geoweaver open-source project: REST APIs and Angular UI for scientific workflow automation
{relocation_line}

CLOSING PARAGRAPH (2 sentences max):
Express enthusiasm to discuss further. Mention H-1B transfer availability and C2C openness.

Sign off with:
Best regards,
Srilatha Maddineni
srilatha.maddineni17@gmail.com
https://www.linkedin.com/in/srilatha-maddineni-776363169/

FORMAT RULES — you must follow these exactly:
- Return ONLY valid HTML, nothing else
- Use <p> for paragraphs
- Use <ul><li> for bullet points
- Do NOT return plain text under any circumstances
- Do NOT include <html>, <head>, <body> tags
- Do NOT add any explanation before or after the HTML

Example of correct output format:
Hi Jthakur,

I hope you're doing well.

I'm writing to express my interest in the Java Developer with ReactJS position in Mountain View, CA. I have 1.5+ years of professional experience along with a Master's in Computer Science from George Mason University, and I have hands-on experience working with Java, Spring Boot, ReactJS, and Microservices-based architectures.

In my recent projects, I have:

Built scalable backend services using Java and Spring Boot

Developed responsive front-end applications using ReactJS

Designed and deployed microservices on AWS

Worked on AI-integrated applications, including GenAI-based solutions

Although I am not currently based in Mountain View, I am fully open to relocation on my own expense. I also hold valid work authorization(H1-B) in the US.

Please find my resume attached for your review. I would welcome the opportunity to discuss how my background aligns with your requirements.

Thank you for your time and consideration.

Best regards,
Srilatha Maddineni.
<p>Closing paragraph here.</p>
<p>Best regards,<br>Srilatha Maddineni</p>"""
            }
        ]
    )

    return message.content[0].text


def send_email(to: str, subject: str, body: str) -> dict:
    """
    Sends the application email via Gmail with resume attached.
    """
    result = gmail.send(
        to=to,
        subject=subject,
        body=body,
        attachment_path=RESUME_PATH
    )
    return result


# ── Tool schemas (what the LLM sees) ──────────────────────────

TOOL_SCHEMAS = [
    {
        "name": "extract_job_details",
        "description": (
            "Extracts structured details from a LinkedIn job post — "
            "role, company, contact email, and whether relocation is mentioned. "
            "Always call this first before any other tool."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "post_text": {
                    "type": "string",
                    "description": "The full LinkedIn job post text"
                }
            },
            "required": ["post_text"]
        }
    },
    {
        "name": "draft_email",
        "description": (
            "Drafts a tailored job application email body based on the role, "
            "company, and whether relocation was mentioned. "
            "Call this after extract_job_details and before send_email."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "role": {
                    "type": "string",
                    "description": "The job title from the post"
                },
                "company": {
                    "type": "string",
                    "description": "The company name from the post"
                },
                "relocation": {
                    "type": "boolean",
                    "description": "Whether relocation was mentioned in the post"
                },
                "hiring_manager": {
                    "type": "string",
                    "description": "First name of the hiring manager if provided, empty string if not"
                },
            },
            "required": ["role", "company", "relocation"]
        }
    },
    {
        "name": "send_email",
        "description": (
            "Sends the application email from srilatha.maddineni17@gmail.com "
            "with the resume attached. Only call this after draft_email. "
            "Do not call if no contact email was found in the post."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "to": {
                    "type": "string",
                    "description": "Recipient email address"
                },
                "subject": {
                    "type": "string",
                    "description": "Email subject line"
                },
                "body": {
                    "type": "string",
                    "description": "Full email body text"
                }
            },
            "required": ["to", "subject", "body"]
        }
    }
]


# ── Dispatcher ─────────────────────────────────────────────────

TOOL_MAP = {
    "extract_job_details": extract_job_details,
    "draft_email": draft_email,
    "send_email": send_email,
}
