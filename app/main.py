import os
import socket

from fastapi import FastAPI

app = FastAPI()

# Each running container has its own hostname. We return it so you can SEE
# which replica answered a request, which proves the load balancer is working.
INSTANCE = socket.gethostname()
ROLE = os.getenv("ROLE", "service")


@app.get("/health")
def health():
    # The load balancer (or you) can hit this to check the replica is alive.
    return {"status": "ok", "role": ROLE, "instance": INSTANCE}


@app.get("/orders")
def orders():
    return {"service": "orders", "instance": INSTANCE, "message": "Order received"}


@app.get("/payments")
def payments():
    return {"service": "payments", "instance": INSTANCE, "message": "Payment processed"}
