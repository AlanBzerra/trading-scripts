import json
import math
import time
import os
from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import re

# =====================================================================
# MOTOR PYTHON DE VOLATILIDADE IMPLÍCITA - BARCHART COM SELENIUM
# =====================================================================

# Mapeamento de símbolos com suas URLs reais do Barchart (com JS renderizado)
ATIVOS = {
    # Índices (E-minis)
    "ES":   {"url": "https://www.barchart.com/futures/quotes/ES", "nome": "S&P 500 E-mini"},
    "MES":  {"url": "https://www.barchart.com/futures/quotes/MES", "nome": "S&P 500 Micro"},
    
    "NQ":   {"url": "https://www.barchart.com/futures/quotes/NQ", "nome": "Nasdaq 100 E-mini"},
    "MNQ":  {"url": "https://www.barchart.com/futures/quotes/MNQ", "nome": "Nasdaq 100 Micro"},
    
    "YM":   {"url": "https://www.barchart.com/futures/quotes/YM", "nome": "Dow Jones E-mini"},
    
    # Commodities
    "GC":   {"url": "https://www.barchart.com/futures/quotes/GC", "nome": "Ouro (Gold)"},
    "CL":   {"url": "https://www.barchart.com/futures/quotes/CL", "nome": "Petróleo (Crude Oil)"},
    "ZS":   {"url": "https://www.barchart.com/futures/quotes/ZS", "nome": "Soja"},
    "ZW":   {"url": "https://www.barchart.com/futures/quotes/ZW", "nome": "Trigo"},
    
    # Bonds
    "ZB":   {"url": "https://www.barchart.com/futures/quotes/ZB", "nome": "US Bond 30-year"},
    "ZN":   {"url": "https://www.barchart.com/futures/quotes/ZN", "nome": "US Bond 10-year"},
}

PASTA_OUTPUT = r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP"

def iniciar_driver():
    """Inicia Selenium WebDriver para renderizar JavaScript do Barchart"""
    try:
        print("🌐 Iniciando Selenium WebDriver...")
        options = EdgeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-popup-blocking")
        options.add_argument("--log-level=3")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        driver = webdriver.Edge(options=options)
        print("✅ Selenium iniciado com sucesso!\n")
        return driver
    except Exception as e:
        print(f"❌ ERRO ao iniciar Selenium: {e}")
        print("   Solução: Mesmo processo do GEX Profile (msedgedriver.exe)")
        return None

def get_iv_data(driver, symbol, url):
    """
    Busca dados REAIS do Barchart usando Selenium (renderiza JavaScript)
    """
    try:
        print(f"   [Buscando] {symbol}...")
        
        # Acessar URL
        driver.get(url)
        
        # Esperar renderização (aumentado de 3 para 6 segundos)
        time.sleep(6)
        
        # EXTRAIR PREÇO ATUAL
        try:
            # Procura pelo preço "last" na página
            price_element = driver.find_element(By.CSS_SELECTOR, "span[data-field='last']")
            price_text = price_element.text.strip()
            current_price = float(price_text.replace(',', '').replace('$', ''))
        except:
            # Fallback: tenta encontrar por classe
            try:
                page_text = driver.find_element(By.TAG_NAME, "body").text
                # Regex para encontrar "Last: XXXX.XX"
                match = re.search(r'Last[\s:]*(\d+[\d,.]*)', page_text)
                if match:
                    current_price = float(match.group(1).replace(',', ''))
                else:
                    print(f"   [ERRO] Não conseguiu extrair preço de {symbol}")
                    return None, None
            except:
                print(f"   [ERRO] Falha ao buscar preço de {symbol}")
                return None, None
        
        # EXTRAIR VOLATILIDADE (% Change)
        try:
            # Procura por % de mudança
            vol_element = driver.find_element(By.CSS_SELECTOR, "span[data-field='percentChange']")
            vol_text = vol_element.text.strip().replace('%', '').replace(',', '')
            
            # Converte para decimal
            daily_vol = abs(float(vol_text)) / 100
            
            # Anualizar: vol_diária * sqrt(252)
            implied_volatility = daily_vol * math.sqrt(252)
            
            # Limitar entre 5% e 50%
            implied_volatility = max(0.05, min(0.50, implied_volatility))
            
        except:
            # Se não conseguir volatilidade, usa valor default
            print(f"   [AVISO] Volatilidade não encontrada para {symbol}, usando default 12%")
            implied_volatility = 0.12
        
        print(f"   ✓ {symbol}: Preço={current_price:.2f} | IV={implied_volatility:.2%}")
        return current_price, implied_volatility
        
    except Exception as e:
        print(f"   [ERRO] Falha ao processar {symbol}: {e}")
        return None, None

