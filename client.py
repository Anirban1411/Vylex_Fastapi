import os
from redis import Redis
from rq import Queue

redis_url = os.getenv("REDIS_URL")

if not redis_url:
    raise RuntimeError("REDIS_URL is not set")

redis_conn = Redis.from_url(redis_url)


queue = Queue(
    name="chat-jobs",
    connection=redis_conn,
    default_timeout=300
)
