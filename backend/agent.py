import anthropic
from .config import ANTHROPIC_API_KEY, MODEL, MAX_ITERATIONS
from .tools import TOOL_SCHEMAS, TOOL_MAP

SYSTEM_PROMPT = """You are a job application agent for Srilatha Maddineni,
a Java/Spring Boot Software Engineer.

When given a LinkedIn job post, you must always follow these steps in order:
1. Call extract_job_details to parse the post
2. Call draft_email using the extracted details
3. If a valid contact email was found → call send_email
   If no contact email was found → call save_draft instead

Never skip steps. Never ask the user questions. Make all decisions autonomously.
After the final tool call, respond with a brief plain text summary of what you did."""


class JobApplicationAgent:

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.conversation_history = []

    def run(self, linkedin_post: str, hiring_manager: str = ""):
        print("\n── Agent starting ──────────────────────────")

        self.conversation_history.append({
            "role": "user",
            "content": (
               f"Here is the LinkedIn job post. Please apply for this job:\n\n"
               f"Post:\n{linkedin_post}\n\n"
               f"Additional context — Hiring manager name: "
               f"{hiring_manager if hiring_manager else 'not provided'}."
               f"Use this name only when drafting the email greeting, "
               f"do not include it in the job details extraction."
            )
        })

        for iteration in range(MAX_ITERATIONS):
            print(f"\n[Iteration {iteration + 1}]")

            response = self.client.messages.create(
                model=MODEL,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=TOOL_SCHEMAS,
                messages=self.conversation_history
            )

            print(f"Stop reason: {response.stop_reason}")

            if response.stop_reason == "tool_use":

                self.conversation_history.append({
                    "role": "assistant",
                    "content": response.content
                })

                tool_results = []

                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_args = block.input

                        print(f"Tool called: {tool_name}")
                        print(f"Arguments:   {tool_args}")

                        tool_fn = TOOL_MAP.get(tool_name)
                        if tool_fn:
                            try:
                                result = tool_fn(**tool_args)
                            except Exception as e:
                                result = {"error": str(e)}
                                print(f"Tool error: {e}")
                        else:
                            result = {"error": f"Unknown tool: {tool_name}"}

                        print(f"Result:      {result}")

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": str(result)
                        })

                self.conversation_history.append({
                    "role": "user",
                    "content": tool_results
                })

            if response.stop_reason == "end_turn":
                final_message = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        final_message += block.text

                print("\n── Agent complete ──────────────────────────")
                print(f"\n{final_message}")
                return final_message

        print(f"\n── Agent stopped: hit MAX_ITERATIONS ({MAX_ITERATIONS}) ──")
        return "Agent did not complete within the iteration limit."
