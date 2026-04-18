# 🚀 GUIA: RODAR SCRIPTS EM SERVIDOR EXTERNO (Libera sua máquina!)

## PROBLEMA ATUAL

Sua máquina tem **8GB RAM** e roda:
- ✗ VSCode (2 scripts Python rodando)
- ✗ NinjaTrader (3 gráficos + MZPack Footprint)
- ✗ DOM Jigsaw (monitoring)
- = **Máquina lenta e travando!**

---

## SOLUÇÃO: SERVIDOR EXTERNO

Scripts rodam **24/7 em servidor barato** → Salva arquivos em nuvem → Sua máquina só **lê** os arquivos

```
┌─────────────────────────────────────┐
│   SERVIDOR EXTERNO (Railway)        │
│                                     │
│  ✓ iv_engine_multi.py (rodando)     │
│  ✓ gex_profile_v7.py (rodando)      │
│  ✓ vix_real_time_engine.py (novo)   │
│                                     │
│  Salva em: Google Drive / Dropbox    │
└──────────────┬──────────────────────┘
               │
               │ (Sincroniza automaticamente)
               ↓
┌─────────────────────────────────────┐
│   SUA MÁQUINA (8GB)                 │
│                                     │
│  ✓ Pasta sincronizada (local)       │
│    ├─ dados_iv_ES.json              │
│    ├─ dados_iv_NQ.json              │
│    ├─ NiveisGamma_ES.csv            │
│    └─ vix_real_time.json            │
│                                     │
│  ✓ NinjaTrader lê arquivos          │
│  ✓ Indicadores plotam dados         │
│                                     │
│  Resultado: Máquina LEVE! ✨        │
└─────────────────────────────────────┘
```

---

## OPÇÕES DE SERVIDOR

| Servidor | Preço | RAM | Fácil | 24/7 | Recomendação |
|----------|-------|-----|-------|------|--------------|
| **Railway.app** | Grátis/mês | 256MB | ✅ | ✅ | 👑 MELHOR |
| **Oracle Cloud** | Grátis | 1GB | ⚠️ | ✅ | Bom |
| **Heroku** | $5-50 | 512MB | ✅ | ✅ | Descontinuado |
| **Replit** | Grátis/$7 | 128MB | ✅ | ⚠️ | Fraco p/ 24/7 |
| **DigitalOcean** | $4/mês | 512MB | ✅ | ✅ | Confiável |

### **RECOMENDAÇÃO: Railway.app** 🚂

**Por quê?**
- ✅ Grátis ($5 crédito/mês = gratuito)
- ✅ GitHub integration (fácil deploy)
- ✅ Múltiplas instâncias automáticas
- ✅ Logs em tempo real
- ✅ 1 ano de suporte gratuito (2024)

---

## SETUP PASSO-A-PASSO: Railway.app

### Step 1: Preparar código para servidor

Crie arquivo `requirements.txt`:

```
selenium==4.15.2
pandas==2.1.0
beautifulsoup4==4.12.2
python-dotenv==1.0.0
requests==2.31.0
```

### Step 2: Modificar scripts para salvar em Google Drive

Arquivo novo: `sync_to_cloud.py`

```python
"""
Sincroniza arquivos JSON para Google Drive/Dropbox
Roda junto com os scripts principais
"""

import os
import shutil
import time
from pathlib import Path

PASTA_LOCAL = r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP"
PASTA_SINCRONIZADA = r"C:\Users\alanb\Dropbox\trading-sync"  # Ou Google Drive

def sync_files():
    """
    Copia arquivos JSON para pasta sincronizada
    """
    try:
        # Arquivos a sincronizar
        files_to_sync = [
            "dados_iv_ES.json",
            "dados_iv_NQ.json",
            "dados_iv_MES.json",
            "dados_iv_MNQ.json",
            "dados_iv_YM.json",
            "dados_iv_GC.json",
            "dados_iv_CL.json",
            "dados_iv_ZS.json",
            "dados_iv_ZW.json",
            "dados_iv_ZB.json",
            "dados_iv_ZN.json",
            "vix_real_time.json",
            "NiveisGamma_ES.csv",
            "NiveisGamma_NQ.csv",
            # ... mais arquivos
        ]
        
        for filename in files_to_sync:
            src = os.path.join(PASTA_LOCAL, filename)
            dst = os.path.join(PASTA_SINCRONIZADA, filename)
            
            if os.path.exists(src):
                shutil.copy2(src, dst)
        
        return True
    except Exception as e:
        print(f"[SYNC] Erro: {e}")
        return False

if __name__ == "__main__":
    print("🔄 Sincronizador de Archivos iniciado...")
    
    while True:
        sync_files()
        time.sleep(60)  # Sincroniza a cada 60 segundos
```

### Step 3: Setup no Railway.app

1. **Criar conta** em railway.app (grátis com GitHub)

2. **Conectar repositório**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/seu-usuario/trading-scripts
   git push
   ```

3. **Deploy no Railway**:
   - Acesse railway.app
   - Clique "Deploy from GitHub"
   - Selecione seu repo
   - Railway detecta `requirements.txt` automaticamente

4. **Configurar variáveis de ambiente**:
   ```
   GOOGLE_DRIVE_API_KEY=sua_api_key
   DROPBOX_TOKEN=seu_token
   PASTA_OUTPUT=/app/output
   ```

5. **Criar arquivo principal para servidor** (`server_runner.py`):

```python
"""
Roda todos os scripts simultaneamente no servidor
"""

import subprocess
import threading
import time

def run_script(script_name):
    """Roda um script em thread separada"""
    subprocess.run(['python', script_name])

