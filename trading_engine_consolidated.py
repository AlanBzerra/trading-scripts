"""
TRADING ENGINE CONSOLIDADO - VERSÃO SERVIDOR
Roda IV + GEX + VIX em 1 arquivo (otimizado para servidor)

Benefícios:
✓ 1 único processo (menos RAM)
✓ 1 único navegador Selenium (mais rápido)
✓ Sincronização automática entre scripts
✓ Menos overhead
"""

import json
import math
import time
import os
import threading
import pandas as pd
import re
from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

# =====================================================================
# CONFIGURAÇÕES
# =====================================================================

PASTA_OUTPUT = os.getenv('PASTA_OUTPUT', r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP")
PASTA_GEX = os.getenv('PASTA_GEX', r"C:\GEX_Data")
PASTA_GOOGLE_DRIVE = r"G:\trading-sync"  # Sincronização com Google Drive

# Criar pastas se não existirem
os.makedirs(PASTA_OUTPUT, exist_ok=True)
os.makedirs(PASTA_GEX, exist_ok=True)

ATIVOS_IV = {
    "ES": {"url": "https://www.barchart.com/futures/quotes/ES", "nome": "S&P 500 E-mini"},
    "MES": {"url": "https://www.barchart.com/futures/quotes/MES", "nome": "S&P 500 Micro"},
    "NQ": {"url": "https://www.barchart.com/futures/quotes/NQ", "nome": "Nasdaq 100 E-mini"},
    "MNQ": {"url": "https://www.barchart.com/futures/quotes/MNQ", "nome": "Nasdaq 100 Micro"},
    "YM": {"url": "https://www.barchart.com/futures/quotes/YM", "nome": "Dow Jones E-mini"},
    "GC": {"url": "https://www.barchart.com/futures/quotes/GC", "nome": "Ouro"},
    "CL": {"url": "https://www.barchart.com/futures/quotes/CL", "nome": "Petróleo"},
    "ZS": {"url": "https://www.barchart.com/futures/quotes/ZS", "nome": "Soja"},
    "ZW": {"url": "https://www.barchart.com/futures/quotes/ZW", "nome": "Trigo"},
    "ZB": {"url": "https://www.barchart.com/futures/quotes/ZB", "nome": "Bond 30Y"},
    "ZN": {"url": "https://www.barchart.com/futures/quotes/ZN", "nome": "Bond 10Y"},
}

ATIVOS_GEX = {
    "ES": "https://www.barchart.com/futures/quotes/ES*0/options?futuresOptionsView=split",
    "NQ": "https://www.barchart.com/futures/quotes/NQ*0/options?futuresOptionsView=split",
    "CL": "https://www.barchart.com/futures/quotes/CL*0/options?futuresOptionsView=split",
    "GC": "https://www.barchart.com/futures/quotes/GC*0/options?futuresOptionsView=split",
    "ZB": "https://www.barchart.com/futures/quotes/ZB*0/options?futuresOptionsView=split",
    "ZN": "https://www.barchart.com/futures/quotes/ZN*0/options?futuresOptionsView=split"
}

# =====================================================================
# INICIALIZAÇÃO
# =====================================================================

def iniciar_driver():
    """
    Inicia 1 único navegador para todos os scripts
    Reduz RAM e aumenta performance
    """
    try:
        print("🌐 Iniciando Selenium WebDriver (Compartilhado)...")
        options = EdgeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--log-level=3")
        options.add_argument("--disable-dev-shm-usage")  # Para servidor Linux
        options.add_argument("--no-sandbox")  # Para servidor
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        driver = webdriver.Edge(options=options)
        print("✅ Driver iniciado com sucesso (Compartilhado para tudo)\n")
        return driver
    except Exception as e:
        print(f"❌ ERRO ao iniciar Selenium: {e}")
        print("   Instale: pip install selenium")
        return None

# =====================================================================
# MÓDULO 1: IV (IMPLIED VOLATILITY)
# =====================================================================

def iv_get_data(driver, symbol, url):
    """Busca IV data para 1 ativo"""
    try:
        print(f"  [IV] {symbol}...", end="", flush=True)
        
        driver.get(url)
        time.sleep(4)  # Reduzido de 6 para 4 (estamos em servidor rápido)
        
        # Preço
        try:
            price_element = driver.find_element(By.CSS_SELECTOR, "span[data-field='last']")
            current_price = float(price_element.text.strip().replace(',', '').replace('$', ''))
        except:
            print(" ❌", flush=True)
            return None, None
        
        # Volatilidade
        try:
            vol_element = driver.find_element(By.CSS_SELECTOR, "span[data-field='percentChange']")
            vol_text = vol_element.text.strip().replace('%', '').replace(',', '')
            daily_vol = abs(float(vol_text)) / 100
            implied_volatility = daily_vol * math.sqrt(252)
            implied_volatility = max(0.05, min(0.50, implied_volatility))
        except:
            implied_volatility = 0.12
        
        print(f" ✓ {current_price:.0f}@{implied_volatility:.1%}", flush=True)
        return current_price, implied_volatility
        
    except Exception as e:
        print(f" ❌ {e}", flush=True)
        return None, None

def iv_calculate_bands(price, iv):
    """Calcula bandas"""
    daily_expected_move = price * iv * math.sqrt(1 / 365)
    upper_band_1 = price + daily_expected_move
    lower_band_1 = price - daily_expected_move
    return upper_band_1, lower_band_1

def iv_save_json(symbol, price, upper, lower):
    """Salva IV em JSON"""
    filepath = os.path.join(PASTA_OUTPUT, f"dados_iv_{symbol}.json")
    data = {
        "symbol": symbol,
        "timestamp": time.time(),
        "price": price,
        "upper_band_1": upper,
        "lower_band_1": lower
    }
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except:
        return False

def run_iv_engine(driver):
    """Loop IV (começa em 0s)"""
    print("\n" + "="*80)
    print("🔵 IV ENGINE - Offset 0s")
    print("="*80 + "\n")
    
    ciclo = 0
    while True:
        ciclo += 1
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] IV CICLO {ciclo}:")
        
        sucesso = 0
        for symbol, params in ATIVOS_IV.items():
            price, iv = iv_get_data(driver, symbol, params["url"])
            if price is not None:
                upper, lower = iv_calculate_bands(price, iv)
                if iv_save_json(symbol, price, upper, lower):
                    sucesso += 1
        
        print(f"  ✅ {sucesso}/{len(ATIVOS_IV)} sucesso\n")
        time.sleep(60)

