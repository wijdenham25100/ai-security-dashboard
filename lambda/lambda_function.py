import boto3
import json
import urllib.request
import urllib.error
from datetime import datetime
import random

def get_simulated_logs():
    ips = ["192.168.1.1", "10.0.0.5", "185.234.219.45", "203.0.113.42", "198.51.100.7"]
    paths = ["/", "/index.html", "/admin", "/login", "/.env", "/wp-admin", "/api/data"]
    statuses = [200, 200, 200, 200, 301, 404, 403, 500]
    
    logs = []
    for _ in range(20):
        log = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "ip": random.choice(ips),
            "method": random.choice(["GET", "POST"]),
            "path": random.choice(paths),
            "status": random.choice(statuses),
            "bytes": random.randint(100, 5000)
        }
        logs.append(f"{log['timestamp']} {log['ip']} {log['method']} {log['path']} {log['status']} {log['bytes']}b")
    
    logs.append(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} 185.234.219.45 POST /admin 403 0b")
    logs.append(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} 185.234.219.45 GET /.env 404 0b")
    logs.append(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} 185.234.219.45 GET /wp-admin 403 0b")
    
    return "\n".join(logs)

def analyze_with_ai(logs, api_key):
    prompt = f"""Du bist ein Cloud Security Analyst. Analysiere diese Web-Server-Logs und gib eine strukturierte Sicherheitsanalyse auf Deutsch zurück.

Logs:
{logs}

Antworte NUR mit diesem JSON-Format (kein weiterer Text):
{{
  "status": "GRÜN oder GELB oder ROT",
  "zusammenfassung": "2-3 Sätze Gesamtbewertung",
  "auffaelligkeiten": ["Punkt 1", "Punkt 2", "Punkt 3"],
  "empfehlung": "Eine konkrete Handlungsempfehlung"
}}"""

    payload = json.dumps({
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
        "temperature": 0.3
    }).encode('utf-8')

    req = urllib.request.Request(
        'https://api.openai.com/v1/chat/completions',
        data=payload,
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
    )
    
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read())
    
    content = result['choices'][0]['message']['content'].strip()
    if '```json' in content:
        content = content.split('```json')[1].split('```')[0].strip()
    elif '```' in content:
        content = content.split('```')[1].split('```')[0].strip()
    
    return json.loads(content)

