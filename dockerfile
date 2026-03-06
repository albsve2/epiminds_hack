FROM python:3.11-slim

WORKDIR /app

# Install Node.js and npm for the frontend dev server.
RUN apt-get update \
	&& apt-get install -y --no-install-recommends nodejs npm \
	&& rm -rf /var/lib/apt/lists/*

# Install backend dependencies.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Install frontend dependencies.
COPY frontend/package*.json ./frontend/
RUN cd frontend && npm install

# Copy the rest of the source code.
COPY . .

EXPOSE 8000
EXPOSE 5173

# Run API and frontend dev server in one container.
CMD ["sh", "-c", "uvicorn api:app --host 0.0.0.0 --port 8000 & cd frontend && npm run dev -- --host 0.0.0.0 --port 5173"]
