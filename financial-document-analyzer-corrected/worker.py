"""
Worker runner for RQ. If RQ/Redis are not installed or configured, this script
will print an informative message instead of crashing.
"""
try:
    from rq import Worker, Queue, Connection
    import redis, os
except Exception:
    Worker = None

if Worker is None:
    print("RQ or redis not available — worker.py will not start a worker.")
else:
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    listen = ['analysis']
    conn = redis.from_url(REDIS_URL)
    if __name__ == '__main__':
        with Connection(conn):
            worker = Worker(list(map(Queue, listen)))
            worker.work()
