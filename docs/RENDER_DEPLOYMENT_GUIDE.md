# Render Deployment Guide - Task Tracker API

A complete guide to deploy the Task Tracker API on Render.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Create Render Account](#create-render-account)
4. [Deploy the Application](#deploy-the-application)
5. [Configure Environment Variables](#configure-environment-variables)
6. [Custom Domain](#custom-domain)
7. [Database Integration](#database-integration)
8. [Persistent Storage](#persistent-storage)
9. [Monitoring and Logs](#monitoring-and-logs)
10. [Auto-Deploy and CI/CD](#auto-deploy-and-cicd)
11. [Troubleshooting](#troubleshooting)

---

## Overview

Render is a unified cloud platform for hosting web applications, APIs, databases, and more with automatic SSL, global CDN, and easy scaling.

### Why Render?

| Feature | Details |
|---------|---------|
| **Free Tier** | 750 hours/month free |
| **Auto Deploy** | Automatic deploys from Git |
| **Docker Support** | Native Dockerfile support |
| **Managed Databases** | PostgreSQL, Redis |
| **Free SSL** | Automatic HTTPS |
| **Private Networking** | Secure service communication |
| **Blueprints** | Infrastructure as code |

### Pricing

| Service Type | Free Tier | Paid (Starting) |
|--------------|-----------|-----------------|
| **Web Service** | 750 hrs/month | $7/month |
| **PostgreSQL** | 90 days free | $7/month |
| **Redis** | 25 MB free | $10/month |
| **Cron Jobs** | Limited | $1/month |

---

## Prerequisites

- GitHub or GitLab account
- Render account (free)
- Your Task Tracker API code in a Git repository

---

## Create Render Account

### Step 1: Sign Up

1. Go to [render.com](https://render.com)
2. Click **Get Started for Free**
3. Sign up with GitHub, GitLab, or email
4. Verify your email

### Step 2: Connect Git Provider

1. Go to **Account Settings**
2. Click **Git Providers**
3. Connect GitHub or GitLab
4. Authorize Render to access repositories

---

## Deploy the Application

### Option 1: Deploy with Dockerfile (Recommended)

#### Step 1: Prepare Your Repository

Ensure your repository has:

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
└── render.yaml (optional)
```

#### Step 2: Create Web Service

1. Go to [dashboard.render.com](https://dashboard.render.com)
2. Click **New** → **Web Service**
3. Connect your repository
4. Select your `task-tracker-api` repository

#### Step 3: Configure Service

| Setting | Value |
|---------|-------|
| **Name** | `task-tracker-api` |
| **Region** | Choose closest to users |
| **Branch** | `main` |
| **Runtime** | **Docker** |
| **Instance Type** | Free (or paid) |

#### Step 4: Deploy

Click **Create Web Service**

Render will:
1. Clone your repository
2. Build Docker image
3. Deploy container
4. Provide public URL

### Option 2: Deploy with render.yaml (Blueprint)

Create `render.yaml` in your repository root:

```yaml
services:
  - type: web
    name: task-tracker-api
    runtime: docker
    region: oregon
    plan: free
    branch: main
    healthCheckPath: /health
    envVars:
      - key: DATABASE_URL
        value: sqlite:///./data/tasks.db
      - key: ENVIRONMENT
        value: production
    autoDeploy: true
```

Then:
1. Go to Render dashboard
2. Click **New** → **Blueprint**
3. Connect your repository
4. Render detects `render.yaml` and creates services

### Option 3: Deploy with Native Runtime

If not using Docker, create a `requirements.txt` or let Render detect `pyproject.toml`:

#### Build Command
```bash
pip install uv && uv sync --frozen --no-dev
```

#### Start Command
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

---

## Configure Environment Variables

### Step 1: Access Environment Settings

1. Go to your service dashboard
2. Click **Environment** in left sidebar

### Step 2: Add Variables

Click **Add Environment Variable**:

| Key | Value | Description |
|-----|-------|-------------|
| `DATABASE_URL` | `sqlite:///./data/tasks.db` | Database connection |
| `ENVIRONMENT` | `production` | Environment name |
| `DEBUG` | `false` | Debug mode |
| `SECRET_KEY` | `your-secret-key` | App secret key |

### Step 3: Add Secret Files (Optional)

For sensitive configurations:
1. Click **Add Secret File**
2. Enter filename: `.env`
3. Paste contents
4. Access in app via file path

### Using Environment Groups

Share variables across services:

1. Go to **Account Settings** → **Environment Groups**
2. Create group: `production-vars`
3. Add shared variables
4. Link to services

---

## Custom Domain

### Step 1: Get Render Domain

Your service automatically gets:
```
task-tracker-api.onrender.com
```

### Step 2: Add Custom Domain

1. Go to service **Settings**
2. Scroll to **Custom Domains**
3. Click **Add Custom Domain**
4. Enter: `api.yourdomain.com`

### Step 3: Configure DNS

Add DNS records at your domain registrar:

**Option A: CNAME (Recommended)**
```
Type: CNAME
Name: api
Value: task-tracker-api.onrender.com
```

**Option B: A Records (for apex domain)**
```
Type: A
Name: @
Value: 216.24.57.1 (Render IP - check dashboard)
```

### Step 4: Verify and SSL

1. Click **Verify** in Render
2. Wait for DNS propagation (up to 48 hours)
3. SSL certificate is auto-provisioned

---

## Database Integration

### Option 1: Render PostgreSQL

#### Step 1: Create Database

1. Click **New** → **PostgreSQL**
2. Configure:

| Setting | Value |
|---------|-------|
| **Name** | `task-tracker-db` |
| **Database** | `tasktracker` |
| **User** | `taskuser` |
| **Region** | Same as web service |
| **Plan** | Free (90 days) or paid |

3. Click **Create Database**

#### Step 2: Get Connection String

1. Go to database dashboard
2. Copy **Internal Database URL** (for same-region services)
3. Or copy **External Database URL** (for external access)

Format:
```
postgres://user:password@host/database
```

#### Step 3: Connect to App

1. Go to web service **Environment**
2. Add variable:
   - Key: `DATABASE_URL`
   - Value: `(paste internal URL)`

#### Step 4: Update Application

Update `app/database.py`:

```python
import os
from sqlmodel import create_engine, SQLModel, Session

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./data/tasks.db")

# Render PostgreSQL URLs use postgres:// but SQLAlchemy needs postgresql://
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL, echo=True)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
```

### Option 2: Render Redis

1. Click **New** → **Redis**
2. Configure name and region
3. Copy connection URL
4. Add to environment variables

---

## Persistent Storage

### Understanding Render Storage

- **Free tier**: Ephemeral storage (data lost on redeploy)
- **Paid tier**: Persistent disks available

### Add Persistent Disk

1. Go to service **Disks**
2. Click **Add Disk**
3. Configure:

| Setting | Value |
|---------|-------|
| **Name** | `task-data` |
| **Mount Path** | `/app/data` |
| **Size** | 1 GB |

4. Update `DATABASE_URL`:
```
sqlite:////app/data/tasks.db
```

### Using External Storage

For production, consider:
- **Render PostgreSQL** (recommended)
- **Supabase**
- **PlanetScale**
- **AWS RDS**

---

## Monitoring and Logs

### View Logs

1. Go to service dashboard
2. Click **Logs** in left sidebar
3. View real-time logs

Filter logs:
- All logs
- Deploy logs
- Service logs

### Log Streaming (Paid)

Send logs to external services:
1. Go to **Settings** → **Log Streams**
2. Add destination:
   - Datadog
   - Papertrail
   - Logtail
   - Custom HTTP endpoint

### Metrics

View service metrics:
1. Go to **Metrics** tab
2. View:
   - CPU usage
   - Memory usage
   - Response times
   - Request count

### Health Checks

Configure health checks:
1. Go to **Settings**
2. Set **Health Check Path**: `/health`
3. Render monitors and restarts if unhealthy

---

## Auto-Deploy and CI/CD

### Automatic Deployments

By default, Render deploys on every push to your branch.

#### Configure Auto-Deploy

1. Go to **Settings**
2. Find **Auto-Deploy**
3. Toggle on/off

### Manual Deployment

1. Go to service dashboard
2. Click **Manual Deploy** → **Deploy latest commit**

### Deploy Hooks

Trigger deploys via webhook:

1. Go to **Settings** → **Deploy Hook**
2. Copy the hook URL
3. Use in CI/CD:

```bash
curl -X POST https://api.render.com/deploy/srv-xxxxx?key=xxxxx
```

### GitHub Actions Integration

Create `.github/workflows/render.yml`:

```yaml
name: Deploy to Render

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Render
        run: |
          curl -X POST "${{ secrets.RENDER_DEPLOY_HOOK }}"
```

Add `RENDER_DEPLOY_HOOK` to GitHub secrets.

### Preview Environments

Create preview environments for PRs:

1. Go to **Settings** → **PR Previews**
2. Enable **Pull Request Previews**
3. Each PR gets a unique URL

---

## Scaling

### Vertical Scaling

Upgrade instance type:

| Plan | CPU | RAM | Price |
|------|-----|-----|-------|
| Free | Shared | 512 MB | $0 |
| Starter | 0.5 | 512 MB | $7/month |
| Standard | 1 | 2 GB | $25/month |
| Pro | 2 | 4 GB | $85/month |
| Pro Plus | 4 | 8 GB | $175/month |

### Horizontal Scaling

1. Go to **Settings** → **Scaling**
2. Set **Instances**: 2-10
3. Render load balances automatically

### Auto-Scaling (Pro)

Configure auto-scaling:
1. Enable **Auto-Scaling**
2. Set min/max instances
3. Set CPU/memory thresholds

---

## Troubleshooting

### Build Fails

**Check build logs:**
1. Go to **Events** tab
2. Click on failed deploy
3. View build output

**Common issues:**

1. **Dockerfile not found:**
   ```
   Error: No Dockerfile found
   ```
   Ensure `Dockerfile` is in repository root.

2. **Build command fails:**
   ```
   Error: pip install failed
   ```
   Check `requirements.txt` or `pyproject.toml`.

3. **Memory exceeded:**
   ```
   Error: Build exceeded memory limit
   ```
   Upgrade to paid plan or optimize build.

### App Won't Start

**Check start command:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

**Port configuration:**
- Always use `$PORT` environment variable
- Render assigns dynamic port

```python
import os
port = int(os.environ.get("PORT", 8000))
```

### App Sleeps (Free Tier)

Free tier services sleep after 15 minutes of inactivity:
- First request takes 30-60 seconds
- Upgrade to paid for always-on

**Keep alive (not recommended):**
```bash
# Cron job to ping every 14 minutes
*/14 * * * * curl https://your-app.onrender.com/health
```

### Database Connection Issues

**Check connection string:**
- Use Internal URL for same-region services
- Use External URL for local development

**SSL issues:**
```python
# Add SSL mode for PostgreSQL
DATABASE_URL += "?sslmode=require"
```

### Slow Response Times

1. Check if app is sleeping (free tier)
2. Check database queries
3. Enable caching
4. Upgrade instance type

---

## Best Practices

### 1. Use Health Checks

```python
@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

Configure in `render.yaml`:
```yaml
healthCheckPath: /health
```

### 2. Handle Graceful Shutdown

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting up...")
    yield
    # Shutdown
    print("Shutting down...")

app = FastAPI(lifespan=lifespan)
```

### 3. Use Environment Variables

Never hardcode secrets:
```python
import os

SECRET_KEY = os.environ.get("SECRET_KEY")
DATABASE_URL = os.environ.get("DATABASE_URL")
```

### 4. Optimize Docker Image

```dockerfile
# Use slim base image
FROM python:3.12-slim

# Use multi-stage builds
FROM builder AS runtime

# Don't run as root
USER nonroot
```

### 5. Enable Caching

Use Redis for caching:
```python
import redis
import os

redis_client = redis.from_url(os.environ.get("REDIS_URL"))
```

---

## Complete render.yaml Example

```yaml
services:
  # Web Service
  - type: web
    name: task-tracker-api
    runtime: docker
    region: oregon
    plan: free
    branch: main
    healthCheckPath: /health
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: task-tracker-db
          property: connectionString
      - key: ENVIRONMENT
        value: production
      - key: SECRET_KEY
        generateValue: true
    autoDeploy: true

databases:
  # PostgreSQL Database
  - name: task-tracker-db
    plan: free
    region: oregon
    databaseName: tasktracker
    user: taskuser
```

---

## Quick Reference

| Action | Steps |
|--------|-------|
| Create service | Dashboard → New → Web Service |
| View logs | Service → Logs |
| Add env var | Service → Environment → Add Variable |
| Add domain | Service → Settings → Custom Domains |
| Manual deploy | Service → Manual Deploy |
| View metrics | Service → Metrics |
| Scale | Service → Settings → Instance Type |

---

## Example API URLs

After deployment:

```bash
# Health check
curl https://task-tracker-api.onrender.com/health

# Create task
curl -X POST https://task-tracker-api.onrender.com/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Render Task", "description": "Deployed on Render"}'

# List tasks
curl https://task-tracker-api.onrender.com/tasks

# Swagger docs
# Open: https://task-tracker-api.onrender.com/docs
```

---

## Deployment Checklist

- [ ] Code pushed to GitHub/GitLab
- [ ] Dockerfile configured correctly
- [ ] render.yaml created (optional)
- [ ] Repository connected to Render
- [ ] Web service created
- [ ] Environment variables set
- [ ] Health check endpoint working
- [ ] Database connected (if needed)
- [ ] Custom domain configured (optional)
- [ ] SSL certificate active
- [ ] Logs accessible
- [ ] Auto-deploy enabled

---

**Created for Task Tracker API v1.0.0**
