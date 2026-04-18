import yfinance as yf
import pandas as pd
import os
import webbrowser
import time
from datetime import datetime

# ==============================================================================
# CONFIGURAÇÕES DO QUANT DASHBOARD
# ==============================================================================
# Se o Opera não abrir, ele vai abrir no seu navegador padrão.
CAMINHO_OPERA = r"C:\Users\NOTEBOOK\AppData\Local\Programs\Opera\launcher.exe" 

# Ativos para monitorar (Tickers do Yahoo Finance)
TICKERS = {
    'ES': 'ES=F',       # S&P 500 Futuro
    'NQ': 'NQ=F',       # Nasdaq Futuro
    'YM': 'YM=F',       # Dow Jones Futuro
    'CL': 'CL=F',       # Petróleo WTI
    'GC': 'GC=F',       # Ouro
    'DXY': 'DX-Y.NYB',  # Índice Dólar
    'VIX': '^VIX',      # Índice do Medo
    'TNX': '^TNX',      # Juros 10 Anos (Proxy do FRED)
    'TYX': '^TYX',      # Juros 30 Anos
}

def pegar_dados_mercado():
    print("🧠 QUANT BRAIN: Coletando dados macroeconômicos um por um...")
    dados = {}
    
    for nome, ticker in TICKERS.items():
        try:
            # Tenta baixar o histórico individualmente
            ticker_obj = yf.Ticker(ticker)
            
            # Baixamos 5 dias para garantir que pegamos o último dia útil (caso seja feriado ou fim de semana)
            hist = ticker_obj.history(period="5d")
            
            # Verifica se o dataframe não veio vazio
            if not hist.empty and len(hist) >= 2:
                preco_atual = float(hist['Close'].iloc[-1])
                preco_ontem = float(hist['Close'].iloc[-2])
                
                # Evita divisão por zero
                if preco_ontem != 0:
                    variacao = ((preco_atual - preco_ontem) / preco_ontem) * 100
                else:
                    variacao = 0.0
                
                dados[nome] = {
                    'Preco': preco_atual,
                    'Change': variacao,
                    'Status': 'ALTA' if variacao > 0 else 'BAIXA'
                }
                print(f"   ✅ {nome} carregado: {preco_atual:.2f}")
            else:
                # Se falhar (ex: ticker errado ou erro no yahoo), coloca zerado para não quebrar o HTML
                print(f"   ⚠️ {nome}: Dados vazios ou insuficientes.")
                dados[nome] = {'Preco': 0.0, 'Change': 0.0, 'Status': 'NEUTRO'}

        except Exception as e:
            print(f"   ❌ Erro ao baixar {nome}: {e}")
            dados[nome] = {'Preco': 0.0, 'Change': 0.0, 'Status': 'NEUTRO'}
            
    return dados

def analisar_vies(dados):
    """A Lógica do Quant: Interpreta os dados para dar o Viés"""
    score_bull = 0
    score_bear = 0
    motivos = []

    # 1. Analise de Juros (Bonds/TNX) vs Tech (NQ)
    # Se Juros (TNX) sobem, é ruim para Nasdaq
    if dados['TNX']['Change'] > 0.5:
        score_bear += 2
        motivos.append("⚠️ JUROS (10Y) SUBINDO: Pressão vendedora em Tech (NQ).")
    elif dados['TNX']['Change'] < -0.5:
        score_bull += 2
        motivos.append("✅ JUROS (10Y) CAINDO: Bom para Risco (NQ/ES).")

    # 2. Analise do Medo (VIX)
    vix = dados['VIX']['Preco']
    if vix > 20:
        score_bear += 3
        motivos.append("🐻 VIX ALTO (>20): Medo extremo no mercado. Cuidado com longs.")
    elif vix < 14:
        score_bull += 1
        motivos.append("🐂 VIX BAIXO (<14): Complacência, tendência de alta suave.")
        
    # 3. Dólar (DXY)
    if dados['DXY']['Change'] > 0.2:
        score_bear += 1
        motivos.append("💵 DÓLAR FORTE: Ruim para Commodities e Multinacionais.")
    
    # 4. Correlação Ouro (Refúgio)
    if dados['GC']['Change'] > 1.0 and dados['ES']['Change'] < -0.5:
        motivos.append("🛡️ RISCO OFF: Dinheiro fugindo para o Ouro.")

    # Decisão Final
    if score_bull > score_bear:
        vies_final = "VIÉS DE ALTA (BULLISH) 🟢"
        cor_vies = "#00ff00"
    elif score_bear > score_bull:
        vies_final = "VIÉS DE BAIXA (BEARISH) 🔴"
        cor_vies = "#ff3333"
    else:
        vies_final = "MERCADO NEUTRO / LATERAL 🟡"
        cor_vies = "#ffff00"
        
    return vies_final, cor_vies, motivos