def calculate_bands(price, iv):
    """
    Calcula as bandas de desvio padrão baseadas na IV.
    Fórmula: Preço * IV * sqrt(1/365)
    """
    daily_expected_move = price * iv * math.sqrt(1 / 365)
    upper_band_1 = price + daily_expected_move
    lower_band_1 = price - daily_expected_move
    
    return upper_band_1, lower_band_1

def save_to_json(symbol, price, upper, lower):
    """
    Salva dados em arquivo JSON específico do ativo
    """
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
    except Exception as e:
        print(f"[ERRO] Falha ao salvar {symbol}: {e}")
        return False

def main():
    """
    Loop principal: Coleta dados REAIS do Barchart para todos os ativos
    SINCRONIZADO: IV Engine roda PRIMEIRO (offset 0), GEX Profile roda SEGUNDO (offset 30s)
    """
    driver = iniciar_driver()
    if not driver:
        print("❌ Não foi possível iniciar o driver. Abortando.")
        return
    
    try:
        print("=" * 80)
        print("MOTOR DE VOLATILIDADE IMPLÍCITA - BARCHART REAL-TIME (SELENIUM)")
        print("=" * 80)
        print(f"Ativos monitorados: {', '.join(ATIVOS.keys())}")
        print(f"Fonte de dados: Barchart.com (TEMPO REAL COM JAVASCRIPT)")
        print(f"Salvando em: {PASTA_OUTPUT}")
        print("="*80)
        print("⏱️  SINCRONIZADOR: IV Engine começa AGORA (offset 0s)")
        print("   GEX Profile aguarda 30s e começa depois")
        print("   Ciclo: ambos rodam a cada 60s, alternados")
        print("=" * 80)
        print()
        
        ciclo = 0
        while True:
            ciclo += 1
            timestamp = time.strftime("%H:%M:%S %d/%m/%Y")
            print(f"\n[{timestamp}] CICLO {ciclo}: Atualizando {len(ATIVOS)} ativos do Barchart...\n")
            
            sucesso = 0
            erro = 0
            
            for symbol, params in ATIVOS.items():
                # 1. BUSCA DADOS REAIS DO BARCHART (com Selenium)
                price, iv = get_iv_data(driver, symbol, params["url"])
                
                if price is None or iv is None:
                    erro += 1
                    continue
                
                # 2. CALCULA BANDAS DE DESVIO PADRÃO
                upper, lower = calculate_bands(price, iv)
                
                # 3. SALVA EM JSON
                if save_to_json(symbol, price, upper, lower):
                    sucesso += 1
                else:
                    erro += 1
            
            print(f"\n{'=' * 80}")
            print(f"✅ CICLO {ciclo}: {sucesso} sucesso | ❌ {erro} erro")
            print(f"{'=' * 80}")
            
            if sucesso > 0:
                print(f"✓ Arquivos JSON atualizados: {sucesso}")
                print(f"  Próxima atualização em 60 segundos...")
            else:
                print(f"⚠️ Nenhum ativo conseguiu ser atualizado!")
                print(f"  Tentando novamente em 30 segundos...")
                time.sleep(30)
                continue
            
            time.sleep(60)
            
    except KeyboardInterrupt:
        print("\n[INFO] Motor interrompido pelo usuário")
    except Exception as e:
        print(f"[ERRO GERAL] {e}")
    finally:
        print("\n🔌 Fechando driver...")
        driver.quit()
        print("Done!")

if __name__ == "__main__":
    main()