# =====================================================================
# MÓDULO 2: GEX (GAMMA EXPOSURE)
# =====================================================================

def pdf(x):
    """Densidade de probabilidade"""
    return math.exp(-x**2 / 2) / math.sqrt(2 * math.pi)

def black_scholes_gamma(S, K, T, r, sigma):
    """Calcula Gamma"""
    try:
        if T <= 0 or sigma <= 0 or S <= 0: 
            return 0.0
        d1 = (math.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))
        gamma = pdf(d1) / (S * sigma * math.sqrt(T))
        return gamma
    except:
        return 0.0

def gex_get_price(driver, symbol):
    """Extrai preço spot"""
    try:
        selectors = ["span.last-change", "div.price-change", ".quote-price"]
        for sel in selectors:
            try:
                el = driver.find_element(By.CSS_SELECTOR, sel)
                txt = el.text.split()[0].strip()
                if txt and txt != "---": 
                    return float(txt.replace(',',''))
            except:
                continue
        return 0.0
    except:
        return 0.0

def gex_process(driver, symbol, url):
    """Processa GEX para 1 símbolo"""
    try:
        print(f"  [GEX] {symbol}...", end="", flush=True)
        
        driver.get(url)
        time.sleep(4)
        
        spot = gex_get_price(driver, symbol)
        if spot == 0:
            print(" ❌", flush=True)
            return None
        
        # Scroll para carregar strikes
        body = driver.find_element(By.TAG_NAME, "body")
        for _ in range(3):
            body.send_keys(Keys.PAGE_DOWN)
            time.sleep(0.2)
        
        # Parse tokens
        page_text = driver.find_element(By.TAG_NAME, "body").text
        tokens = page_text.split()
        
        data = []
        margin = spot * 0.15
        T_years = 1.0 / 365.0
        risk_free = 0.05
        iv_avg = 0.14 if symbol != "NQ" else 0.18
        
        for i in range(5, len(tokens)-5):
            t = tokens[i].replace(',', '')
            if not re.match(r'^\d{1,5}(\.\d{1,4})?$', t): 
                continue
            
            try:
                strike = float(t)
                if strike < (spot - margin) or strike > (spot + margin): 
                    continue
                
                def clean_float(val):
                    s = str(val).replace(',', '').replace('N/A', '').strip()
                    try: 
                        return float(s)
                    except: 
                        return 0.0
                
                c_oi = clean_float(tokens[i-2])
                c_vol = clean_float(tokens[i-3])
                p_oi = clean_float(tokens[i+3])
                p_vol = clean_float(tokens[i+2])
                
                if c_oi==0 and p_oi==0 and c_vol==0 and p_vol==0: 
                    continue
                
                gamma_unit = black_scholes_gamma(spot, strike, T_years, risk_free, iv_avg)
                call_gex = c_oi * gamma_unit * 100 * spot
                put_gex = p_oi * gamma_unit * 100 * spot
                net_gex_strike = call_gex - put_gex
                
                data.append({"strike": strike, "ng": net_gex_strike})
            except:
                continue
        
        if not data:
            print(" ⚠️ Sem strikes", flush=True)
            return None
        
        df = pd.DataFrame(data).drop_duplicates('strike').sort_values('strike')
        print(f" ✓ {len(df)} strikes", flush=True)
        
        return {
            "symbol": symbol,
            "spot": spot,
            "cw": df.loc[df['ng'].idxmax()]['strike'],
            "pw": df.loc[df['ng'].idxmin()]['strike']
        }
        
    except Exception as e:
        print(f" ❌ {e}", flush=True)
        return None