def gerar_html(dados, vies, cor_vies, motivos):
    print("🎨 Gerando Dashboard Visual...")
    
    html = f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <title>GEX QUANT DASHBOARD</title>
        <style>
            body {{ background-color: #0f0f0f; color: #e0e0e0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 20px; }}
            .container {{ max_width: 1200px; margin: 0 auto; }}
            h1 {{ text-align: center; color: #00d4ff; text-transform: uppercase; letter-spacing: 2px; }}
            .bias-card {{ background-color: #1a1a1a; border: 2px solid {cor_vies}; border-radius: 10px; padding: 20px; text-align: center; margin-bottom: 30px; box-shadow: 0 0 20px {cor_vies}40; }}
            .bias-text {{ font-size: 36px; font-weight: bold; color: {cor_vies}; margin: 0; }}
            
            .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 30px; }}
            .card {{ background-color: #1f1f1f; padding: 15px; border-radius: 8px; border-left: 5px solid #333; }}
            .card h3 {{ margin-top: 0; font-size: 14px; color: #888; }}
            .price {{ font-size: 24px; font-weight: bold; }}
            .change {{ font-size: 16px; font-weight: bold; float: right; }}
            
            .up {{ color: #00ff00; border-left-color: #00ff00 !important; }}
            .down {{ color: #ff3333; border-left-color: #ff3333 !important; }}
            
            .politicians {{ background: linear-gradient(45deg, #1a1a1a, #2a2a2a); border: 1px solid #444; padding: 20px; border-radius: 10px; margin-top: 20px; }}
            .explanation {{ font-size: 14px; color: #aaa; margin-top: 5px; }}
            
            .btn {{ display: inline-block; padding: 10px 20px; background-color: #00d4ff; color: #000; text-decoration: none; border-radius: 5px; font-weight: bold; margin-top: 10px; }}
            .btn:hover {{ background-color: #00aaff; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 GEX Macro Quant Dashboard</h1>
            <p style="text-align:center; color:#666;">Dados processados em: {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
            
            <div class="bias-card">
                <h2>SENTIMENTO INSTITUCIONAL</h2>
                <p class="bias-text">{vies}</p>
                <div style="text-align: left; margin-top: 15px; padding-left: 20px;">
                    {''.join([f'<p>👉 {m}</p>' for m in motivos])}
                </div>
            </div>

            <h2 style="border-bottom: 1px solid #333; padding-bottom: 10px;">🌡️ TERMÔMETRO DE MERCADO</h2>
            <div class="grid">
    """
    
    # Gera cards dos ativos
    for nome, info in dados.items():
        cor_css = "up" if info['Change'] >= 0 else "down"
        sinal = "+" if info['Change'] >= 0 else ""
        desc = ""
        
        # Explicações Didáticas
        if nome == 'ES': desc = "S&P 500 (O Rei)"
        if nome == 'NQ': desc = "Nasdaq (Tech/Risco)"
        if nome == 'TNX': desc = "Juros 10 Anos (O Vilão)"
        if nome == 'VIX': desc = "Índice do Medo"
        if nome == 'DXY': desc = "Força do Dólar"
        
        html += f"""
                <div class="card {cor_css}">
                    <h3>{nome} - {desc}</h3>
                    <div>
                        <span class="price">{info['Preco']:.2f}</span>
                        <span class="change">{sinal}{info['Change']:.2f}%</span>
                    </div>
                </div>
        """

    html += """
            </div>

            <div class="politicians">
                <h2 style="color: #d4af37;">🏛️ RADAR POLÍTICO (Insider Trading)</h2>
                <p><strong>Análise IA:</strong> Monitorando fluxo do Congresso Americano (Office of the Clerk).</p>
                <p>Como não podemos "hackear" o governo em tempo real, usamos o <strong>Capitol Trades</strong> para ver os formulários processados.</p>
                <ul>
                    <li>Se Nancy Pelosi comprou <strong>NVDA/MSFT</strong>: Viés BULLISH em Tech.</li>
                    <li>Se Republicanos compram <strong>XOM (Energia)</strong>: Viés BULLISH em Oil (CL).</li>
                </ul>
                <p>👉 <em>Clique abaixo para ver os relatórios de compra/venda desta semana:</em></p>
                <a href="https://www.capitoltrades.com/trades" target="_blank" class="btn">Abrir Relatório Político</a>
            </div>
            
             <div class="politicians" style="border-color: #00d4ff;">
                <h2 style="color: #00d4ff;">📉 DADOS DO FRED (Economia Real)</h2>
                <p><strong>Desemprego & Inflação (PCE/CPI):</strong></p>
                <p>O Robô já analisou a curva de Juros (TNX/TYX) acima. Se o TNX estiver caindo, o mercado espera corte de juros (Bom para Bolsa).</p>
                <a href="https://fred.stlouisfed.org/" target="_blank" class="btn">Abrir Site do FRED</a>
            </div>

        </div>
    </body>
    </html>
    """
    
    # Salva o arquivo
    caminho_arquivo = os.path.abspath("dashboard_macro.html")
    with open(caminho_arquivo, "w", encoding="utf-8") as f:
        f.write(html)
    
    return caminho_arquivo

def abrir_no_opera(caminho_arquivo):
    print(f"🚀 Abrindo no Navegador...")
    url = f"file:///{caminho_arquivo}"
    
    # Tenta usar o Opera se configurado, senão usa o padrão
    try:
        if os.path.exists(CAMINHO_OPERA):
            webbrowser.register('opera', None, webbrowser.BackgroundBrowser(CAMINHO_OPERA))
            webbrowser.get('opera').open(url)
        else:
            print("⚠️ Opera não encontrado no caminho padrão. Abrindo no navegador padrão.")
            webbrowser.open(url)
    except:
        webbrowser.open(url)

# ==============================================================================
# EXECUÇÃO
# ==============================================================================
if __name__ == "__main__":
    try:
        dados = pegar_dados_mercado()
        vies, cor, motivos = analisar_vies(dados)
        arquivo = gerar_html(dados, vies, cor, motivos)
        abrir_no_opera(arquivo)
        print("\n✅ ANÁLISE MACRO CONCLUÍDA! Verifique seu navegador.")
        print("Agora você pode fechar isso e rodar o GEXBOT V29.")
    except Exception as e:
        print(f"❌ Erro ao gerar dashboard: {e}")
        input("Pressione Enter para sair...")

        ## comando para executar o python criador_dashboard_macro.py