def generate_html(analysis, logs, timestamp):
    status = analysis.get('status', 'GELB')
    colors = {
        'GRÜN': {'bg': '#EAF3DE', 'border': '#639922', 'text': '#27500A', 'emoji': '✅'},
        'GELB': {'bg': '#FEF3DA', 'border': '#D4A017', 'text': '#7A4E04', 'emoji': '⚠️'},
        'ROT':  {'bg': '#FAECE7', 'border': '#C0392B', 'text': '#712B13', 'emoji': '🚨'}
    }
    c = colors.get(status, colors['GELB'])
    
    auffaelligkeiten = analysis.get('auffaelligkeiten', [])
    auffall_html = "\n".join([f"<li>{a}</li>" for a in auffaelligkeiten])
    log_lines = logs.split('\n')
    log_html = "\n".join([f"<div class='log-line'>{line}</div>" for line in log_lines])

    return f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Security Dashboard</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f1117; color: #e0e0e0; min-height: 100vh; padding: 24px; }}
    .container {{ max-width: 900px; margin: 0 auto; }}
    .header {{ display: flex; align-items: center; gap: 16px; margin-bottom: 28px; padding-bottom: 20px; border-bottom: 1px solid #2a2a3a; }}
    .header h1 {{ font-size: 24px; font-weight: 600; color: #fff; }}
    .header .subtitle {{ font-size: 13px; color: #888; margin-top: 4px; }}
    .badge {{ font-size: 11px; padding: 3px 10px; border-radius: 20px; background: #1a1a2e; color: #7c7cf8; border: 1px solid #3a3a5a; }}
    .status-card {{ padding: 24px; border-radius: 12px; margin-bottom: 20px; border: 1.5px solid {c['border']}; background: {c['bg']}22; }}
    .status-header {{ display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }}
    .status-badge {{ font-size: 28px; }}
    .status-title {{ font-size: 20px; font-weight: 700; color: {c['border']}; }}
    .status-summary {{ font-size: 14px; color: #ccc; line-height: 1.7; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 20px; }}
    .card {{ background: #1a1a2e; border: 1px solid #2a2a3a; border-radius: 10px; padding: 18px; }}
    .card h3 {{ font-size: 13px; color: #888; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 12px; }}
    .card ul {{ list-style: none; }}
    .card ul li {{ font-size: 13px; color: #ccc; padding: 6px 0; border-bottom: 1px solid #2a2a3a; line-height: 1.5; }}
    .card ul li:last-child {{ border-bottom: none; }}
    .card ul li::before {{ content: "→ "; color: {c['border']}; }}
    .recommendation {{ background: #1a1a2e; border: 1px solid {c['border']}44; border-radius: 10px; padding: 18px; margin-bottom: 20px; }}
    .recommendation h3 {{ font-size: 13px; color: #888; text-transform: uppercase; margin-bottom: 8px; }}
    .recommendation p {{ font-size: 14px; color: #ccc; line-height: 1.6; }}
    .logs-section {{ background: #0d0d1a; border: 1px solid #2a2a3a; border-radius: 10px; padding: 18px; }}
    .logs-section h3 {{ font-size: 13px; color: #888; text-transform: uppercase; margin-bottom: 12px; }}
    .log-line {{ font-family: 'Courier New', monospace; font-size: 11px; color: #666; padding: 2px 0; }}
    .footer {{ text-align: center; margin-top: 24px; font-size: 12px; color: #444; }}
    .tech-tags {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 8px; }}
    .tech-tag {{ font-size: 10px; padding: 2px 8px; border-radius: 8px; background: #1a1a2e; border: 1px solid #2a2a3a; color: #7c7cf8; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div>
        <h1>🛡️ AI Security Dashboard</h1>
        <div class="subtitle">Powered by AWS Lambda + OpenAI GPT-4o-mini · Letztes Update: {timestamp}</div>
        <div class="tech-tags">
          <span class="tech-tag">AWS Lambda</span>
          <span class="tech-tag">S3</span>
          <span class="tech-tag">Secrets Manager</span>
          <span class="tech-tag">OpenAI API</span>
          <span class="tech-tag">Python</span>
          <span class="tech-tag">IAM</span>
        </div>
      </div>
      <span class="badge">LIVE</span>
    </div>
    <div class="status-card">
      <div class="status-header">
        <span class="status-badge">{c['emoji']}</span>
        <span class="status-title">Status: {status}</span>
      </div>
      <p class="status-summary">{analysis.get('zusammenfassung', '')}</p>
    </div>
    <div class="grid">
      <div class="card">
        <h3>🔍 Auffälligkeiten</h3>
        <ul>{auffall_html}</ul>
      </div>
      <div class="card">
        <h3>📊 Log-Statistiken</h3>
        <ul>
          <li>{len(log_lines)} Log-Einträge analysiert</li>
          <li>KI-Analyse: GPT-4o-mini</li>
          <li>Region: eu-central-1</li>
          <li>Auto-Refresh: 60 Min.</li>
        </ul>
      </div>
    </div>
    <div class="recommendation">
      <h3>💡 KI-Empfehlung</h3>
      <p>{analysis.get('empfehlung', '')}</p>
    </div>
    <div class="logs-section">
      <h3>📋 Analysierte Logs (letzte 24h)</h3>
      {log_html}
    </div>
    <div class="footer">
      AI Security Dashboard · AWS Lambda + S3 + Secrets Manager + OpenAI API<br>
      Cloud Developer Portfolio · {datetime.now().strftime('%Y')}
    </div>
  </div>
</body>
</html>"""

def lambda_handler(event, context):
    secrets_client = boto3.client('secretsmanager', region_name='eu-central-1')
    secret = secrets_client.get_secret_value(SecretId='ai-dashboard/openai-key')
    api_key = json.loads(secret['SecretString'])['OPENAI_API_KEY']
    
    logs = get_simulated_logs()
    analysis = analyze_with_ai(logs, api_key)
    timestamp = datetime.now().strftime('%d.%m.%Y um %H:%M Uhr')
    html = generate_html(analysis, logs, timestamp)
    
    s3 = boto3.client('s3')
    s3.put_object(
        Bucket='ai-security-dashboard-2026',
        Key='index.html',
        Body=html.encode('utf-8'),
        ContentType='text/html; charset=utf-8'
    )
    
    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Dashboard erfolgreich aktualisiert",
            "status": analysis.get('status'),
            "timestamp": timestamp
        })
    }
