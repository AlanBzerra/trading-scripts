import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup
import re

# ==============================================================================
# GEX MONITOR QUANT V8 - MENTOR MODE (COM EXPLICAÇÕES COMPLETAS)
# ==============================================================================
st.set_page_config(layout="wide", page_title="Institutional Decoder V8")

st.markdown("""
<style>
    .stProgress > div > div > div > div { background-image: linear-gradient(to right, #4caf50, #ffeb3b, #f44336); }
    .card-metric { background-color: #161b22; padding: 15px; border-radius: 12px; border: 1px solid #30363d; text-align: center; margin-bottom: 10px; }
    .metric-value { font-size: 24px; font-weight: bold; color: #f0f6fc; }
    .metric-label { font-size: 12px; color: #8b949e; text-transform: uppercase; letter-spacing: 1px; }
    .status-trap { color: #ff3333; font-weight: bold; border: 1px solid #ff3333; padding: 5px; border-radius: 5px; }
    .status-safe { color: #00cc00; font-weight: bold; border: 1px solid #00cc00; padding: 5px; border-radius: 5px; }
    
    /* Estilo da Barra Lateral Educativa */
    .sidebar-text { font-size: 13px; color: #d0d7de; margin-bottom: 15px; }
    .highlight { color: #58a6ff; font-weight: bold; }
    .warning-text { color: #ff7b72; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# LÓGICA DE DADOS
# ==============================================================================
def converter_valor(texto):
    if not texto or texto == '-': return 0
    texto = texto.replace(',', '').replace('%', '')
    multiplicador = 1
    if 'B' in texto: multiplicador = 1_000_000_000
    elif 'M' in texto: multiplicador = 1_000_000
    elif 'K' in texto: multiplicador = 1_000
    limpo = re.sub(r'[^\d.-]', '', texto)
    try: return float(limpo) * multiplicador
    except: return 0

def get_finviz_data(ticker):
    url = f"https://finviz.com/quote.ashx?t={ticker}"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36'}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        snapshot_table = soup.find('table', class_='snapshot-table2')
        dados = {}
        if snapshot_table:
            for row in snapshot_table.find_all('tr'):
                cols = row.find_all('td')
                for i in range(0, len(cols), 2):
                    dados[cols[i].text.strip()] = cols[i+1].text.strip()
        
        insiders = []
        try:
            tables = soup.find_all('table', class_='body-table')
            for table in tables:
                rows = table.find_all('tr')
                if len(rows) > 1 and "SEC Form 4" in str(rows[0]):
                    for row in rows[1:6]:
                        cols = row.find_all('td')
                        if len(cols) > 4:
                            insiders.append({'Data': cols[1].text.strip(),'Quem': cols[0].text.strip(),'Transação': cols[3].text.strip(),'Valor ($)': cols[4].text.strip()})
                    break
        except: pass
        company = soup.find('h2', class_='quote-header_ticker-wrapper_company')
        return {'Nome': company.text.strip() if company else ticker, 'Dados': dados, 'Insiders': insiders}
    except: return None

def analisar_institucional(d):
    preco = converter_valor(d.get('Price', '0'))
    volume = converter_valor(d.get('Volume', '0'))
    rel_volume = converter_valor(d.get('Rel Volume', '0'))
    short_float = converter_valor(d.get('Short Float', '0')) 
    short_ratio = converter_valor(d.get('Short Ratio', '0'))
    change = converter_valor(d.get('Change', '0'))
    rsi = converter_valor(d.get('RSI (14)', '50'))
    sma20 = converter_valor(d.get('SMA20', '0'))
    sma50 = converter_valor(d.get('SMA50', '0')) 

    status_shorts = "💸 Lucrando (Confortáveis)"
    cor_shorts = "status-safe"
    prob_trapped = 0
    
    if sma20 > 0 and sma50 > 0:
        status_shorts = "⚠️ PRESOS (No Prejuízo)"
        cor_shorts = "status-trap"
        prob_trapped = 80
        if change > 2: prob_trapped = 100
    elif sma20 > 0:
        status_shorts = "⚠️ Atenção (Preço subindo)"
        prob_trapped = 50

    nivel_squeeze = 0
    motivo = []
    
    if short_float > 15: nivel_squeeze += 40; motivo.append("Short Float Alto (>15%)")
    if short_ratio > 5: nivel_squeeze += 20; motivo.append("Difícil de Cobrir (>5 dias)")
    if prob_trapped > 70: nivel_squeeze += 40; motivo.append("Shorts estão Presos (Preço > Médias)")
    if nivel_squeeze > 100: nivel_squeeze = 100

    return {'MoneyFlow': preco * volume, 'RVOL': rel_volume, 'Shorts': short_float, 'ShortRatio': short_ratio, 'SqueezeProb': nivel_squeeze, 'RSI': rsi, 'Preco': preco, 'Change': change, 'Motivos': motivo, 'StatusShorts': status_shorts, 'CorShorts': cor_shorts, 'SMA50': sma50}

# ==============================================================================
# INTERFACE COM MENTORIA LATERAL
# ==============================================================================
with st.sidebar:
    st.title("🎓 Guia de Bolso")
    
    st.info("""
    **🔥 RVOL (Volume Relativo)**
    *Mede o interesse Institucional.*
    
    * **1.0x:** Normal (Dia comum).
    * **> 1.5x:** **ALTO INTERESSE.** Tem "Dono" operando. Confirma a tendência.
    * **< 0.7x:** Mercado Morto (Varejo operando sozinho). Cuidado com rompimentos falsos.
    """)
    
    st.warning("""
    **⚡ RSI (Força/Velocidade)**
    *Velocímetro do Preço.*
    
    * **> 70 (Sobrecomprado):** Esticou demais na alta. Risco de correção.
    * **< 30 (Sobrevendido):** Caiu demais. Risco de repique.
    * **50:** Neutro.
    """)

    st.success("""
    **🐳 MECÂNICA DO DARK POOL**
    *Por que eles compram futuros?*
    
    1. **Short Float Alto:** Muitos fundos apostaram na QUEDA.
    2. **Preço Sobe:** Eles entram em Pânico (Prejuízo).
    3. **A Reação:** Eles precisam zerar a venda comprando AÇÕES ou FUTUROS (Hedge).
    4. **O Sinal:** Short Float Alto + Preço Subindo + RVOL Alto = **EXPLOSÃO (Squeeze).**
    """)
    
    ticker = st.text_input("Ativo Principal (Use NVDA p/ ES)", value="NVDA").upper()

# ==============================================================================
# PAINEL PRINCIPAL
# ==============================================================================
if ticker:
    raw = get_finviz_data(ticker)
    
    if raw:
        analise = analisar_institucional(raw['Dados'])
        d = raw['Dados']
        
        c1, c2 = st.columns([2, 1])
        with c1: st.title(f"{ticker} - {raw['Nome']}")
        with c2: 
            cor_price = "#3fb950" if analise['Change'] > 0 else "#f85149"
            st.markdown(f"<h1 style='color:{cor_price}; text-align:right'>${analise['Preco']} ({analise['Change']}%)</h1>", unsafe_allow_html=True)
        
        st.divider()

        # ÁREA DE SQUEEZE E SHORT
        st.subheader("⚖️ Balança de Poder (Long vs Short)")
        k1, k2, k3 = st.columns(3)
        with k1: st.markdown(f"<div class='card-metric'><div class='metric-label'>Status dos Vendidos (Shorts)</div><div class='metric-value'><span class='{analise['CorShorts']}'>{analise['StatusShorts']}</span></div><div class='metric-label'>Se o preço sobe, eles sofrem</div></div>", unsafe_allow_html=True)
        with k2: st.markdown(f"<div class='card-metric'><div class='metric-label'>Distância da Média 50d</div><div class='metric-value'>{analise['SMA50']}%</div><div class='metric-label'>Tendência de Médio Prazo</div></div>", unsafe_allow_html=True)
        with k3:
            cor_sq = "🟢 Baixo"
            if analise['SqueezeProb'] > 40: cor_sq = "🟡 Médio"
            if analise['SqueezeProb'] > 70: cor_sq = "🔴 ALTO RISCO"
            st.markdown(f"<div class='card-metric'><div class='metric-label'>Risco de Squeeze</div><div class='metric-value'>{cor_sq}</div>", unsafe_allow_html=True)
            st.progress(analise['SqueezeProb'] / 100)

        st.divider()

        # DADOS GERAIS
        st.subheader("📊 Raio-X Financeiro")
        cA, cB, cC, cD = st.columns(4)
        cA.metric("Volume Financeiro", f"${analise['MoneyFlow']/1_000_000_000:.2f} B")
        cB.metric("RVOL (Interesse)", f"{analise['RVOL']}x")
        cC.metric("Short Ratio (Dias)", f"{analise['ShortRatio']}")
        cD.metric("Short Float (%)", f"{analise['Shorts']}%")
        
        st.divider()
        if raw['Insiders']:
            st.subheader("🕵️‍♂️ Insiders (Diretoria) - Dados Reais SEC")
            st.dataframe(pd.DataFrame(raw['Insiders']), use_container_width=True, hide_index=True)
        else:
            if "SPY" in ticker or "QQQ" in ticker: st.info("ℹ️ ETFs (SPY/QQQ) não possuem Insiders corporativos. Use NVDA, AAPL ou TSLA para ver esses dados.")
            else: st.warning("Sem movimentação recente da diretoria.")
    else:
        st.error("Ativo não encontrado.")