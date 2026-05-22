# 🚀 Deployment Guide

Complete deployment guide for Plant Disease Detection System.

---

## 1. Local Development Setup

### Requirements
- Python 3.9+
- pip or conda
- ~2GB disk space

### Installation

```bash
# Clone/navigate to project
cd project.hema

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate
# OR (Linux/Mac)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create logs directory
mkdir logs
```

### Run Locally

```bash
# Development mode
python app.py

# Or production mode
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Open: http://localhost:5000

---

## 2. Docker Deployment

### Prerequisites
- Docker installed
- Docker Compose (optional but recommended)

### Single Container

```bash
# Build image
docker build -t plant-disease-detection .

# Run container
docker run -d \
  --name plant-disease \
  -p 5000:5000 \
  -v $(pwd)/static/uploads:/app/static/uploads \
  -v $(pwd)/logs:/app/logs \
  plant-disease-detection

# View logs
docker logs -f plant-disease

# Stop container
docker stop plant-disease
docker rm plant-disease
```

### Docker Compose (Recommended)

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f plant-disease-api

# Scale services
docker-compose up -d --scale plant-disease-api=3

# Stop services
docker-compose down

# Clean up (including volumes)
docker-compose down -v
```

### Docker Environment Variables

Create `.env` file:
```
FLASK_DEBUG=False
LOG_LEVEL=INFO
PORT=5000
```

Run with env file:
```bash
docker run -d --env-file .env -p 5000:5000 plant-disease-detection
```

---

## 3. Production Deployment

### Option A: AWS EC2

```bash
# SSH into instance
ssh -i key.pem ubuntu@<instance-ip>

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Clone repo and deploy
git clone <repo-url>
cd project.hema
docker-compose up -d

# Setup reverse proxy with Nginx
sudo apt install nginx -y
# Configure nginx to forward to localhost:5000
```

### Option B: Azure App Service

```bash
# Login to Azure
az login

# Create resource group
az group create --name plant-disease-rg --location eastus

# Create App Service Plan
az appservice plan create --name plant-disease-plan \
  --resource-group plant-disease-rg --sku B1 --is-linux

# Deploy from Docker Hub
az webapp create --resource-group plant-disease-rg \
  --plan plant-disease-plan \
  --name plant-disease-app \
  --deployment-container-image-name plant-disease-detection

# Configure app settings
az webapp config appsettings set --resource-group plant-disease-rg \
  --name plant-disease-app \
  --settings WEBSITES_PORT=5000
```

### Option C: Google Cloud Run

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/plant-disease

# Deploy to Cloud Run
gcloud run deploy plant-disease \
  --image gcr.io/PROJECT_ID/plant-disease \
  --platform managed \
  --region us-central1 \
  --memory 2Gi \
  --timeout 120
```

### Option D: Heroku

```bash
# Login
heroku login

# Create app
heroku create plant-disease-detection

# Set buildpack to Docker
heroku stack:set container

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

---

## 4. Load Balancing & Scaling

### Using Nginx as Reverse Proxy

Create `/etc/nginx/sites-available/plant-disease`:
```nginx
upstream plant_disease_backend {
    server localhost:5001;
    server localhost:5002;
    server localhost:5003;
}

server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://plant_disease_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /app/static;
        expires 30d;
    }
}
```

### With Docker Compose (Multiple Instances)

```yaml
services:
  plant-disease-api:
    build: .
    deploy:
      replicas: 3
    ports:
      - "5001-5003:5000"
    environment:
      - FLASK_DEBUG=False
    volumes:
      - ./static/uploads:/app/static/uploads
      - ./logs:/app/logs

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - plant-disease-api
```

---

## 5. Monitoring & Logging

### Application Logs

View logs:
```bash
tail -f logs/app.log

# Filter by level
grep ERROR logs/app.log
grep WARNING logs/app.log
```

### Health Checks

```bash
# Manual health check
curl http://localhost:5000/health

# Continuous monitoring
watch -n 5 'curl -s http://localhost:5000/health | jq'
```

### Docker Monitoring

```bash
# Resource usage
docker stats plant-disease

# Container logs
docker logs --follow plant-disease

# Inspect container
docker inspect plant-disease
```

---

## 6. SSL/HTTPS Setup

### Using Let's Encrypt (Nginx)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d your-domain.com

# Auto-renewal
sudo systemctl enable certbot.timer
```

### Update Nginx Config

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    # Rest of config...
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}
```

---

## 7. Backup & Recovery

### Backup Uploaded Images & Logs

```bash
# Create backup
tar -czf backup-$(date +%Y%m%d).tar.gz \
  static/uploads \
  logs/ \
  model/model.h5

# Upload to S3
aws s3 cp backup-*.tar.gz s3://your-bucket/backups/
```

### Automated Backups (Cron)

```bash
# Add to crontab (daily at 2 AM)
0 2 * * * cd /app && tar -czf /backups/backup-$(date +\%Y\%m\%d).tar.gz static/uploads logs model/model.h5
```

---

## 8. Database Integration

### SQLite (Default)

No additional setup needed. Uses `predictions.db`.

### PostgreSQL

```python
# Update config.py
DATABASE_URL = 'postgresql://user:password@localhost/plant_disease'

# Install psycopg2
pip install psycopg2-binary

# Initialize database
python -c "from app import db; db.create_all()"
```

---

## 9. Performance Optimization

### Caching

```python
# app.py
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/info')
@cache.cached(timeout=300)
def info():
    # ...
```

### Compression

```bash
# Enable gzip in nginx.conf
gzip on;
gzip_types text/plain text/css application/json;
gzip_min_length 1000;
```

### Image Optimization

- Use smaller input size (128×128 instead of 224×224)
- Batch processing for multiple images
- Async task queue (Celery) for heavy computations

---

## 10. Security Best Practices

### API Security

```python
# Rate limiting
from flask_limiter import Limiter
limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/predict', methods=['POST'])
@limiter.limit("30 per minute")
def predict():
    # ...
```

### CORS Configuration

```python
from flask_cors import CORS
CORS(app, origins=['your-domain.com'])
```

### Environment Secrets

```bash
# Use .env for sensitive data
export DATABASE_PASSWORD=$(cat .env | grep DB_PASSWORD)
```

---

## Troubleshooting

### Port Already in Use
```bash
lsof -i :5000  # Find process
kill -9 <PID>
```

### Memory Issues
```bash
# Check memory usage
free -h

# Limit Docker memory
docker run -m 2g plant-disease-detection
```

### Model Loading Fails
- Ensure `model/model.h5` exists
- Check file permissions: `chmod 644 model/model.h5`
- Verify TensorFlow version compatibility

### Slow Predictions
- Use GPU: `docker run --gpus all`
- Reduce input image size
- Use model quantization

---

## Checklist

- [ ] Code tested locally
- [ ] Docker image builds successfully
- [ ] Environment variables configured
- [ ] Logs configured and monitored
- [ ] Database backups automated
- [ ] SSL/HTTPS enabled
- [ ] Rate limiting enabled
- [ ] Health checks passing
- [ ] Reverse proxy configured
- [ ] Monitoring alerts set up

---

**For questions or issues, please open an issue on GitHub.**
