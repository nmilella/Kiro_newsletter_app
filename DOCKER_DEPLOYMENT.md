# Docker Deployment Guide

## Overview

The Weekly Newsletter System runs in a Docker container for consistent deployment and isolation. This guide covers building, running, and maintaining the containerized application.

## Prerequisites

- Docker Engine 20.10+ or Docker Desktop
- Docker Compose 2.0+
- At least 512MB available RAM
- At least 1GB available disk space

## Quick Start

### 1. Configure Environment Variables

Copy the example environment file and update with your values:

```bash
cp .env.example .env
```

Edit `.env` and set your `ENCRYPTION_KEY`:

```bash
# Generate a new encryption key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 2. Build and Start the Container

```bash
# Build and start in detached mode
docker-compose up -d

# View logs
docker-compose logs -f
```

### 3. Access the Application

Open your browser and navigate to:
```
http://localhost:8501
```

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ENCRYPTION_KEY` | Yes | - | Fernet encryption key for SMTP passwords |
| `DATABASE_PATH` | No | `/app/data/newsletter.db` | Path to SQLite database |
| `PDF_OUTPUT_PATH` | No | `/app/pdfs` | Directory for generated PDFs |

### Volume Mounts

The container uses two volume mounts for data persistence:

- `./data:/app/data` - Database and configuration storage
- `./pdfs:/app/pdfs` - Generated newsletter PDFs

These directories are automatically created on the host when the container starts.

## Docker Commands

### Build

```bash
# Build with cache
docker-compose build

# Build without cache (recommended for production)
docker-compose build --no-cache
```

### Start/Stop

```bash
# Start container
docker-compose up -d

# Stop container
docker-compose down

# Restart container
docker-compose restart
```

### Logs

```bash
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View last 100 lines
docker-compose logs --tail=100
```

### Health Check

The container includes a health check that verifies Streamlit is running:

```bash
# Check container health status
docker ps

# View health check logs
docker inspect newsletter-system | grep -A 10 Health
```

Health check parameters:
- **Interval**: 30 seconds
- **Timeout**: 10 seconds
- **Start Period**: 40 seconds (allows time for startup)
- **Retries**: 3 attempts before marking unhealthy

### Shell Access

```bash
# Access container shell
docker exec -it newsletter-system /bin/bash

# Run Python commands
docker exec -it newsletter-system python -c "print('Hello')"
```

## Production Deployment

### Security Considerations

1. **Encryption Key**: Generate a strong encryption key and store it securely
2. **File Permissions**: Ensure volume mount directories have appropriate permissions
3. **Network**: Consider using a reverse proxy (nginx) for HTTPS
4. **Secrets**: Never commit `.env` file to version control

### Resource Limits

Add resource limits to `docker-compose.yml` for production:

```yaml
services:
  newsletter:
    # ... existing configuration ...
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M
```

### Backup Strategy

Backup the following directories regularly:

```bash
# Backup database
cp -r ./data ./backups/data-$(date +%Y%m%d)

# Backup PDFs (optional, can be regenerated)
cp -r ./pdfs ./backups/pdfs-$(date +%Y%m%d)
```

### Monitoring

Monitor container health and logs:

```bash
# Check if container is running
docker ps | grep newsletter-system

# Check resource usage
docker stats newsletter-system

# Check health status
docker inspect newsletter-system --format='{{.State.Health.Status}}'
```

## Troubleshooting

### Container Won't Start

1. Check logs: `docker-compose logs`
2. Verify environment variables in `.env`
3. Ensure ports are not in use: `netstat -an | grep 8501`
4. Check disk space: `df -h`

### Health Check Failing

1. Wait for start period (40 seconds)
2. Check Streamlit is running: `docker exec newsletter-system ps aux | grep streamlit`
3. Test health endpoint manually: `docker exec newsletter-system curl http://localhost:8501/_stcore/health`

### Permission Errors

1. Check volume mount permissions:
   ```bash
   ls -la ./data ./pdfs
   ```
2. Fix permissions if needed:
   ```bash
   chmod -R 755 ./data ./pdfs
   ```

### Database Locked

If you see "database is locked" errors:
1. Ensure only one container instance is running
2. Check for stale lock files: `ls -la ./data/*.lock`
3. Restart the container: `docker-compose restart`

## Updating the Application

### Update Code

```bash
# Stop container
docker-compose down

# Pull latest code (if using git)
git pull

# Rebuild without cache
docker-compose build --no-cache

# Start container
docker-compose up -d
```

### Update Dependencies

```bash
# Edit requirements.txt
# Then rebuild
docker-compose build --no-cache
docker-compose up -d
```

## Maintenance

### Clean Up

```bash
# Remove stopped containers
docker-compose down

# Remove images
docker rmi newsletter-system

# Remove volumes (WARNING: deletes data)
docker-compose down -v

# Clean up Docker system
docker system prune -a
```

### Database Maintenance

```bash
# Vacuum database to reclaim space
docker exec newsletter-system python -c "
import sqlite3
conn = sqlite3.connect('/app/data/newsletter.db')
conn.execute('VACUUM')
conn.close()
"
```

## Development vs Production

### Development

```bash
# Use docker-compose for development
docker-compose up

# Enable hot reload by mounting source code
# Add to docker-compose.yml:
volumes:
  - ./app:/app/app
  - ./pages:/app/pages
```

### Production

```bash
# Use detached mode
docker-compose up -d

# Enable restart policy
# Already configured: restart: unless-stopped

# Monitor logs
docker-compose logs -f
```

## Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Verify configuration: `docker-compose config`
3. Check health: `docker ps`
4. Review this guide for troubleshooting steps
