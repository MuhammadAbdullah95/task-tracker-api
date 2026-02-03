# Oracle Cloud Infrastructure (OCI) Deployment Guide - Task Tracker API

A complete guide to deploy the Task Tracker API on Oracle Cloud Infrastructure.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Create Oracle Cloud Account](#create-oracle-cloud-account)
4. [Set Up Compartment](#set-up-compartment)
5. [Create Virtual Cloud Network (VCN)](#create-virtual-cloud-network-vcn)
6. [Launch Compute Instance](#launch-compute-instance)
7. [Configure Security Lists](#configure-security-lists)
8. [Connect to Instance](#connect-to-instance)
9. [Install Docker](#install-docker)
10. [Deploy the Application](#deploy-the-application)
11. [Configure Nginx Reverse Proxy](#configure-nginx-reverse-proxy)
12. [Set Up SSL with Let's Encrypt](#set-up-ssl-with-lets-encrypt)
13. [Oracle Container Registry (OCIR)](#oracle-container-registry-ocir)
14. [Oracle Autonomous Database (Optional)](#oracle-autonomous-database-optional)
15. [Load Balancer (Optional)](#load-balancer-optional)
16. [Monitoring and Logging](#monitoring-and-logging)
17. [Troubleshooting](#troubleshooting)

---

## Overview

Oracle Cloud Infrastructure (OCI) offers a generous **Always Free** tier that never expires, making it excellent for hosting applications long-term.

### Why Oracle Cloud?

| Feature | Details |
|---------|---------|
| **Always Free** | Never expires (unlike AWS/GCP 12-month free tier) |
| **Free Compute** | 2 AMD VMs or 4 ARM VMs |
| **Free Storage** | 200 GB block storage |
| **Free Database** | 2 Autonomous Databases (20 GB each) |
| **Free Load Balancer** | 1 flexible load balancer |
| **Free Bandwidth** | 10 TB/month outbound |

### Always Free Resources

| Resource | Free Allocation |
|----------|-----------------|
| **AMD Compute** | 2 VMs (1/8 OCPU, 1 GB RAM each) |
| **ARM Compute** | 4 VMs (24 GB RAM, 4 OCPUs total) |
| **Block Storage** | 200 GB total |
| **Object Storage** | 10 GB |
| **Autonomous Database** | 2 databases, 20 GB each |
| **Load Balancer** | 1 flexible (10 Mbps) |
| **Outbound Data** | 10 TB/month |

---

## Prerequisites

- Valid email address
- Credit/debit card (for verification only, won't be charged)
- Phone number for verification
- SSH client installed

---

## Create Oracle Cloud Account

### Step 1: Sign Up

1. Go to [oracle.com/cloud/free](https://www.oracle.com/cloud/free/)
2. Click **Start for free**
3. Fill in account information:
   - Country
   - Name
   - Email address
   - Password

### Step 2: Verify Email

1. Check your email for verification link
2. Click the link to verify

### Step 3: Account Details

1. Enter address information
2. Select **Home Region** (cannot be changed later!)
   - Choose closest to your users
   - Popular: `us-ashburn-1`, `us-phoenix-1`, `eu-frankfurt-1`

### Step 4: Payment Verification

1. Enter credit/debit card details
2. Oracle charges $1 (refunded) for verification
3. You won't be charged for Always Free resources

### Step 5: Complete Registration

1. Wait for account provisioning (few minutes)
2. You'll receive confirmation email
3. Log in to [cloud.oracle.com](https://cloud.oracle.com)

---

## Set Up Compartment

Compartments help organize resources.

### Step 1: Navigate to Compartments

1. Open **Navigation Menu** (☰)
2. Go to **Identity & Security** → **Compartments**

### Step 2: Create Compartment

1. Click **Create Compartment**
2. Fill in:
   - **Name**: `task-tracker-compartment`
   - **Description**: `Compartment for Task Tracker API`
   - **Parent Compartment**: Root compartment
3. Click **Create Compartment**

---

## Create Virtual Cloud Network (VCN)

### Option 1: VCN Wizard (Recommended)

#### Step 1: Navigate to VCN

1. Open **Navigation Menu** (☰)
2. Go to **Networking** → **Virtual Cloud Networks**

#### Step 2: Start VCN Wizard

1. Select your compartment
2. Click **Start VCN Wizard**
3. Select **Create VCN with Internet Connectivity**
4. Click **Start VCN Wizard**

#### Step 3: Configure VCN

| Setting | Value |
|---------|-------|
| **VCN Name** | `task-tracker-vcn` |
| **Compartment** | `task-tracker-compartment` |
| **VCN CIDR Block** | `10.0.0.0/16` |
| **Public Subnet CIDR** | `10.0.0.0/24` |
| **Private Subnet CIDR** | `10.0.1.0/24` |

#### Step 4: Create

1. Click **Next**
2. Review configuration
3. Click **Create**
4. Wait for creation to complete

### Option 2: Manual VCN Creation

For more control, create VCN manually:

1. Click **Create VCN**
2. Configure VCN settings
3. Create Internet Gateway
4. Create Route Tables
5. Create Security Lists
6. Create Subnets

---

## Launch Compute Instance

### Step 1: Navigate to Compute

1. Open **Navigation Menu** (☰)
2. Go to **Compute** → **Instances**

### Step 2: Create Instance

1. Click **Create Instance**

### Step 3: Configure Instance

#### Name and Compartment
```
Name: task-tracker-server
Compartment: task-tracker-compartment
```

#### Placement
```
Availability Domain: AD-1 (or any available)
Fault Domain: Let Oracle choose
```

#### Image and Shape

**For Always Free AMD:**
```
Image: Oracle Linux 8 (or Ubuntu 22.04)
Shape: VM.Standard.E2.1.Micro
  - 1/8 OCPU
  - 1 GB Memory
  - Always Free eligible
```

**For Always Free ARM (Recommended - More Powerful):**
```
Image: Oracle Linux 8 (ARM) or Ubuntu 22.04 (ARM)
Shape: VM.Standard.A1.Flex
  - OCPUs: 1-4 (choose based on need)
  - Memory: 6-24 GB
  - Always Free: Up to 4 OCPUs and 24 GB total
```

Click **Change Shape** → **Ampere** → Select ARM shape

#### Networking
```
VCN: task-tracker-vcn
Subnet: Public Subnet
Public IPv4 Address: Assign a public IPv4 address
```

#### SSH Keys

**Option A: Generate Key Pair**
1. Select **Generate a key pair for me**
2. Click **Save Private Key**
3. Save as `task-tracker-key.pem`

**Option B: Upload Public Key**
1. Select **Upload public key files**
2. Upload your `id_rsa.pub` or generate new:
```bash
ssh-keygen -t rsa -b 4096 -f ~/.ssh/oracle_key
```

#### Boot Volume
```
Boot Volume Size: 50 GB (default, Always Free)
In-Transit Encryption: Enabled
```

### Step 4: Create Instance

1. Click **Create**
2. Wait for instance to be **Running** (2-5 minutes)

### Step 5: Note Instance Details

Record these details:
- **Public IP Address**: `xxx.xxx.xxx.xxx`
- **Username**: `opc` (Oracle Linux) or `ubuntu` (Ubuntu)
- **Private IP**: `10.0.0.x`

---

## Configure Security Lists

### Step 1: Navigate to Security Lists

1. Go to **Networking** → **Virtual Cloud Networks**
2. Click on `task-tracker-vcn`
3. Click on **Security Lists**
4. Click on **Default Security List**

### Step 2: Add Ingress Rules

Click **Add Ingress Rules** and add:

#### SSH Access (Already exists by default)
| Setting | Value |
|---------|-------|
| Source CIDR | `0.0.0.0/0` (or your IP for security) |
| Protocol | TCP |
| Destination Port | 22 |
| Description | SSH Access |

#### HTTP Access
| Setting | Value |
|---------|-------|
| Source CIDR | `0.0.0.0/0` |
| Protocol | TCP |
| Destination Port | 80 |
| Description | HTTP Access |

#### HTTPS Access
| Setting | Value |
|---------|-------|
| Source CIDR | `0.0.0.0/0` |
| Protocol | TCP |
| Destination Port | 443 |
| Description | HTTPS Access |

#### API Port (Optional - Direct Access)
| Setting | Value |
|---------|-------|
| Source CIDR | `0.0.0.0/0` |
| Protocol | TCP |
| Destination Port | 8000 |
| Description | API Direct Access |

### Step 3: Save Rules

Click **Add Ingress Rules** for each rule.

---

## Connect to Instance

### Linux/Mac/Git Bash

```bash
# Set key permissions
chmod 400 task-tracker-key.pem

# Connect to Oracle Linux
ssh -i task-tracker-key.pem opc@<PUBLIC_IP>

# Connect to Ubuntu
ssh -i task-tracker-key.pem ubuntu@<PUBLIC_IP>
```

### Windows (PuTTY)

1. Convert `.pem` to `.ppk` using PuTTYgen
2. Open PuTTY
3. Host: `opc@<PUBLIC_IP>`
4. Connection → SSH → Auth → Browse for `.ppk`
5. Click Open

### Windows (PowerShell/CMD)

```powershell
ssh -i task-tracker-key.pem opc@<PUBLIC_IP>
```

---

## Install Docker

### For Oracle Linux 8

```bash
# Update system
sudo dnf update -y

# Install Docker
sudo dnf install -y dnf-utils
sudo dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group
sudo usermod -aG docker opc
newgrp docker

# Verify installation
docker --version
docker info
```

### For Ubuntu

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group
sudo usermod -aG docker ubuntu
newgrp docker

# Verify installation
docker --version
```

### Configure Firewall (Oracle Linux)

Oracle Linux uses `firewalld`:

```bash
# Open required ports
sudo firewall-cmd --permanent --add-port=80/tcp
sudo firewall-cmd --permanent --add-port=443/tcp
sudo firewall-cmd --permanent --add-port=8000/tcp

# Reload firewall
sudo firewall-cmd --reload

# Verify
sudo firewall-cmd --list-all
```

### Configure Firewall (Ubuntu)

Ubuntu uses `iptables`:

```bash
# Open required ports
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 80 -j ACCEPT
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 443 -j ACCEPT
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 8000 -j ACCEPT

# Save rules
sudo netfilter-persistent save
```

---

## Deploy the Application

### Option 1: Build on Instance

#### Step 1: Install Git

```bash
# Oracle Linux
sudo dnf install -y git

# Ubuntu
sudo apt install -y git
```

#### Step 2: Clone Repository

```bash
git clone https://github.com/yourusername/task-tracker-api.git
cd task-tracker-api
```

#### Step 3: Build Docker Image

```bash
docker build -t task-tracker-api:1.0.0 .
```

#### Step 4: Run Container

```bash
# Create data directory for persistence
mkdir -p ~/task-data

# Run container
docker run -d \
  --name task-tracker \
  --restart unless-stopped \
  -p 8000:8000 \
  -v ~/task-data:/app/data \
  task-tracker-api:1.0.0

# Verify
docker ps
curl http://localhost:8000/health
```

### Option 2: Pull from Docker Hub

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

### Option 3: Pull from Oracle Container Registry (OCIR)

See [Oracle Container Registry section](#oracle-container-registry-ocir) below.

### Verify Deployment

```bash
# Check container
docker ps

# Check logs
docker logs task-tracker

# Test locally
curl http://localhost:8000/health

# Test from internet (use your public IP)
curl http://<PUBLIC_IP>:8000/health
```

---

## Configure Nginx Reverse Proxy

### Step 1: Install Nginx

```bash
# Oracle Linux
sudo dnf install -y nginx

# Ubuntu
sudo apt install -y nginx
```

### Step 2: Configure Nginx

```bash
sudo nano /etc/nginx/conf.d/task-tracker.conf
```

Add configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;  # Or use public IP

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
        proxy_connect_timeout 60;
        proxy_send_timeout 60;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
    }
}
```

### Step 3: Test and Start Nginx

```bash
# Test configuration
sudo nginx -t

# Start Nginx
sudo systemctl start nginx
sudo systemctl enable nginx

# Test
curl http://localhost/health
```

---

## Set Up SSL with Let's Encrypt

### Prerequisites

- Domain name pointing to your Oracle Cloud public IP
- Port 80 and 443 open

### Step 1: Install Certbot

```bash
# Oracle Linux
sudo dnf install -y epel-release
sudo dnf install -y certbot python3-certbot-nginx

# Ubuntu
sudo apt install -y certbot python3-certbot-nginx
```

### Step 2: Obtain Certificate

```bash
sudo certbot --nginx -d your-domain.com
```

Follow prompts:
1. Enter email
2. Agree to terms
3. Choose redirect option (recommended)

### Step 3: Verify Auto-Renewal

```bash
# Test renewal
sudo certbot renew --dry-run

# Check timer
sudo systemctl status certbot.timer
```

---

## Oracle Container Registry (OCIR)

OCIR is Oracle's private Docker registry.

### Step 1: Create Auth Token

1. Click your **Profile** icon (top right)
2. Click **User Settings**
3. Scroll to **Auth Tokens**
4. Click **Generate Token**
5. Name: `docker-login`
6. **Copy and save the token** (shown only once)

### Step 2: Get Registry Details

Registry format:
```
<region-key>.ocir.io/<namespace>/<repo-name>:<tag>
```

Find your values:
- **Region Key**: `iad` (Ashburn), `phx` (Phoenix), `fra` (Frankfurt), etc.
- **Namespace**: Go to **Tenancy Details** → Copy **Object Storage Namespace**

### Step 3: Login to OCIR

```bash
# Login command
docker login <region-key>.ocir.io

# Username format: <namespace>/<username>
# Password: Auth token from Step 1

# Example:
docker login iad.ocir.io
# Username: axaxnpcrorz5/john@email.com
# Password: <your-auth-token>
```

### Step 4: Push Image to OCIR

```bash
# Tag image
docker tag task-tracker-api:1.0.0 <region-key>.ocir.io/<namespace>/task-tracker-api:1.0.0

# Example:
docker tag task-tracker-api:1.0.0 iad.ocir.io/axaxnpcrorz5/task-tracker-api:1.0.0

# Push image
docker push iad.ocir.io/axaxnpcrorz5/task-tracker-api:1.0.0
```

### Step 5: Pull and Run on Instance

```bash
# Login to OCIR on instance
docker login iad.ocir.io

# Pull image
docker pull iad.ocir.io/axaxnpcrorz5/task-tracker-api:1.0.0

# Run container
docker run -d \
  --name task-tracker \
  --restart unless-stopped \
  -p 8000:8000 \
  iad.ocir.io/axaxnpcrorz5/task-tracker-api:1.0.0
```

---

## Oracle Autonomous Database (Optional)

Oracle offers 2 free Autonomous Databases.

### Step 1: Create Autonomous Database

1. Go to **Oracle Database** → **Autonomous Database**
2. Click **Create Autonomous Database**
3. Configure:

| Setting | Value |
|---------|-------|
| **Display Name** | `task-tracker-db` |
| **Database Name** | `tasktracker` |
| **Workload Type** | Transaction Processing |
| **Deployment Type** | Serverless |
| **Always Free** | Toggle ON |
| **OCPU Count** | 1 |
| **Storage** | 20 GB |

4. Set **Admin Password**
5. Click **Create Autonomous Database**

### Step 2: Download Wallet

1. Click on your database
2. Click **Database Connection**
3. Click **Download Wallet**
4. Set wallet password
5. Download and extract wallet zip

### Step 3: Configure Application

For Python with `oracledb`:

```python
import oracledb
import os

# Set wallet location
oracledb.init_oracle_client(
    config_dir="/path/to/wallet"
)

# Connection
connection = oracledb.connect(
    user="ADMIN",
    password=os.environ.get("DB_PASSWORD"),
    dsn="tasktracker_high"
)
```

For SQLAlchemy:

```python
# Install: pip install oracledb
DATABASE_URL = "oracle+oracledb://ADMIN:password@tasktracker_high"
```

---

## Load Balancer (Optional)

Oracle provides 1 free flexible load balancer.

### Step 1: Create Load Balancer

1. Go to **Networking** → **Load Balancers**
2. Click **Create Load Balancer**
3. Select **Load Balancer** (not Network Load Balancer)

### Step 2: Configure

| Setting | Value |
|---------|-------|
| **Name** | `task-tracker-lb` |
| **Visibility** | Public |
| **Shape** | Flexible (10 Mbps - Free) |
| **VCN** | `task-tracker-vcn` |
| **Subnet** | Public Subnet |

### Step 3: Configure Backend Set

1. **Name**: `task-tracker-backend`
2. **Policy**: Round Robin
3. **Health Check**:
   - Protocol: HTTP
   - Port: 8000
   - URL Path: `/health`

### Step 4: Add Backend

1. Click **Add Backends**
2. Select your compute instance
3. Port: `8000`

### Step 5: Configure Listener

1. **Name**: `http-listener`
2. **Protocol**: HTTP
3. **Port**: 80
4. **Backend Set**: `task-tracker-backend`

### Step 6: Create

Click **Create Load Balancer**

### Step 7: Get Load Balancer IP

After creation, note the **IP Address** of the load balancer.

---

## Monitoring and Logging

### OCI Monitoring

1. Go to **Observability & Management** → **Monitoring**
2. View metrics:
   - CPU Utilization
   - Memory Utilization
   - Network I/O
   - Disk I/O

### Create Alarms

1. Go to **Monitoring** → **Alarms**
2. Click **Create Alarm**
3. Configure:
   - **Metric**: CPU Utilization
   - **Threshold**: > 80%
   - **Notification**: Email

### OCI Logging

1. Go to **Observability & Management** → **Logging**
2. Enable logs for:
   - VCN Flow Logs
   - Load Balancer Access Logs
   - Compute Instance Logs

### Application Logs

```bash
# View Docker logs
docker logs -f task-tracker

# View Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# View system logs
sudo journalctl -u docker -f
```

### Set Up Log Rotation

```bash
# Docker log rotation
cat << EOF | sudo tee /etc/docker/daemon.json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

sudo systemctl restart docker
```

---

## Troubleshooting

### Cannot Connect via SSH

1. **Check Security List**: Port 22 must be open
2. **Check Instance State**: Must be "Running"
3. **Check Key Permissions**: `chmod 400 key.pem`
4. **Check Username**: `opc` for Oracle Linux, `ubuntu` for Ubuntu
5. **Check Public IP**: Instance must have public IP

### Cannot Access API from Internet

1. **Check Security List**: Port 8000 (or 80/443) must be open
2. **Check Firewall**:
   ```bash
   # Oracle Linux
   sudo firewall-cmd --list-all

   # Ubuntu
   sudo iptables -L -n
   ```
3. **Check Container**: `docker ps`
4. **Check Nginx**: `sudo systemctl status nginx`

### Docker Permission Denied

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Apply changes
newgrp docker

# Or logout and login again
```

### Instance Out of Memory (1 GB Free Tier)

```bash
# Check memory
free -m

# Add swap space
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Make permanent
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### Firewall Blocking Traffic (Oracle Linux)

```bash
# Check firewall status
sudo firewall-cmd --state

# List all rules
sudo firewall-cmd --list-all

# Add port
sudo firewall-cmd --permanent --add-port=8000/tcp
sudo firewall-cmd --reload
```

### Slow Performance

1. **Upgrade to ARM**: ARM instances are more powerful
2. **Add Swap**: See memory section above
3. **Optimize Docker**: Use slim images
4. **Enable Caching**: Use Redis

### Cannot Pull from OCIR

1. **Check Login**: `docker login <region>.ocir.io`
2. **Check Token**: Auth token might be expired
3. **Check Repository**: Verify namespace and repo name
4. **Check Visibility**: Make repo public or ensure correct permissions

---

## Best Practices

### 1. Use ARM Instances

ARM instances offer more resources in Always Free:
- Up to 4 OCPUs vs 1/8 OCPU (AMD)
- Up to 24 GB RAM vs 1 GB (AMD)

### 2. Enable Auto-Restart

```bash
docker run -d --restart unless-stopped ...
```

### 3. Use Persistent Storage

```bash
# Mount volume for data persistence
docker run -v ~/data:/app/data ...
```

### 4. Set Up Monitoring Alerts

Create alarms for:
- High CPU usage
- High memory usage
- Instance down

### 5. Regular Backups

```bash
# Backup data
tar -czvf backup-$(date +%Y%m%d).tar.gz ~/task-data

# Copy to Object Storage
oci os object put --bucket-name backups --file backup-*.tar.gz
```

### 6. Keep System Updated

```bash
# Oracle Linux
sudo dnf update -y

# Ubuntu
sudo apt update && sudo apt upgrade -y
```

---

## Quick Reference

| Action | Command |
|--------|---------|
| SSH to instance | `ssh -i key.pem opc@<IP>` |
| Start Docker | `sudo systemctl start docker` |
| Run container | `docker run -d --name app -p 8000:8000 image` |
| View logs | `docker logs -f app` |
| Open firewall port | `sudo firewall-cmd --permanent --add-port=8000/tcp && sudo firewall-cmd --reload` |
| Start Nginx | `sudo systemctl start nginx` |
| Get SSL cert | `sudo certbot --nginx -d domain.com` |

---

## Architecture Diagram

```
                         ┌─────────────────────────────────────────────────┐
                         │            Oracle Cloud Infrastructure          │
                         │                                                 │
     Internet            │  ┌─────────────────────────────────────────┐   │
         │               │  │              VCN (10.0.0.0/16)          │   │
         │               │  │                                         │   │
         ▼               │  │  ┌───────────────────────────────────┐  │   │
    ┌─────────┐          │  │  │    Public Subnet (10.0.0.0/24)    │  │   │
    │  Users  │          │  │  │                                   │  │   │
    └────┬────┘          │  │  │  ┌─────────────────────────────┐  │  │   │
         │               │  │  │  │     Compute Instance        │  │  │   │
         │               │  │  │  │    (ARM A1 - Always Free)   │  │  │   │
    Port 80/443          │  │  │  │                             │  │  │   │
         │               │  │  │  │  ┌───────┐    ┌──────────┐  │  │  │   │
         ▼               │  │  │  │  │ Nginx │───▶│  Docker  │  │  │  │   │
┌─────────────────┐      │  │  │  │  │ :80   │    │          │  │  │  │   │
│  Load Balancer  │──────┼──┼──┼──┼──│ :443  │    │Task API  │  │  │  │   │
│   (Optional)    │      │  │  │  │  └───────┘    │  :8000   │  │  │  │   │
└─────────────────┘      │  │  │  │               └──────────┘  │  │  │   │
                         │  │  │  └─────────────────────────────┘  │  │   │
                         │  │  └───────────────────────────────────┘  │   │
                         │  │                                         │   │
                         │  │  ┌───────────────────────────────────┐  │   │
                         │  │  │   Private Subnet (10.0.1.0/24)    │  │   │
                         │  │  │                                   │  │   │
                         │  │  │  ┌─────────────────────────────┐  │  │   │
                         │  │  │  │   Autonomous Database       │  │  │   │
                         │  │  │  │     (Always Free)           │  │  │   │
                         │  │  │  └─────────────────────────────┘  │  │   │
                         │  │  └───────────────────────────────────┘  │   │
                         │  └─────────────────────────────────────────┘   │
                         └─────────────────────────────────────────────────┘
```

---

## Cost Summary (Always Free)

| Resource | Free Allocation | Our Usage |
|----------|-----------------|-----------|
| Compute (ARM) | 4 OCPU, 24 GB RAM | 1 OCPU, 6 GB RAM |
| Block Storage | 200 GB | 50 GB |
| Object Storage | 10 GB | For backups |
| Autonomous DB | 2 × 20 GB | 1 database |
| Load Balancer | 1 × 10 Mbps | 1 LB |
| Outbound Data | 10 TB/month | Variable |

**Total Monthly Cost: $0** (within Always Free limits)

---

## Deployment Checklist

- [ ] Oracle Cloud account created
- [ ] Compartment created
- [ ] VCN with public subnet created
- [ ] Security list configured (ports 22, 80, 443, 8000)
- [ ] Compute instance launched
- [ ] SSH access verified
- [ ] Docker installed
- [ ] Firewall configured
- [ ] Application deployed
- [ ] Nginx configured (optional)
- [ ] SSL certificate obtained (optional)
- [ ] Monitoring configured
- [ ] Backups set up

---

**Created for Task Tracker API v1.0.0**
