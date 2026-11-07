# Hostinger VPS Deployment Guide — Sinha Motors

This guide explains the easiest and most secure method to deploy and host the **Sinha Motors** web platform on **Hostinger KVM VPS** using **Docker Compose** and **Caddy** (Automated HTTPS).

---

## Architecture Overview

- **Server**: Hostinger KVM VPS (Singapore location for lowest latency to Bangladesh).
- **Web Server / Reverse Proxy**: Caddy 2 (Automatic TLS/SSL certificates from Let's Encrypt, HTTP/3, Brotli/Zstd compression).
- **Application Server**: Django 5 + Gunicorn (Python 3.12).
- **Database**: PostgreSQL 16 (isolated inside private Docker bridge network).
- **Cache**: Redis 7 (isolated inside private Docker bridge network).

---

## Step 1: Set Up Hostinger VPS & Domain DNS

### 1. Purchase / Configure Hostinger VPS
1. Log in to **Hostinger hPanel**.
2. Go to **VPS** and choose **KVM 2** (or KVM 1 / KVM 4).
3. Set Server Location to **Singapore** (ensures 30-50ms ping times to Dhaka and Bangladesh).
4. For OS Selection / Template, choose:
   - **Ubuntu 24.04 64bit with Docker** (Hostinger pre-installs Docker and Docker Compose).

### 2. Configure Domain DNS
In your domain registrar (Hostinger DNS, Cloudflare, or Namecheap):
Create two **A Records** pointing to your VPS public IP address:

| Type | Name / Host | Value / Target | TTL |
|---|---|---|---|
| `A` | `@` (root) | `YOUR_HOSTINGER_VPS_IP` | Auto / 300 |
| `A` | `www` | `YOUR_HOSTINGER_VPS_IP` | Auto / 300 |

*(Wait 2–5 minutes for DNS to resolve)*.

---

## Step 2: Connect to Your VPS via SSH

Open your computer's terminal (PowerShell, Command Prompt, or Terminal) and run:
```bash
ssh root@YOUR_HOSTINGER_VPS_IP
```
Enter your VPS root password when prompted.

---

## Step 3: Clone Your Code to the Server

```bash
# 1. Update system packages
apt update && apt upgrade -y
apt install -y git ufw curl

# 2. Create web root directory
mkdir -p /var/www
cd /var/www

# 3. Clone repository
git clone <YOUR_GIT_REPO_URL> sinha-motors
cd sinha-motors
```

---

## Step 4: Configure Production Environment (`.env`)

Create the production `.env` configuration file:
```bash
nano .env
```

Paste and adjust the following values:
```ini
# Django Production Config
DJANGO_SETTINGS_MODULE=config.settings.prod
DEBUG=False
SECRET_KEY=generate_a_long_random_50_character_secret_key_here
ALLOWED_HOSTS=sinhamotors.com,www.sinhamotors.com,YOUR_HOSTINGER_VPS_IP
CSRF_TRUSTED_ORIGINS=https://sinhamotors.com,https://www.sinhamotors.com

# PostgreSQL Database (Internal Docker Network)
POSTGRES_DB=sinha
POSTGRES_USER=sinha_admin
POSTGRES_PASSWORD=use_a_strong_database_password_123!

# Domain & Automatic SSL
SITE_DOMAIN=sinhamotors.com
ACME_EMAIL=admin@sinhamotors.com

# Security Cookies & Redirects
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True

# Email (Optional SMTP for Lead Notifications)
DEFAULT_FROM_EMAIL=web@sinhamotors.com
EMAIL_URL=consolemail://
```

> **Save & Exit nano**: Press `Ctrl + O`, then hit `Enter`. Then press `Ctrl + X` to exit.

---

## Step 5: Start the Website (Single Command)

Build and start all 4 services (**Web**, **Postgres**, **Redis**, and **Caddy**):
```bash
docker compose up -d --build
```

### What happens automatically:
1. **Caddy** contacts Let's Encrypt and obtains a trusted **Free SSL Certificate (HTTPS)** for your domain with zero manual config.
2. **Postgres** and **Redis** launch in a private internal container network — **they are never exposed to public internet ports**.
3. **Web container** runs Gunicorn with 3 workers on port 8000 internally.

Check container status:
```bash
docker compose ps
```

---

## Step 6: Initialize Database & Create Admin Account

Run these commands inside the running web container:

```bash
# 1. Apply database migrations
docker compose exec web python manage.py migrate

# 2. Seed initial site settings and hero slides
docker compose exec web python manage.py seed_site
docker compose exec web python manage.py seed_hero

# 3. Create your showroom superuser login
docker compose exec web python manage.py createsuperuser
```
Follow the prompts to enter your client's administrative username, email, and password.

Now open your web browser:
- Public Website: `https://sinhamotors.com`
- Admin Dashboard: `https://sinhamotors.com/manage/`

---

## Step 7: Security Hardening (Firewall & Protection)

### 1. Enable UFW Firewall
Prevent direct attacks on internal services (Postgres, Redis, Gunicorn) by opening ONLY SSH and Web ports:
```bash
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable
```
Check status:
```bash
ufw status
```

### 2. Configure Automated Nightly Database Backups
Set up a daily cron job to dump and compress the database every night at 2:00 AM:
```bash
mkdir -p /var/backups/sinha
crontab -e
```
Add this line at the bottom:
```cron
0 2 * * * docker compose -f /var/www/sinha-motors/docker-compose.yml exec -T db pg_dump -U sinha_admin sinha | gzip > /var/backups/sinha/sinha_$(date +\%F).sql.gz
```

---

## How to Update the Site in the Future

Whenever you push new code or template updates to Git:
```bash
cd /var/www/sinha-motors
git pull
docker compose up -d --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py collectstatic --noinput
```

---

## Useful Diagnostic Commands

```bash
# View real-time web logs
docker compose logs -f web

# View Caddy SSL & access logs
docker compose logs -f caddy

# Restart all services
docker compose restart

# Test health check endpoint
curl -I http://localhost:8000/healthz
```