def gex_save(symbol, data):
    """Salva GEX em CSV"""
    if data is None:
        return False
    try:
        with open(f"{PASTA_GEX}\\GexData_{symbol}.csv", "w") as f:
            f.write(f"{data['cw']},{data['pw']},{data['spot']}")
        return True
    except:
        return False

def run_gex_engine(driver):
    """Loop GEX (começa em 30s delay)"""
    print("\n⏳ GEX aguardando 30 segundos para sincronizar...\n")
    time.sleep(30)
    
    print("="*80)
    print("🟠 GEX ENGINE - Offset 30s")
    print("="*80 + "\n")
    
    ciclo = 0
    while True:
        ciclo += 1
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] GEX CICLO {ciclo}:")
        
        sucesso = 0
        for symbol, url in ATIVOS_GEX.items():
            result = gex_process(driver, symbol, url)
            if result is not None:
                gex_save(symbol, result)
                sucesso += 1
        
        print(f"  ✅ {sucesso}/{len(ATIVOS_GEX)} sucesso\n")
        time.sleep(60)

# =====================================================================
# MÓDULO 3: VIX
# =====================================================================

def run_vix_engine(driver):
    """Loop VIX"""
    print("\n" + "="*80)
    print("🔴 VIX ENGINE")
    print("="*80 + "\n")
    
    ciclo = 0
    while True:
        ciclo += 1
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] VIX CICLO {ciclo}:")
        
        try:
            url = "https://www.barchart.com/indices/quotes/VIX"
            driver.get(url)
            time.sleep(3)
            
            price_element = driver.find_element(By.CSS_SELECTOR, "span[data-field='last']")
            vix_value = float(price_element.text.strip().replace(',', ''))
            
            # Salva JSON
            filepath = os.path.join(PASTA_OUTPUT, "vix_real_time.json")
            data = {
                "symbol": "VIX",
                "timestamp": time.time(),
                "value": vix_value
            }
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=4)
            
            print(f"  ✅ VIX: {vix_value:.2f}\n")
        except Exception as e:
            print(f"  ❌ Erro: {e}\n")
        
        time.sleep(60)

# =====================================================================
# MAIN
# =====================================================================

def main():
    """Orquestra tudo"""
    driver = iniciar_driver()
    if not driver:
        return
    
    try:
        print("="*80)
        print("🚀 TRADING ENGINE CONSOLIDADO - SERVIDOR")
        print("="*80)
        print(f"Pasta output: {PASTA_OUTPUT}")
        print(f"Iniciando 3 engines simultâneos...")
        print("="*80 + "\n")
        
        # Threads para cada módulo
        t1 = threading.Thread(target=run_iv_engine, args=(driver,), daemon=True)
        t2 = threading.Thread(target=run_gex_engine, args=(driver,), daemon=True)
        t3 = threading.Thread(target=run_vix_engine, args=(driver,), daemon=True)
        
        t1.start()
        t2.start()
        t3.start()
        
        # Aguarda infinitamente
        t1.join()
        t2.join()
        t3.join()
        
    except KeyboardInterrupt:
        print("\n[INFO] Servidor interrompido")
    finally:
        print("\n🔌 Fechando driver...")
        driver.quit()

if __name__ == "__main__":
    main()
