# Load Balancer Project

A small system that shows how a load balancer distributes requests across
multiple replicas of a service.

## What it builds

- Two endpoints: `/orders` and `/payments`.
- Each endpoint is served by a group of **3 replicas** (3 identical containers).
- An **Nginx load balancer** in front routes requests by path and spreads them
  across the replicas using round robin.

```
                        ┌──────────────┐
                        │  You / curl  │
                        └──────┬───────┘
                               │  http://localhost:8080
                        ┌──────▼───────┐
                        │    Nginx     │   load balancer
                        │ /orders      │──────────────┐
                        │ /payments    │──────┐       │
                        └──────────────┘      │       │
                   ┌──────────────┐  ┌────────▼──┐  ┌─▼─────────┐
       payments →  │ payments x3  │  │ orders #1 │  │ orders #2 │ ... x3
                   └──────────────┘  └───────────┘  └───────────┘
```

## Requirements

- Docker and Docker Compose installed.

## How to run

```bash
# 1. Build the images and start everything (3 replicas per service)
docker compose up --build -d

# If your Compose version ignores "deploy.replicas", use this instead:
# docker compose up --build -d --scale orders=3 --scale payments=3

# 2. Check that it is running
docker compose ps
```

## How to test

Send several requests and watch the `instance` value change. A different
instance each time means the load balancer is rotating across the 3 replicas.

```bash
# Orders endpoint
for i in 1 2 3 4 5 6; do curl -s http://localhost:8080/orders; echo; done

# Payments endpoint
for i in 1 2 3 4 5 6; do curl -s http://localhost:8080/payments; echo; done

# Load balancer's own health
curl http://localhost:8080/health
```

Example output (the instance id changes as requests are balanced):

```
{"service":"orders","instance":"lb-project-orders-1","message":"Order received"}
{"service":"orders","instance":"lb-project-orders-2","message":"Order received"}
{"service":"orders","instance":"lb-project-orders-3","message":"Order received"}
```

## How to stop

```bash
docker compose down
```

## Files

- `app/main.py` — FastAPI service with `/orders`, `/payments`, `/health`.
- `Dockerfile` — builds the service image.
- `docker-compose.yml` — runs 3 replicas of each service plus Nginx.
- `nginx.conf` — the load balancer: path routing and round-robin distribution.

## How the load balancing works

Nginx uses Docker's internal DNS (`127.0.0.11`) to find the replicas of each
service. Because the `proxy_pass` target is written as a variable, Nginx
re-resolves the name on every request, so Docker's DNS hands out the three
replica IPs in rotation. That rotation is the round-robin load balancing.
