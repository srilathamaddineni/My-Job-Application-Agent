"""
Jobs router — handles job application workflows.

Future routes to add here:
  GET  /api/v1/jobs/history       — list past applications
  GET  /api/v1/jobs/{id}          — get a single application record
  POST /api/v1/jobs/draft         — save draft without sending
"""

import json
import queue
import threading

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.agent import JobApplicationAgent

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])


class RunRequest(BaseModel):
    linkedin_post: str
    hiring_manager: str = ""


@router.post("/run")
def run_job_application(req: RunRequest):
    """
    Runs the job application agent and streams progress via SSE.

    SSE event types:
      progress  — agent log line
      done      — final summary (agent finished successfully)
      error     — unhandled exception from the agent
      close     — stream sentinel (always last)
    """
    message_queue: queue.Queue = queue.Queue()

    def on_progress(msg: str):
        message_queue.put(("progress", msg))

    def run_in_thread():
        try:
            agent = JobApplicationAgent()
            final = agent.run(
                req.linkedin_post,
                req.hiring_manager,
                on_progress=on_progress,
            )
            message_queue.put(("done", final))
        except Exception as e:
            message_queue.put(("error", str(e)))
        finally:
            message_queue.put(None)  # sentinel — always closes the stream

    thread = threading.Thread(target=run_in_thread, daemon=True)
    thread.start()

    def event_stream():
        while True:
            item = message_queue.get()
            if item is None:
                yield "event: close\ndata: {}\n\n"
                break
            event_type, data = item
            payload = json.dumps({"message": data})
            yield f"event: {event_type}\ndata: {payload}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # prevent Nginx from buffering SSE
        },
    )
