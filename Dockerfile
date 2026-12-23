# Small Python base image with only the runtime we need
FROM python:3.11-slim

WORKDIR /app

# Copy requirements first so Docker can cache the pip install layer
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY app/ .

# The app listens on port 8000 inside the container
EXPOSE 8000

# Start the FastAPI app with uvicorn, reachable from outside the container
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
