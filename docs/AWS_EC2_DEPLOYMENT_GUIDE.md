# AWS EC2 Deployment Guide - Task Tracker API

A complete guide to deploy the Task Tracker API on AWS EC2.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [AWS Account Setup](#aws-account-setup)
3. [Launch EC2 Instance](#launch-ec2-instance)
4. [Configure Security Groups](#configure-security-groups)
5. [Connect to EC2 Instance](#connect-to-ec2-instance)
6. [Install Docker on EC2](#install-docker-on-ec2)
7. [Deploy the Application](#deploy-the-application)
8. [Configure Nginx Reverse Proxy (Optional)](#configure-nginx-reverse-proxy-optional)
9. [Set Up SSL with Let's Encrypt (Optional)](#set-up-ssl-with-lets-encrypt-optional)
10. [Monitoring and Maintenance](#monitoring-and-maintenance)
11. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before starting, ensure you have:

- An AWS account (free tier eligible)
- AWS CLI installed locally (optional but recommended)
- SSH client (Git Bash on Windows, Terminal on Mac/Linux)
- Your Docker image built and ready (`task-tracker-api:1.0.0`)

---

## AWS Account Setup

### Step 1: Create AWS Account

1. Go to [AWS Console](https://aws.amazon.com/)
2. Click "Create an AWS Account"
3. Follow the registration process
4. Add a payment method (free tier available for 12 months)

### Step 2: Create IAM User (Recommended)

1. Go to **IAM** service in AWS Console
2. Click **Users** → **Add users**
3. Set username (e.g., `admin-user`)
4. Select **AWS Management Console access**
5. Attach policy: `AdministratorAccess` (or create custom policy)
6. Save credentials securely

---

## Launch EC2 Instance

### Step 1: Navigate to EC2

1. Log in to AWS Console
2. Search for "EC2" and select it
3. Click **Launch Instance**

### Step 2: Configure Instance

#### Name and Tags
```
Name: task-tracker-api-server
```

#### Application and OS Images (AMI)
```
Amazon Linux 2023 AMI (Free tier eligible)
Architecture: 64-bit (x86)
```

#### Instance Type
```
t2.micro (Free tier eligible)
- 1 vCPU
- 1 GB Memory
```

For production, consider:
- `t3.small` (2 vCPU, 2 GB) - Small workloads
- `t3.medium` (2 vCPU, 4 GB) - Medium workloads

#### Key Pair (Login)
1. Click **Create new key pair**
2. Key pair name: `task-tracker-key`
3. Key pair type: RSA
4. Private key format: `.pem` (Linux/Mac) or `.ppk` (Windows PuTTY)
5. Click **Create key pair**
6. **Save the downloaded file securely** - you cannot download it again!

#### Network Settings
Click **Edit** and configure:

```
VPC: Default VPC
Subnet: No preference (or choose specific AZ)
Auto-assign public IP: Enable
```

#### Firewall (Security Groups)
Select **Create security group**:

```
Security group name: task-tracker-sg
Description: Security group for Task Tracker API
```

Add the following rules:

| Type | Protocol | Port Range | Source | Description |
|------|----------|------------|--------|-------------|
| SSH | TCP | 22 | My IP | SSH access |
| HTTP | TCP | 80 | 0.0.0.0/0 | HTTP access |
| HTTPS | TCP | 443 | 0.0.0.0/0 | HTTPS access |
| Custom TCP | TCP | 8000 | 0.0.0.0/0 | API access |

#### Configure Storage
```
Size: 20 GB (Free tier: up to 30 GB)
Volume type: gp3
```

### Step 3: Launch Instance

1. Review all settings
2. Click **Launch instance**
3. Wait for instance to reach "Running" state

### Step 4: Note Instance Details

Record these details:
- **Instance ID**: `i-xxxxxxxxxxxxxxxxx`
- **Public IPv4 address**: `x.x.x.x`
- **Public IPv4 DNS**: `ec2-x-x-x-x.region.compute.amazonaws.com`

---

## Configure Security Groups

If you need to modify security groups later:

1. Go to **EC2** → **Security Groups**
2. Select your security group
3. Click **Edit inbound rules**
4. Add/modify rules as needed

### Recommended Production Security Group

| Type | Port | Source | Purpose |
|------|------|--------|---------|
| SSH | 22 | Your IP only | Admin access |
| HTTP | 80 | 0.0.0.0/0 | Redirect to HTTPS |
| HTTPS | 443 | 0.0.0.0/0 | Secure API access |

---

## Connect to EC2 Instance

### Option 1: SSH from Terminal (Linux/Mac/Git Bash)

```bash
# Set correct permissions for key file
chmod 400 task-tracker-key.pem

# Connect to instance
ssh -i "task-tracker-key.pem" ec2-user@<PUBLIC_IP>

# Example:
ssh -i "task-tracker-key.pem" ec2-user@54.123.45.67
```

### Option 2: SSH from Windows (PuTTY)

1. Open PuTTYgen
2. Load your `.pem` file
3. Save as `.ppk` file
4. Open PuTTY
5. Host: `ec2-user@<PUBLIC_IP>`
6. Connection → SSH → Auth → Browse for `.ppk` file
7. Click Open

### Option 3: EC2 Instance Connect (Browser)

1. Select your instance in EC2 console
2. Click **Connect**
3. Choose **EC2 Instance Connect**
4. Click **Connect**

---

## Install Docker on EC2

Once connected to your EC2 instance, run these commands:

### Step 1: Update System

```bash
sudo yum update -y
```

### Step 2: Install Docker

```bash
# Install Docker
sudo yum install -y docker

# Start Docker service
sudo systemctl start docker

# Enable Docker to start on boot
sudo systemctl enable docker

# Add ec2-user to docker group (avoids using sudo)
sudo usermod -aG docker ec2-user

# Apply group changes (or logout and login again)
newgrp docker

# Verify installation
docker --version
docker info
```

### Step 3: Install Docker Compose (Optional)

```bash
# Download Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Apply executable permissions
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker-compose --version
```

---

## Deploy the Application

### Option 1: Build on EC2 (Recommended for Small Projects)

#### Step 1: Install Git

```bash
sudo yum install -y git
```

#### Step 2: Clone Repository

```bash
# Clone your repository
git clone https://github.com/yourusername/task-tracker-api.git
cd task-tracker-api
```

#### Step 3: Build Docker Image

```bash
docker build -t task-tracker-api:1.0.0 .
```

#### Step 4: Run Container

```bash
# Run container
docker run -d \
  --name task-tracker \
  --restart unless-stopped \
  -p 8000:8000 \
  -v task-data:/app/data \
  task-tracker-api:1.0.0

# Verify container is running
docker ps
```

### Option 2: Push to Docker Hub and Pull on EC2

#### On Local Machine:

```bash
# Login to Docker Hub
docker login

# Tag image
docker tag task-tracker-api:1.0.0 yourusername/task-tracker-api:1.0.0

# Push to Docker Hub
docker push yourusername/task-tracker-api:1.0.0
```

#### On EC2:

```bash
# Pull image
docker pull yourusername/task-tracker-api:1.0.0

# Run container
docker run -d \
  --name task-tracker \
  --restart unless-stopped \
  -p 8000:8000 \
  yourusername/task-tracker-api:1.0.0
```

### Option 3: Use AWS ECR (Elastic Container Registry)

#### Step 1: Create ECR Repository

```bash
# Install AWS CLI on EC2
sudo yum install -y aws-cli

# Configure AWS CLI (enter your credentials)
aws configure

# Create ECR repository
aws ecr create-repository --repository-name task-tracker-api --region us-east-1
```

#### Step 2: Push Image to ECR (From Local Machine)

```bash
# Get login command
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com

# Tag image
docker tag task-tracker-api:1.0.0 <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/task-tracker-api:1.0.0

# Push image
docker push <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/task-tracker-api:1.0.0
```

#### Step 3: Pull and Run on EC2

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com

# Pull image
docker pull <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/task-tracker-api:1.0.0

# Run container
docker run -d \
  --name task-tracker \
  --restart unless-stopped \
  -p 8000:8000 \
  <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/task-tracker-api:1.0.0
```

### Verify Deployment

```bash
# Check container status
docker ps

# Check logs
docker logs task-tracker

# Test API
curl http://localhost:8000/health

# Test from your local machine (replace with your EC2 public IP)
curl http://<EC2_PUBLIC_IP>:8000/health
```

---

## Configure Nginx Reverse Proxy (Optional)

Using Nginx provides better security and performance.

### Step 1: Install Nginx

```bash
sudo yum install -y nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

### Step 2: Configure Nginx

```bash
sudo nano /etc/nginx/conf.d/task-tracker.conf
```

Add this configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;  # Or use EC2 public IP

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 86400;
    }
}
```

### Step 3: Test and Restart Nginx

```bash
# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx

# Test access via port 80
curl http://localhost/health
```

---

## Set Up SSL with Let's Encrypt (Optional)

### Prerequisites
- A domain name pointing to your EC2 public IP
- Port 80 and 443 open in security group

### Step 1: Install Certbot

```bash
# Install EPEL repository
sudo yum install -y epel-release

# Install Certbot
sudo yum install -y certbot python3-certbot-nginx
```

### Step 2: Obtain SSL Certificate

```bash
sudo certbot --nginx -d your-domain.com
```

Follow the prompts:
1. Enter email address
2. Agree to terms
3. Choose whether to redirect HTTP to HTTPS (recommended)

### Step 3: Auto-Renewal

Certbot automatically adds a cron job. Verify with:

```bash
sudo certbot renew --dry-run
```

---

## Monitoring and Maintenance

### View Container Logs

```bash
# View logs
docker logs task-tracker

# Follow logs in real-time
docker logs -f task-tracker

# View last 100 lines
docker logs --tail 100 task-tracker
```

### Container Management

```bash
# Stop container
docker stop task-tracker

# Start container
docker start task-tracker

# Restart container
docker restart task-tracker

# Remove container
docker rm -f task-tracker
```

### Update Application

```bash
# Pull latest image (if using registry)
docker pull yourusername/task-tracker-api:latest

# Stop and remove old container
docker stop task-tracker
docker rm task-tracker

# Run new container
docker run -d \
  --name task-tracker \
  --restart unless-stopped \
  -p 8000:8000 \
  yourusername/task-tracker-api:latest
```

### System Monitoring

```bash
# Check disk space
df -h

# Check memory usage
free -m

# Check CPU and processes
top

# Check Docker resource usage
docker stats
```

### Set Up CloudWatch (Optional)

1. Go to **CloudWatch** in AWS Console
2. Create alarms for:
   - CPU utilization > 80%
   - Memory utilization > 80%
   - Disk space < 20%

---

## Troubleshooting

### Cannot Connect to EC2

1. **Check Security Group**: Ensure SSH (port 22) is open for your IP
2. **Check Instance State**: Must be "running"
3. **Check Key Permissions**: `chmod 400 your-key.pem`
4. **Check Username**: Use `ec2-user` for Amazon Linux

### Docker Permission Denied

```bash
# Add user to docker group
sudo usermod -aG docker ec2-user

# Logout and login again, or run:
newgrp docker
```

### Container Not Starting

```bash
# Check container logs
docker logs task-tracker

# Check if port is in use
sudo netstat -tlnp | grep 8000

# Remove and recreate container
docker rm -f task-tracker
docker run -d --name task-tracker -p 8000:8000 task-tracker-api:1.0.0
```

### API Not Accessible from Internet

1. **Check Security Group**: Port 8000 (or 80/443) must be open
2. **Check Container**: `docker ps` - container must be running
3. **Check Firewall**: `sudo iptables -L` - no blocking rules
4. **Check Nginx** (if using): `sudo systemctl status nginx`

### Out of Disk Space

```bash
# Clean up Docker
docker system prune -a

# Remove old images
docker image prune -a

# Check large files
sudo du -sh /* | sort -rh | head -10
```

---

## Cost Optimization Tips

1. **Use Reserved Instances**: Up to 72% savings for 1-3 year commitments
2. **Use Spot Instances**: Up to 90% savings for fault-tolerant workloads
3. **Right-size Instances**: Start small, scale as needed
4. **Use Auto Scaling**: Scale based on demand
5. **Monitor with Cost Explorer**: Track and optimize spending

---

## Quick Reference Commands

```bash
# SSH to EC2
ssh -i "task-tracker-key.pem" ec2-user@<PUBLIC_IP>

# Start Docker
sudo systemctl start docker

# Run container
docker run -d --name task-tracker --restart unless-stopped -p 8000:8000 task-tracker-api:1.0.0

# View logs
docker logs -f task-tracker

# Restart container
docker restart task-tracker

# Check API health
curl http://localhost:8000/health
```

---

## Architecture Diagram

```
                    ┌─────────────────────────────────────────┐
                    │              AWS Cloud                   │
                    │  ┌───────────────────────────────────┐  │
    Internet        │  │           VPC (Default)           │  │
        │           │  │  ┌─────────────────────────────┐  │  │
        │           │  │  │      Security Group         │  │  │
        ▼           │  │  │  ┌───────────────────────┐  │  │  │
   ┌────────┐       │  │  │  │     EC2 Instance      │  │  │  │
   │ Users  │───────┼──┼──┼──│  ┌─────────────────┐  │  │  │  │
   └────────┘       │  │  │  │  │     Docker      │  │  │  │  │
        │           │  │  │  │  │  ┌───────────┐  │  │  │  │  │
   Port 80/443      │  │  │  │  │  │   Nginx   │  │  │  │  │  │
        │           │  │  │  │  │  │  (Proxy)  │  │  │  │  │  │
        ▼           │  │  │  │  │  └─────┬─────┘  │  │  │  │  │
   ┌────────┐       │  │  │  │  │        │        │  │  │  │  │
   │  ALB   │       │  │  │  │  │        ▼        │  │  │  │  │
   │(Opt.)  │       │  │  │  │  │  ┌───────────┐  │  │  │  │  │
   └────────┘       │  │  │  │  │  │Task Tracker│  │  │  │  │  │
                    │  │  │  │  │  │    API     │  │  │  │  │  │
                    │  │  │  │  │  │ Port 8000  │  │  │  │  │  │
                    │  │  │  │  │  └───────────┘  │  │  │  │  │
                    │  │  │  │  └─────────────────┘  │  │  │  │
                    │  │  │  └───────────────────────┘  │  │  │
                    │  │  └─────────────────────────────┘  │  │
                    │  └───────────────────────────────────┘  │
                    └─────────────────────────────────────────┘
```

---

## Next Steps

1. **Set up CI/CD**: Automate deployments with GitHub Actions
2. **Add Database**: Use RDS for PostgreSQL/MySQL
3. **Add Caching**: Use ElastiCache for Redis
4. **Set up Load Balancer**: Use ALB for high availability
5. **Enable Auto Scaling**: Handle traffic spikes automatically

---

**Created for Task Tracker API v1.0.0**
