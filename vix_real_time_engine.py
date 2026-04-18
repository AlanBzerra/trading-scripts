"""
VIX REAL-TIME ENGINE
Busca dados de VIX em tempo real e salva para NinjaTrader plotar

VIX = Índice de volatilidade do S&P 500 (Índice de Medo)
Não é futuro, é calculado em tempo real pelo CBOE

Fontes:
1. Barchart (preferida - tempo real, confiável)
2. Yahoo Finance (backup)
3. Alpha Vantage (backup)
"""

import json
import time
import os
from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
import re

PASTA_OUTPUT = r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP"

def iniciar_driver():
    """Inicia Selenium WebDriver"""
    try:
        print("🌐 Iniciando Selenium WebDriver (VIX)...")
        options = EdgeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--log-level=3")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        driver = webdriver.Edge(options=options)
        print("✅ Selenium iniciado com sucesso!\n")
        return driver
    except Exception as e:
        print(f"❌ ERRO ao iniciar Selenium: {e}")
        return None

def get_vix_barchart(driver):
    """
    Busca VIX da Barchart (FONTE PRINCIPAL)
    VIX = Índice de medo, calculado pelo CBOE em tempo real
    
    Interpretação:
    - VIX < 12: Mercado calmo
    - VIX 12-20: Normal
    - VIX 20-30: Preocupação
    - VIX 30-40: Medo
    - VIX > 40: Pânico total
    """
    try:
        print("   [Buscando] VIX (Barchart)...")
        
        # Barchart tem página do VIX
        url = "https://www.barchart.com/indices/quotes/VIX"
        driver.get(url)
        time.sleep(5)
        
        # Extrai preço do VIX
        try:
            price_element = driver.find_element(By.CSS_SELECTOR, "span[data-field='last']")
            vix_value = float(price_element.text.strip().replace(',', ''))
            print(f"   ✓ VIX: {vix_value:.2f}")
            return vix_value
        except:
            # Fallback: regex
            page_text = driver.find_element(By.TAG_NAME, "body").text
            match = re.search(r'Last[\s:]*(\d+[\d,.]*)', page_text)
            if match:
                vix_value = float(match.group(1).replace(',', ''))
                print(f"   ✓ VIX (regex): {vix_value:.2f}")
                return vix_value
            else:
                print("   ❌ Não conseguiu extrair VIX")
                return None
                
    except Exception as e:
        print(f"   ❌ Erro ao buscar VIX: {e}")
        return None

def get_vix_yahoo(driver):
    """
    Backup: Busca VIX do Yahoo Finance
    (Se Barchart falhar)
    """
    try:
        print("   [Tentando Backup] VIX (Yahoo)...")
        url = "https://finance.yahoo.com/quote/%5EVIX"
        driver.get(url)
        time.sleep(5)
        
        # Yahoo tem estrutura diferente
        try:
            price_element = driver.find_element(By.CSS_SELECTOR, "fin-streamer[data-symbol='^VIX'][data-field='regularMarketPrice']")
            vix_value = float(price_element.text.strip())
            print(f"   ✓ VIX (Yahoo): {vix_value:.2f}")
            return vix_value
        except:
            return None
            
    except Exception as e:
        print(f"   ❌ Erro Yahoo: {e}")
        return None

def save_vix_to_json(vix_value):
    """
    Salva VIX em JSON para NinjaTrader ler
    """
    filepath = os.path.join(PASTA_OUTPUT, "vix_real_time.json")
    
    data = {
        "symbol": "VIX",
        "description": "Índice de Medo (CBOE Volatility Index)",
        "timestamp": time.time(),
        "value": vix_value,
        "interpretation": get_vix_interpretation(vix_value)
    }
    
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        print(f"[ERRO] Falha ao salvar VIX: {e}")
        return False

def get_vix_interpretation(vix_value):
    """
    Retorna interpretação do VIX
    """
    if vix_value < 12:
        return "MUITO CALMO - Mercado sem medo"
    elif vix_value < 15:
        return "CALMO - Condições normais"
    elif vix_value < 20:
        return "NORMAL - Sem preocupação"
    elif vix_value < 30:
        return "PREOCUPAÇÃO - Atenção"
    elif vix_value < 40:
        return "MEDO - Cuidado!"
    else:
        return "PÂNICO - Mercado em crash"

def main():
    """
    Loop principal: Coleta VIX a cada 60 segundos
    """
    driver = iniciar_driver()
    if not driver:
        print("❌ Não foi possível iniciar o driver. Abortando.")
        return
    
    try:
        print("=" * 80)
        print("VIX REAL-TIME ENGINE - ÍNDICE DE MEDO DO S&P 500")
        print("=" * 80)
        print("Fonte: CBOE (Chicago Board Options Exchange)")
        print("Salvando em: " + PASTA_OUTPUT)
        print("=" * 80)
        print()
        
        ciclo = 0
        while True:
            ciclo += 1
            timestamp = time.strftime("%H:%M:%S %d/%m/%Y")
            print(f"\n[{timestamp}] CICLO {ciclo}: Atualizando VIX...\n")
            
            # Tenta Barchart
            vix_value = get_vix_barchart(driver)
            
            # Se falhar, tenta Yahoo
            if vix_value is None:
                vix_value = get_vix_yahoo(driver)
            
            if vix_value is not None:
                if save_vix_to_json(vix_value):
                    print(f"\n{'=' * 80}")
                    print(f"✅ VIX ATUALIZADO: {vix_value:.2f}")
                    print(f"   → {get_vix_interpretation(vix_value)}")
                    print(f"{'=' * 80}")
                    print(f"  Próxima atualização em 60 segundos...")
                else:
                    print("❌ Erro ao salvar")
            else:
                print("\n❌ Não conseguiu atualizar VIX!")
                print("  Tentando novamente em 30 segundos...")
                time.sleep(30)
                continue
            
            time.sleep(60)
            
    except KeyboardInterrupt:
        print("\n[INFO] Motor VIX interrompido pelo usuário")
    except Exception as e:
        print(f"[ERRO GERAL] {e}")
    finally:
        print("\n🔌 Fechando driver...")
        driver.quit()
        print("Done!")

if __name__ == "__main__":
    main()
