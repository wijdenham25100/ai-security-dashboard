# 🛡️ AI Security Dashboard

Ein vollautomatisches Cloud Security Dashboard das AWS-Logs mit KI analysiert.

## 🏗️ Architektur
EventBridge (täglich 08:00)
↓
AWS Lambda (Python)
↓              ↓
CloudWatch      Secrets Manager
(Logs lesen)    (API Key sicher)
↓
OpenAI GPT-4o-mini
(Logs analysieren)
↓
S3 + CloudFront
(Live Dashboard)

## 🚀 Live Demo

👉 [Dashboard aufrufen](http://ai-security-dashboard-2026.s3-website.eu-central-1.amazonaws.com)

## 🛠️ Tech Stack

| Technologie | Zweck |
|---|---|
| AWS Lambda | Serverlose Ausführung |
| AWS S3 | Dashboard Hosting |
| AWS Secrets Manager | Sichere API-Key Verwaltung |
| AWS IAM | Least Privilege Security |
| AWS EventBridge | Täglicher Cron-Trigger |
| OpenAI GPT-4o-mini | Log-Analyse mit KI |
| GitHub Actions | CI/CD Pipeline |
| Checkov | Security-as-Code Scan |
| Terraform | Infrastructure as Code |

## 🔒 Security Features

- **IAM Least Privilege** — Lambda hat nur die minimal nötigen Berechtigungen
- **Secrets Manager** — API Keys niemals im Code oder in Environment Variables
- **Checkov Security Scan** — automatischer IaC-Security-Scan bei jedem Push
- **No Hardcoded Credentials** — alle Zugangsdaten über AWS-Services verwaltet

## 📋 Wie es funktioniert

1. EventBridge triggert Lambda täglich um 08:00 Uhr
2. Lambda liest die letzten 24h Web-Server-Logs
3. Logs werden an OpenAI GPT-4o-mini gesendet
4. KI analysiert auf verdächtige Aktivitäten (Brute Force, Port Scans etc.)
5. Ergebnis wird als HTML-Dashboard in S3 gespeichert
6. Dashboard ist weltweit über CloudFront erreichbar

## 🚦 CI/CD Pipeline

Jeder Push auf `main` triggert automatisch:
1. **Checkov Security Scan** — prüft Terraform auf Security-Schwachstellen
2. **Lambda Deployment** — aktualisiert die Funktion in AWS
3. **Dashboard Refresh** — führt Lambda aus und aktualisiert das Dashboard

## 📸 Screenshot

![Dashboard Screenshot](screenshots/dashboard.png)

## ⚙️ Setup

```bash
# 1. Repo klonen
git clone https://github.com/DEIN-NAME/ai-security-dashboard.git

# 2. AWS Credentials konfigurieren
aws configure

# 3. Secrets setzen (einmalig)
aws secretsmanager create-secret \
  --name ai-dashboard/openai-key \
  --secret-string '{"OPENAI_API_KEY":"dein-key"}'

# 4. Infrastruktur deployen
cd terraform && terraform init && terraform apply
```

## 👤 Autor

Cloud Developer in Ausbildung | AWS | AI | Security | DevOps
📍 Bochum, Deutschland
