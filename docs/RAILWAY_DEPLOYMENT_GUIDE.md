# Railway Deployment Guide - Task Tracker API

A complete guide to deploy the Task Tracker API on Railway.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Create Railway Account](#create-railway-account)
4. [Deploy the Application](#deploy-the-application)
5. [Configure Environment Variables](#configure-environment-variables)
6. [Custom Domain](#custom-domain)
7. [Database Integration](#database-integration)
8. [Monitoring and Logs](#monitoring-and-logs)
9. [CI/CD with GitHub](#cicd-with-github)
10. [Troubleshooting](#troubleshooting)

---

## Overview

Railway is a modern deployment platform that makes it easy to deploy applications with minimal configuration.

### Why Railway?

| Feature | Details |
|---------|---------|
| **Free Tier** | $5 credit/month, 500 hours |
| **Auto Deploy** | Automatic deploys from GitHub |
| **Docker Support** | Native Dockerfile support |
| **Databases** | One-click PostgreSQL, MySQL, Redis |
| **Custom Domains** | Free SSL certificates |
| **Easy Scaling** | Vertical and horizontal scaling |

### Pricing

| Plan | Price | Resources |
|------|-------|-----------|
| **Hobby** | $5/month | 512 MB RAM, shared CPU |
| **Pro** | $20/month | 8 GB RAM, 8 vCPU |
| **Enterprise** | Custom | Custom resources |

---

## Prerequisites

- GitHub account
- Railway account (free)
- Your Task Tracker API code in a GitHub repository

---

## Create Railway Account

### Step 1: Sign Up

1. Go to [railway.app](https://railway.app)
2. Click **Login** → **Login with GitHub**
3. Authorize Railway to access your GitHub

### Step 2: Verify Account

1. Go to **Account Settings**
2. Add payment method (for hobby tier) or use free trial
3. Verify email if required

---

## Deploy the Application

### Option 1: Deploy from GitHub (Recommended)

#### Step 1: Push Code to GitHub

Ensure your repository has these files:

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

#### Step 2: Create New Project

1. Go to [railway.app/dashboard](https://railway.app/dashboard)
2. Click **New Project**
3. Select **Deploy from GitHub repo**
4. Choose your `task-tracker-api` repository
5. Click **Deploy Now**

#### Step 3: Wait for Build

Railway will:
1. Detect your Dockerfile
2. Build the Docker image
3. Deploy the container
4. Provide a public URL

### Option 2: Deploy with Railway CLI

#### Step 1: Install Railway CLI

```bash
# macOS/Linux
curl -fsSL https://railway.app/install.sh | sh

# Windows (PowerShell)
iwr https://railway.app/install.ps1 -useb | iex

# Or via npm
npm install -g @railway/cli
```

#### Step 2: Login to Railway

```bash
railway login
```

#### Step 3: Initialize Project

```bash
cd task-tracker-api

# Link to existing project or create new
railway init
```

#### Step 4: Deploy

```bash
railway up
```

### Option 3: Deploy with Docker Image

#### Step 1: Create Project

1. Go to Railway dashboard
2. Click **New Project**
3. Select **Empty Project**

#### Step 2: Add Docker Service

1. Click **New** → **Docker Image**
2. Enter your Docker Hub image: `yourusername/task-tracker-api:1.0.0`
3. Click **Deploy**

---

## Configure Environment Variables

### Step 1: Access Service Settings

1. Click on your service in Railway dashboard
2. Go to **Variables** tab

### Step 2: Add Variables

Click **New Variable** and add:

| Variable | Value | Description |
|----------|-------|-------------|
| `PORT` | `8000` | Application port |
| `DATABASE_URL` | `sqlite:///./data/tasks.db` | Database connection |
| `ENVIRONMENT` | `production` | Environment name |
| `DEBUG` | `false` | Debug mode |

### Step 3: Reference Railway Variables

Railway provides built-in variables:

```python
import os

# Railway automatically sets PORT
port = int(os.environ.get("PORT", 8000))

# Railway database URL (if using Railway PostgreSQL)
database_url = os.environ.get("DATABASE_URL")
```

### Using railway.json

Create `railway.json` in your project root:

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "Dockerfile"
  },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/health",
    "healthcheckTimeout": 30,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 3
  }
}
```

---

## Custom Domain

### Step 1: Generate Railway Domain

1. Go to your service
2. Click **Settings** tab
3. Under **Domains**, click **Generate Domain**
4. You'll get: `task-tracker-api-production.up.railway.app`

### Step 2: Add Custom Domain

1. In **Settings** → **Domains**
2. Click **Custom Domain**
3. Enter your domain: `api.yourdomain.com`
4. Add DNS records:

```
Type: CNAME
Name: api
Value: task-tracker-api-production.up.railway.app
```

### Step 3: Wait for SSL

Railway automatically provisions SSL (1-5 minutes).

---

## Database Integration

### Option 1: Railway PostgreSQL

#### Step 1: Add PostgreSQL

1. In your project, click **New**
2. Select **Database** → **PostgreSQL**
3. PostgreSQL service is created instantly

#### Step 2: Connect to Your App

1. Click on PostgreSQL service
2. Go to **Variables** tab
3. Copy `DATABASE_URL`
4. Add to your app's variables

#### Step 3: Update Application

Update `app/database.py`:

```python
import os
from sqlmodel import create_engine, SQLModel, Session

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "sqlite:///./data/tasks.db"
)

# Railway PostgreSQL URLs start with postgres://
# SQLAlchemy requires postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL, echo=True)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
```

### Option 2: Railway MySQL

1. Click **New** → **Database** → **MySQL**
2. Copy `MYSQL_URL` to your app variables

### Option 3: Railway Redis

1. Click **New** → **Database** → **Redis**
2. Use for caching or session storage

---

## Monitoring and Logs

### View Deployment Logs

1. Click on your service
2. Go to **Deployments** tab
3. Click on a deployment to see build logs

### View Runtime Logs

1. Click on your service
2. Go to **Logs** tab (or click **View Logs**)
3. View real-time application logs

### Metrics

1. Go to **Metrics** tab
2. View:
   - CPU usage
   - Memory usage
   - Network I/O

### Set Up Alerts

1. Go to **Settings** → **Alerts**
2. Configure alerts for:
   - Deployment failures
   - High resource usage
   - Service downtime

---

## CI/CD with GitHub

### Automatic Deployments

Railway automatically deploys when you push to your connected branch.

#### Configure Branch

1. Go to **Settings** → **Source**
2. Select repository and branch
3. Enable **Automatic Deployments**

### Deploy Preview (PRs)

1. Go to **Settings** → **Environments**
2. Enable **PR Deployments**
3. Each PR gets a preview environment

### GitHub Actions Integration

Create `.github/workflows/railway.yml`:

```yaml
name: Deploy to Railway

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Install Railway CLI
        run: npm install -g @railway/cli

      - name: Deploy to Railway
        run: railway up --service task-tracker-api
        env:
          RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
```

#### Get Railway Token

1. Go to **Account Settings** → **Tokens**
2. Create new token
3. Add to GitHub repository secrets as `RAILWAY_TOKEN`

---

## Scaling

### Vertical Scaling

1. Go to **Settings** → **Resources**
2. Adjust:
   - **Memory**: 512 MB - 32 GB
   - **CPU**: Shared - 8 vCPU

### Horizontal Scaling (Replicas)

1. Go to **Settings** → **Scaling**
2. Set number of replicas
3. Railway load balances automatically

### Auto-Scaling

Configure based on metrics:

```json
// railway.json
{
  "deploy": {
    "numReplicas": 2,
    "autoscaling": {
      "minReplicas": 1,
      "maxReplicas": 5,
      "targetCPU": 70
    }
  }
}
```

---

## Troubleshooting

### Build Fails

**Check Dockerfile:**
```bash
# Test locally
docker build -t test .
docker run -p 8000:8000 test
```

**Common issues:**
- Missing files
- Incorrect Python version
- Dependency conflicts

### App Crashes

**Check logs:**
1. Go to **Logs** tab
2. Look for error messages

**Common issues:**
- Missing environment variables
- Port configuration (use `$PORT`)
- Database connection errors

### Port Issues

Railway assigns a dynamic port. Always use:

```python
import os
port = int(os.environ.get("PORT", 8000))
```

In Dockerfile:
```dockerfile
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port $PORT"]
```

### Database Connection

**PostgreSQL URL format:**
```
postgres://user:password@host:port/database
```

**Fix for SQLAlchemy:**
```python
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
```

### Memory Issues

If app runs out of memory:
1. Upgrade resources in Settings
2. Optimize application
3. Add swap space

---

## Best Practices

### 1. Use Health Checks

```json
// railway.json
{
  "deploy": {
    "healthcheckPath": "/health",
    "healthcheckTimeout": 30
  }
}
```

### 2. Handle Graceful Shutdown

```python
import signal
import sys

def signal_handler(sig, frame):
    print("Shutting down gracefully...")
    sys.exit(0)

signal.signal(signal.SIGTERM, signal_handler)
```

### 3. Use Environment-Specific Configs

```python
import os

ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")

if ENVIRONMENT == "production":
    DEBUG = False
    LOG_LEVEL = "INFO"
else:
    DEBUG = True
    LOG_LEVEL = "DEBUG"
```

### 4. Secure Sensitive Data

Never commit secrets. Use Railway variables for:
- API keys
- Database credentials
- Secret keys

---

## Quick Reference

| Action | Command/Steps |
|--------|---------------|
| Install CLI | `npm install -g @railway/cli` |
| Login | `railway login` |
| Init project | `railway init` |
| Deploy | `railway up` |
| View logs | `railway logs` |
| Open dashboard | `railway open` |
| Add variable | `railway variables set KEY=VALUE` |
| Connect to DB | `railway connect` |

---

## Complete Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Dockerfile configured correctly
- [ ] railway.json created (optional)
- [ ] Environment variables set
- [ ] Domain configured
- [ ] Health check endpoint working
- [ ] Database connected (if needed)
- [ ] Logs accessible
- [ ] SSL certificate active

---

## Example API URLs

After deployment:

```bash
# Health check
curl https://task-tracker-api-production.up.railway.app/health

# Create task
curl -X POST https://task-tracker-api-production.up.railway.app/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Railway Task", "description": "Deployed on Railway"}'

# Swagger docs
# Open: https://task-tracker-api-production.up.railway.app/docs
```

---

**Created for Task Tracker API v1.0.0**
