from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from rq.job import Job
from rq.exceptions import NoSuchJobError 

from client import queue, redis_conn
from jobs import process_chat_job

app = FastAPI(title="Vylex Chat API")


class ChatRequest(BaseModel):
    user_id: str
    user_query: str


# ----------------------------
# CREATE JOB (returns job_id)
# ----------------------------
@app.post("/job-id")
def chat_with_memory(payload: ChatRequest):
    try:
        job = queue.enqueue(
            process_chat_job,
            payload.user_id,
            payload.user_query,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to enqueue chat job: {str(e)}",
        )

    return {
        "status": "queued",
        "job_id": job.id,
    }


# ----------------------------
# FETCH RESULT
# ----------------------------
@app.get("/result/{job_id}")
def get_job_result(job_id: str):
    try:
        job = Job.fetch(job_id, connection=redis_conn)
    except NoSuchJobError:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.is_finished:
        return {
            "status": "finished",
            "result": job.result,
        }

    if job.is_failed:
        return {
            "status": "failed",
            "error": job.exc_info,
        }

    return {
        "status": job.get_status(),
    }
