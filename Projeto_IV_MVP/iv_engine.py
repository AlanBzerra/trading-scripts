import json
import math
import time
import requests
import random

# =====================================================================
# MOTOR PYTHON DE VOLATILIDADE IMPLÍCITA - PROJETO MVP
# =====================================================================

def get_iv_data():
    """
    Função responsável por buscar a Volatilidade Implícita (IV) e o preço.
    Para este MVP inicial, vamos focar na lógica matemática e na geração do JSON.
    Depois refinamos o scraping complexo do Barchart para não sermos bloqueados.
    """
    # 1. DADOS SIMULADOS DA WEB (Substituiremos pelo scraping real do Barchart no futuro)
    # Suponha que o S&P 500 (ES) esteja em 5100 e a IV (Volatilidade Implícita) seja 12% (0.12)
    current_price = 5100.00 + random.uniform(-2, 2) # Simulando o preço mudando de leve
    implied_volatility = 0.12 # 12% de IV
    
    return current_price, implied_volatility

def calculate_bands(price, iv):
    """
    Calcula as bandas de desvio padrão baseadas na IV.
    Fórmula do Movimento Esperado Diário: Preço * IV * RaizQuadrada(1 / 365)
    """
    # Calculando o movimento esperado para 1 dia
    daily_expected_move = price * iv * math.sqrt(1 / 365)
    
    # Calculando as faixas superior e inferior (1 Desvio Padrão)
    upper_band_1 = price + daily_expected_move
    lower_band_1 = price - daily_expected_move
    
    return upper_band_1, lower_band_1

def save_to_json(price, upper, lower, filepath="dados_iv.json"):
    """
    Gera o arquivo JSON. É este arquivo que o NinjaTrader vai ler depois.
    """
    # Estrutura do Dicionário que será convertido em JSON
    data = {
        "timestamp": time.time(),
        "price": price,
        "upper_band_1": upper,
        "lower_band_1": lower
    }
    
    # Escrevendo no arquivo
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)
        
    print(f"[SUCESSO] Preço: {price:.2f} | Alvo Cima: {upper:.2f} | Alvo Baixo: {lower:.2f}")

def main():
    """
    Loop principal do motor. Ele vai rodar continuamente.
    """
    print("Iniciando o Motor de Volatilidade Implícita...")
    while True:
        try:
            # Pega os dados
            price, iv = get_iv_data()
            
            # Faz o cálculo matemático
            upper, lower = calculate_bands(price, iv)
            
            # Salva no arquivo para o NinjaTrader ler
            save_to_json(price, upper, lower)
            
            # Aguarda 60 segundos antes de atualizar de novo (para não tomar ban do site)
            print("Aguardando 60 segundos para a próxima atualização...\n")
            time.sleep(60)
            
        except Exception as e:
            print(f"[ERRO] Falha no motor: {e}")
            time.sleep(10) # Tenta de novo em 10 segundos se der erro

if __name__ == "__main__":
    main()