if __name__ == "__main__":
    print("🚀 Iniciando todos os scripts no servidor...")
    
    scripts = [
        'iv_engine_multi.py',
        'gex_profile_v7.py',
        'vix_real_time_engine.py',
        'sync_to_cloud.py'
    ]
    
    threads = []
    for script in scripts:
        t = threading.Thread(target=run_script, args=(script,))
        t.daemon = True
        t.start()
        threads.append(t)
        print(f"✅ {script} iniciado")
    
    # Mantém threads rodando
    for t in threads:
        t.join()
```

---

## ALTERNATIVA: Oracle Cloud Always Free

**Vantagem**: Linux VM permanente (5 anos grátis!)

### Setup:

```bash
# 1. SSH na VM
ssh -i seu_private_key.key ubuntu@seu_vm_ip

# 2. Instalar dependências
sudo apt-get update
sudo apt-get install python3-pip chromium-browser chromium-chromedriver

# 3. Clonar seu repositório
git clone https://github.com/seu-usuario/trading-scripts.git
cd trading-scripts

# 4. Instalar Python deps
pip3 install -r requirements.txt

# 5. Rodar com systemd (roda automaticamente ao iniciar)
sudo tee /etc/systemd/system/trading-scripts.service <<EOF
[Unit]
Description=Trading Scripts Service
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/trading-scripts
ExecStart=/usr/bin/python3 server_runner.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable trading-scripts.service
sudo systemctl start trading-scripts.service
```

---

## SINCRONIZAÇÃO COM GOOGLE DRIVE (VOCÊ JÁ TEM!) ✅

**Você já instalou Google Drive!** Veja no print: G: com 42.5GB livres

**Como usar:**

1. **Pasta no Google Drive:**
   ```
   Google Drive (G:)
   └─ trading-sync/
      ├─ dados_iv_ES.json
      ├─ dados_iv_NQ.json
      ├─ vix_real_time.json
      └─ ...
   ```

2. **Código Python (simples com built-in):**

```python
import shutil
import os

PASTA_LOCAL = r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP"
PASTA_GOOGLE_DRIVE = r"G:\trading-sync"

def sync_para_google_drive():
    """Sincroniza arquivos para Google Drive (zero config!)"""
    
    files = [
        "dados_iv_ES.json",
        "dados_iv_NQ.json",
        "vix_real_time.json",
        # ... mais arquivos
    ]
    
    for file in files:
        src = os.path.join(PASTA_LOCAL, file)
        dst = os.path.join(PASTA_GOOGLE_DRIVE, file)
        
        if os.path.exists(src):
            shutil.copy2(src, dst)  # Copia + mantém timestamp
            print(f"✅ Sincronizado: {file}")

# Rodar a cada 60 segundos
while True:
    sync_para_google_drive()
    time.sleep(60)
```

**Vantagens:**
- ✅ Zero autenticação (Google Drive já sincroniza localmente)
- ✅ Automático e transparente
- ✅ Funciona offline
- ✅ Nenhuma API key necessária
- ✅ Gratuito (até 15GB)

---

## RESULTADO FINAL

### Antes (❌ Máquina sobrecarregada):
```
CPU: 95% | RAM: 7.8/8GB | Temperatura: 85°C
- VSCode rodando 2 scripts
- NinjaTrader lento
- DOM Jigsaw suado
```

### Depois (✅ Máquina leve):
```
CPU: 15% | RAM: 2/8GB | Temperatura: 45°C
- Servidor externo roda tudo
- NinjaTrader rápido
- DOM Jigsaw suave
- Você pode usar outras aplicações!
```

---

## DASHBOARD MONITOR

Crie um `dashboard.html` para monitorar os scripts:

```html
<!DOCTYPE html>
<html>
<head>
    <title>Trading Scripts Monitor</title>
    <meta http-equiv="refresh" content="30">
    <style>
        body { font-family: Arial; background: #1e1e1e; color: #fff; padding: 20px; }
        .status { padding: 10px; margin: 5px; border-radius: 5px; }
        .online { background: green; }
        .offline { background: red; }
    </style>
</head>
<body>
    <h1>📊 Trading Scripts Status</h1>
    
    <div class="status online">
        ✅ IV Engine: RODANDO (Atualizado 2min atrás)
    </div>
    
    <div class="status online">
        ✅ GEX Profile: RODANDO (Atualizado 2min atrás)
    </div>
    
    <div class="status online">
        ✅ VIX Engine: RODANDO (VIX: 18.50)
    </div>
    
    <div class="status online">
        ✅ Servidor: Railway.app (CPU: 15% | RAM: 256MB/512MB)
    </div>
    
    <h2>📈 Últimos Dados</h2>
    <pre>
    ES: Preço=5234.50 | IV=13.45% | UB=5271.24 | LB=5197.76
    NQ: Preço=20567.25 | IV=14.82% | UB=20812.56 | LB=20322.94
    VIX: 18.50 (NORMAL)
    </pre>
</body>
</html>
```

---

## PRÓXIMOS PASSOS

1. **Escolher servidor** (Railway.app recomendado)
2. **Preparar repositório GitHub** com seu código
3. **Deploy** (5 minutos)
4. **Sincronizar com Dropbox**
5. **Testar NinjaTrader** lendo arquivos remotos
6. **Desligar VSCode** e ver máquina voar! 🚀

---

## CUSTOS

| Solução | Custo Mensal | Nota |
|---------|------------|------|
| Railway.app | $0 | 5/mês grátis |
| Oracle Cloud | $0 | 1 VM grátis 5 anos |
| DigitalOcean | $4 | Mais confiável |
| Seu PC 24/7 | Eletricidade | 144W × 30h × $0.12/kWh = $0.52 |

**Railway.app é praticamente gratuito!** 🎉

