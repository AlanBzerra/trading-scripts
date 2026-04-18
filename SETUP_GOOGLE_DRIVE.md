"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║  🚀 SETUP RÁPIDO - GOOGLE DRIVE (Você já tem!)                 ║
║                                                                  ║
║  Migrate de Dropbox para Google Drive (42.5 GB disponivel!)     ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""

# ╔════════════════════════════════════════════════════════════════╗
# ║ PASSO 1: CRIAR PASTA GOOGLE DRIVE
# ╚════════════════════════════════════════════════════════════════╝

1. Google Drive está instalado em sua máquina (visto no print: G:\)

2. Crie pasta no Google Drive para sincronizar:
   └─ G:\trading-sync\
   
   Se não existir:
   └─ Clique direito em G: → Nova Pasta → "trading-sync"


# ╔════════════════════════════════════════════════════════════════╗
# ║ PASSO 2: TESTAR SCRIPT DE SINCRONIZAÇÃO
# ╚════════════════════════════════════════════════════════════════╝

No PowerShell:

```powershell
# Ative o venv
cd C:\Users\alanb\Downloads\WebDriver
.venv\Scripts\Activate.ps1

# Execute o sincronizador
python sync_to_cloud.py
```

Resultado esperado:
```
============================================================
🔄 SINCRONIZADOR GOOGLE DRIVE
============================================================
📂 Local: C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP
☁️  Google Drive: G:\trading-sync
⏱️  Frequência: A cada 60 segundos
============================================================

[14:32:15] ✅ Sincronizado: 11 IV + 1 VIX + 6 GEX
[14:33:15] ✅ Sincronizado: 11 IV + 1 VIX + 6 GEX
```


# ╔════════════════════════════════════════════════════════════════╗
# ║ PASSO 3: OPÇÃO A - RODAR LOCAL (Rápido)
# ╚════════════════════════════════════════════════════════════════╝

Abra 2 PowerShell e execute em paralelo:

**Terminal 1 - Engine Consolidado:**
```powershell
cd C:\Users\alanb\Downloads\WebDriver
.venv\Scripts\Activate.ps1
python trading_engine_consolidated.py
```

**Terminal 2 - Sincronizar com Google Drive:**
```powershell
cd C:\Users\alanb\Downloads\WebDriver
.venv\Scripts\Activate.ps1
python sync_to_cloud.py
```

Resultado:
├─ Engine coleta dados em tempo real
├─ Sync copia para G:\trading-sync\ a cada 60s
├─ Google Drive sincroniza automaticamente com servidor
└─ NinjaTrader lê de G:\trading-sync\ (zero lag!)


# ╔════════════════════════════════════════════════════════════════╗
# ║ PASSO 4: ATUALIZAR NINJATRADER
# ╚════════════════════════════════════════════════════════════════╝

Se já tem indicadores rodando, atualize os caminhos:

ANTES (lê de Projeto_IV_MVP/):
```csharp
private string filePath = @"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP\dados_iv_ES.json";
```

DEPOIS (lê de Google Drive):
```csharp
private string filePath = @"G:\trading-sync\dados_iv_ES.json";
```

Vantagens:
✅ Google Drive sincroniza tudo automaticamente
✅ Funciona 24/7 (mesmo com VSCode fechado)
✅ Zero latência (arquivo local)
✅ Conta conectada na máquina (zero autenticação necessária)


# ╔════════════════════════════════════════════════════════════════╗
# ║ PASSO 5 (OPCIONAL): RODAR NO RAILWAY (Remove CPU Local)
# ╚════════════════════════════════════════════════════════════════╝

Se quiser liberar 8GB RAM local:

1. Push código para GitHub:
```bash
git add .
git commit -m "Deploy consolidado com Google Drive sync"
git push origin main
```

2. Deploy no Railway:
   a) Vá para https://railway.app
   b) Login com GitHub
   c) Novo projeto → Conectar GitHub repo
   d) Selecione WebDriver repo
   e) Railway detecta "python" e faz deploy automático

3. Configurar Output Path:
   - Na dashboard do Railway, em Environment Variables:
   - PASTA_OUTPUT = /config/iv_output
   - (Railway monta em container)

4. Google Drive sincroniza automaticamente:
   - Railway escreve em volume → cria JSON
   - Script local (sync_to_cloud.py) copia para G:\
   - Automático!

Resultado final (RAM liberada):
├─ Sua máquina: 4.6GB (era 7.8GB)
├─ Railway: Roda 24/7 ($0/mês com crédito gratuito)
├─ Google Drive: Sincroniza tudo automaticamente
└─ NinjaTrader: Lê de G:\trading-sync\ em tempo real


# ╔════════════════════════════════════════════════════════════════╗
# ║ CHECKLIST FINAL
# ╚════════════════════════════════════════════════════════════════╝

Hoje:
☐ Criar pasta G:\trading-sync
☐ Testar sync_to_cloud.py (5 min)
   └─ Ver arquivos aparecer em G:\
☐ Executar trading_engine_consolidated.py (5 min)
   └─ Ver dados reais sendo coletados

Esta semana:
☐ Compilar VIX indicator em NinjaTrader
☐ Atualizar caminhos dos indicadores (G:\ em vez de C:\Projeto_IV_MVP)
☐ Verificar sincronização 24h (deixar ligado durante noite)

Próximo mês (opcional):
☐ Deploy no Railway (remove CPU local)
☐ Economizar $11.70/mês de eletricidade
☐ Desligar VSCode normalmente


# ╔════════════════════════════════════════════════════════════════╗
# ║ TROUBLESHOOTING
# ╚════════════════════════════════════════════════════════════════╝

❓ "Pasta G: não aparece"
   └─ Google Drive ainda sincronizando
   └─ Verifique: explorer.exe G:\ (traz à frente)

❓ "sync_to_cloud.py fecha imediatamente"
   └─ trading_engine_consolidated.py não rodou ainda
   └─ Execute engine PRIMEIRO, depois sync

❓ "Arquivos aparecem mas não atualizam"
   └─ Engine pode ter travado
   └─ Verifique terminal do engine (erros?)
   └─ Reinicie ambos

❓ "NinjaTrader lê valores antigos"
   └─ Google Drive ainda sincronizando (lag 30-60s)
   └─ Normal! Espere 1 minuto

✅ Tudo funcionando?
   └─ Vá para próximo passo: Deploy Railway
   └─ Libere 41% RAM da sua máquina
   └─ Scripts rodem 24/7 sem VSCode ligado
"""
