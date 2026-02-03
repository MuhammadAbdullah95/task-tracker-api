# Hugging Face Spaces Deployment Guide - Task Tracker API

A complete guide to deploy the Task Tracker API on Hugging Face Spaces using Docker.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Create Hugging Face Account](#create-hugging-face-account)
4. [Create a New Space](#create-a-new-space)
5. [Configure Docker Space](#configure-docker-space)
6. [Deploy the Application](#deploy-the-application)
7. [Environment Variables](#environment-variables)
8. [Custom Domain (Optional)](#custom-domain-optional)
9. [Monitoring and Logs](#monitoring-and-logs)
10. [Troubleshooting](#troubleshooting)

---

## Overview

Hugging Face Spaces is a platform for hosting ML demos and applications. It supports:
- **Gradio** - ML demo interfaces
- **Streamlit** - Data apps
- **Docker** - Any containerized application (perfect for APIs)

### Why Hugging Face Spaces?

| Feature | Details |
|---------|---------|
| **Free Tier** | 2 vCPU, 16GB RAM (with queue) |
| **Paid Tiers** | More resources, no queue |
| **Docker Support** | Full container support |
| **Git-based** | Deploy via git push |
| **HTTPS** | Free SSL certificates |
| **Custom Domains** | Supported on paid plans |

---

## Prerequisites

- Hugging Face account (free)
- Git installed locally
- Your Task Tracker API code ready
- Basic knowledge of Docker

---

## Create Hugging Face Account

### Step 1: Sign Up

1. Go to [huggingface.co](https://huggingface.co)
2. Click **Sign Up**
3. Enter username, email, and password
4. Verify your email

### Step 2: Create Access Token

1. Go to **Settings** → **Access Tokens**
2. Click **New token**
3. Name: `task-tracker-deploy`
4. Role: **Write**
5. Click **Generate token**
6. **Copy and save the token securely**

---

## Create a New Space

### Step 1: Navigate to Spaces

1. Go to [huggingface.co/spaces](https://huggingface.co/spaces)
2. Click **Create new Space**

### Step 2: Configure Space

Fill in the details:

| Field | Value |
|-------|-------|
| **Space name** | `task-tracker-api` |
| **License** | MIT (or your preference) |
| **SDK** | **Docker** |
| **Hardware** | CPU basic (free) or upgrade |
| **Visibility** | Public or Private |

### Step 3: Create Space

Click **Create Space**

---

## Configure Docker Space

### Required Files

Your Space needs these files:

```
task-tracker-api/
├── Dockerfile
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   └── schemas.py
├── pyproject.toml
├── uv.lock
└── README.md
```

### Step 1: Update Dockerfile for Hugging Face

Create or update `Dockerfile` with Hugging Face specific configuration:

```dockerfile
# =============================================================================
# Task Tracker API - Hugging Face Spaces Dockerfile
# =============================================================================

# -----------------------------------------------------------------------------
# Stage 1: Builder - Install dependencies
# -----------------------------------------------------------------------------
FROM python:3.12-slim AS builder

# Copy uv from official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev --no-install-project

# Copy application code
COPY app ./app

# -----------------------------------------------------------------------------
# Stage 2: Runtime - Final image
# -----------------------------------------------------------------------------
FROM python:3.12-slim AS runtime

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

# Set working directory
WORKDIR /app

# Create non-root user (Hugging Face requirement)
RUN useradd -m -u 1000 user

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy application code
COPY --from=builder /app/app ./app

# Create data directory with correct permissions
RUN mkdir -p /app/data && chown -R user:user /app

# Switch to non-root user
USER user

# Hugging Face Spaces uses port 7860 by default
EXPOSE 7860

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:7860/health')" || exit 1

# Run the application on port 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
```

### Step 2: Update FastAPI for Port 7860 (Optional)

If you want to keep the default port configurable, update `app/main.py`:

```python
import os

# At the bottom of main.py, if running directly
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)
```

### Step 3: Create README.md for Space

Create a `README.md` with Hugging Face metadata:

```markdown
---
title: Task Tracker API
emoji: 📋
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
license: mit
app_port: 7860
---

# Task Tracker API

A RESTful API for managing tasks built with FastAPI.

## Endpoints

- `GET /health` - Health check
- `GET /tasks` - List all tasks
- `POST /tasks` - Create a new task
- `GET /tasks/{id}` - Get a specific task
- `PUT /tasks/{id}` - Update a task
- `DELETE /tasks/{id}` - Delete a task

## Documentation

- Swagger UI: `/docs`
- ReDoc: `/redoc`

## Usage

```bash
# Create a task
curl -X POST https://your-username-task-tracker-api.hf.space/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "My Task", "description": "Task description"}'

# List tasks
curl https://your-username-task-tracker-api.hf.space/tasks
```
```

---

## Deploy the Application

### Option 1: Deploy via Git (Recommended)

#### Step 1: Clone the Space Repository

```bash
# Clone your Space (empty initially)
git clone https://huggingface.co/spaces/YOUR_USERNAME/task-tracker-api
cd task-tracker-api
```

#### Step 2: Copy Your Application Files

```bash
# Copy all necessary files to the Space directory
cp -r /path/to/your/task-tracker-api/* .
```

#### Step 3: Configure Git for Hugging Face

```bash
# Set up Git credentials
git config user.name "Your Name"
git config user.email "your-email@example.com"

# For authentication, use your HF token
git remote set-url origin https://YOUR_USERNAME:YOUR_HF_TOKEN@huggingface.co/spaces/YOUR_USERNAME/task-tracker-api
```

#### Step 4: Push to Deploy

```bash
# Add all files
git add .

# Commit
git commit -m "Initial deployment of Task Tracker API"

# Push to deploy
git push origin main
```

### Option 2: Deploy via Hugging Face Hub Library

#### Step 1: Install huggingface_hub

```bash
pip install huggingface_hub
```

#### Step 2: Login to Hugging Face

```bash
huggingface-cli login
# Enter your access token when prompted
```

#### Step 3: Upload Files

```python
from huggingface_hub import HfApi

api = HfApi()

# Upload entire folder
api.upload_folder(
    folder_path="./task-tracker-api",
    repo_id="YOUR_USERNAME/task-tracker-api",
    repo_type="space",
)
```

### Option 3: Deploy via Web Interface

1. Go to your Space: `https://huggingface.co/spaces/YOUR_USERNAME/task-tracker-api`
2. Click **Files** tab
3. Click **Add file** → **Upload files**
4. Upload all required files
5. Space will automatically rebuild

---

## Environment Variables

### Setting Environment Variables

1. Go to your Space settings
2. Click **Settings** tab
3. Scroll to **Repository secrets**
4. Add your variables:

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite:///./data/tasks.db` |
| `API_KEY` | Optional API key for auth | `your-secret-key` |
| `DEBUG` | Enable debug mode | `false` |

### Accessing Secrets in Code

```python
import os

database_url = os.environ.get("DATABASE_URL", "sqlite:///./data/tasks.db")
api_key = os.environ.get("API_KEY")
```

---

## Custom Domain (Optional)

Custom domains are available on paid plans.

### Step 1: Upgrade Your Space

1. Go to Space **Settings**
2. Select a paid hardware tier

### Step 2: Configure Custom Domain

1. In **Settings**, find **Custom domain**
2. Enter your domain: `api.yourdomain.com`
3. Add DNS records as instructed:

```
Type: CNAME
Name: api
Value: YOUR_USERNAME-task-tracker-api.hf.space
```

### Step 3: Wait for SSL

SSL certificates are automatically provisioned (may take a few minutes).

---

## Monitoring and Logs

### View Build Logs

1. Go to your Space
2. Click **App** tab during build
3. View real-time build logs

### View Runtime Logs

1. Go to your Space
2. Click **Logs** button (bottom right)
3. View application logs

### Check Space Status

The Space shows status indicators:
- 🟢 **Running** - App is live
- 🟡 **Building** - Docker image building
- 🔴 **Error** - Build or runtime error
- 😴 **Sleeping** - Inactive (free tier)

---

## Troubleshooting

### Build Fails

**Check Dockerfile syntax:**
```bash
# Test locally
docker build -t test-image .
```

**Common issues:**
- Missing files in COPY commands
- Incorrect Python version
- Missing dependencies in pyproject.toml

### App Not Starting

**Check port configuration:**
- Hugging Face expects port `7860`
- Ensure CMD uses correct port
- Set `app_port: 7860` in README.md metadata

**Check logs:**
1. Click **Logs** in Space
2. Look for error messages
3. Fix and push again

### App Sleeping (Free Tier)

Free tier Spaces sleep after inactivity:
- First request wakes the Space
- Takes 30-60 seconds to wake
- Upgrade to paid tier for always-on

### Permission Denied

Ensure Dockerfile:
- Creates non-root user
- Sets correct file permissions
- Uses `USER user` before CMD

```dockerfile
RUN useradd -m -u 1000 user
RUN chown -R user:user /app
USER user
```

### Database Persistence

Hugging Face Spaces have ephemeral storage. For persistent data:

1. **Use external database:**
   - Supabase (PostgreSQL)
   - PlanetScale (MySQL)
   - MongoDB Atlas

2. **Use Hugging Face Datasets:**
   ```python
   from huggingface_hub import HfApi
   # Save/load data to HF datasets
   ```

---

## Complete Example Structure

```
task-tracker-api/
├── Dockerfile
├── README.md              # With HF metadata
├── pyproject.toml
├── uv.lock
└── app/
    ├── __init__.py
    ├── main.py
    ├── models.py
    ├── database.py
    └── schemas.py
```

---

## API Access

Once deployed, your API is available at:

```
https://YOUR_USERNAME-task-tracker-api.hf.space
```

### Example Requests

```bash
# Health check
curl https://YOUR_USERNAME-task-tracker-api.hf.space/health

# Create task
curl -X POST https://YOUR_USERNAME-task-tracker-api.hf.space/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Deploy API", "description": "Deploy to Hugging Face"}'

# List tasks
curl https://YOUR_USERNAME-task-tracker-api.hf.space/tasks

# Access Swagger docs
# Open in browser: https://YOUR_USERNAME-task-tracker-api.hf.space/docs
```

---

## Quick Reference

| Action | Command/URL |
|--------|-------------|
| Clone Space | `git clone https://huggingface.co/spaces/USER/SPACE` |
| Push changes | `git push origin main` |
| View logs | Space page → Logs button |
| API URL | `https://USER-SPACE.hf.space` |
| Swagger docs | `https://USER-SPACE.hf.space/docs` |
| Settings | Space page → Settings tab |

---

## Pricing

| Tier | CPU | RAM | Storage | GPU | Price |
|------|-----|-----|---------|-----|-------|
| Free | 2 vCPU | 16 GB | 50 GB | - | $0/month |
| CPU Basic | 2 vCPU | 16 GB | 50 GB | - | $0/month |
| CPU Upgrade | 8 vCPU | 32 GB | 50 GB | - | ~$0.03/hour |
| T4 Small | 4 vCPU | 15 GB | 50 GB | T4 | ~$0.40/hour |
| A10G Small | 4 vCPU | 15 GB | 50 GB | A10G | ~$1.00/hour |

---

**Created for Task Tracker API v1.0.0**
