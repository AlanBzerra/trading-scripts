# � DOCUMENTAÇÃO COMPLETA: iv_engine_multi.py
## Motor de Volatilidade Implícita Barchart com Selenium WebDriver

---
## 📚 PARTE 0: BIBLIOTECAS INSTALADAS

Antes de entender o código, você precisa saber que instalamos essas bibliotecas no venv:

### 1. **Selenium** (A estrela! 🌟)
```bash
pip install selenium
```

**O que é?**
- Automação de navegador web
- Roda um navegador de verdade (Edge, Chrome, Firefox, etc)
- **Renderiza JavaScript** (isso é crítico!)
- Interage com pages dinâmicas (cliques, scroll, etc)

**Por que precisa?**
- Barchart CARREGA dados com JavaScript (AJAX)
- `requests` + BeautifulSoup = Não consegue capturar dados que vêm de JS
- Selenium = Simula um humano abrindo o navegador

**Como funciona:**
```
Script Python → Selenium → Edge/Chrome → Barchart.com
                ↓
           Renderiza JS
                ↓
           Extrai dados
                ↓
           Retorna ao Script
```

### 2. **json** (Nativo)
```python
import json
```
- Trabalha com arquivos `.json`
- **Formato**: Estruturado e legível
- Exemplo: `{"symbol": "ES", "price": 5234.50}`

### 3. **math** (Nativo)
```python
import math
```
- Funções matemáticas: `sqrt()`, `log()`
- Usamos `math.sqrt()` para raiz quadrada

### 4. **time** (Nativo)
```python
import time
```
- `time.sleep(6)` = Pausa o script
- `time.strftime()` = Formata hora
- `time.time()` = Hora em Unix timestamp

### 5. **os** (Nativo)
```python
import os
```
- Trabalha com pastas e caminhos
- `os.path.join()` = Junta caminho corretamente

### 6. **re** (Regex - Nativo)
```python
import re
```
- Procura padrões em texto (fallback)

### 7. **selenium.webdriver** (Instalado via pip)
```python
from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
```

---

## 🏗️ PARTE 1: IMPORTS E SETUP (Linhas 1-11)

```python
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
```

**Cada linha:**
1. `json` - Salvar arquivos JSON
2. `math` - Cálculos (sqrt, abs, etc)
3. `time` - Sleep, timestamps
4. `os` - Caminhos de arquivo
5. `webdriver` - O "piloto" do navegador
6. `EdgeOptions` - Configurações do Edge
7. `EdgeService` - Gerenciar processo Edge
8. `By` - Seletores CSS/XPath
9. `Keys` - Enviar teclas (PAGE_DOWN, Enter)
10. `re` - Regex para fallback

---

## 📍 PARTE 2: DICIONÁRIO ATIVOS (Linhas 13-34)

```python
ATIVOS = {
    "ES":   {"url": "https://www.barchart.com/futures/quotes/ES", "nome": "S&P 500 E-mini"},
    "MES":  {"url": "https://www.barchart.com/futures/quotes/MES", "nome": "S&P 500 Micro"},
    "NQ":   {"url": "https://www.barchart.com/futures/quotes/NQ", "nome": "Nasdaq 100 E-mini"},
    ...
}
```

**Uma estrutura:**
- Chave = Símbolo (ES, NQ, etc)
- Valor = Dicionário com URL e nome
- **11 ativos no total** (ES, MES, NQ, MNQ, YM, GC, CL, ZS, ZW, ZB, ZN)

---

## ⚙️ PARTE 3: FUNÇÃO iniciar_driver() (Linhas 36-56)

### O que faz?
Inicia um navegador Edge **invisível** (headless) controlado por Selenium.

```python
def iniciar_driver():
    """Inicia Selenium WebDriver para renderizar JavaScript do Barchart"""
    try:
        print("🌐 Iniciando Selenium WebDriver...")
        options = EdgeOptions()
```

**`EdgeOptions()`**
- Cria configurações para o navegador
- Sem isso, Edge abre visualmente

```python
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--log-level=3")
        options.add_argument("user-agent=Mozilla/5.0...")
```

| Argumentos | Função |
|-----------|--------|
| `--headless=new` | Edge roda **sem GUI** (invisível) |
| `--disable-gpu` | Desabilita GPU (mais rápido) |
| `--disable-extensions` | Sem plug-ins |
| `--log-level=3` | Silencioso |
| `user-agent=...` | Finge ser Chrome normal |

```python
        driver = webdriver.Edge(options=options)
        print("✅ Selenium iniciado com sucesso!\n")
        return driver
```

Retorna objeto `driver` para controlar o navegador.

---

## 🔍 PARTE 4: FUNÇÃO get_iv_data() (Linhas 58-117) - **A MAIS IMPORTANTE!**

### O que faz?
**BUSCA DADOS REAIS DO BARCHART** usando Selenium com JavaScript renderizado.

```python
def get_iv_data(driver, symbol, url):
    try:
        print(f"   [Buscando] {symbol}...")
        driver.get(url)
        time.sleep(6)
```

**Fluxo:**
1. `driver.get(url)` = Abre URL no browser invisível
2. `time.sleep(6)` = Aguarda 6 segundos (JS renderiza)

**Por que 6 segundos?**
- Barchart usa AJAX (dados carregam via JavaScript)
- 3 segundos = Insuficiente (404 errors)
- 6 segundos = Tempo suficiente para tudo carregar

### Renderização de JavaScript:
```
1. Browser recebe HTML (1s)
2. Browser carrega CSS (1s)
3. Browser executa JavaScript:
   ├─ Faz requisição AJAX para API
   ├─ Recebe dados JSON
   ├─ Manipula DOM
   ├─ Insere <span data-field='last'>5234.50</span>
   └─ Insere <span data-field='percentChange'>0.50%</span>
   (Total: ~4 segundos)
4. Script aguarda tudo isto via time.sleep(6)
```

### Extrair Preço (Linhas 73-88):

```python
        try:
            price_element = driver.find_element(By.CSS_SELECTOR, "span[data-field='last']")
            price_text = price_element.text.strip()
            current_price = float(price_text.replace(',', '').replace('$', ''))
```

**CSS Selector: `span[data-field='last']`**
- Procura elemento `<span>` que tenha atributo `data-field='last'`
- HTML real: `<span data-field='last' class='quote-last updated'>5234.50</span>`

**Processamento:**
1. `.text` = Extrai texto: `"5234.50"`
2. `.strip()` = Remove espaços: `"  5234.50  "` → `"5234.50"`
3. `.replace(',', '')` = Remove separador milhares: `"5,234.50"` → `"5234.50"`
4. `.replace('$', '')` = Remove dólar: `"$5234.50"` → `"5234.50"`
5. `float()` = Converte para número: `"5234.50"` → `5234.50`

### Extrair Volatilidade (Linhas 98-113):

```python
        vol_element = driver.find_element(By.CSS_SELECTOR, "span[data-field='percentChange']")
        vol_text = vol_element.text.strip().replace('%', '').replace(',', '')
        daily_vol = abs(float(vol_text)) / 100
        implied_volatility = daily_vol * math.sqrt(252)
```

**O que isto faz?**
1. Encontra `<span data-field='percentChange'>+0.50%</span>`
2. Extrai: `"+0.50%"`
3. Remove '%': `"+0.50"`
4. Converte: `abs(float("0.50")) = 0.50`
5. Divide por 100: `0.50 / 100 = 0.005` (0.5% em decimal)
6. **Anualiza**: `0.005 × sqrt(252) = 0.079` (7.9% ao ano)

**A Fórmula Mágica (Anualização):**
$$\text{IV Anualizada} = \text{Vol Diária} \times \sqrt{252}$$

| Vol Diária | IV Anualizada |
|-----------|--------------|
| 0.5% | 7.9% |
| 1.0% | 15.8% |
| 2.0% | 31.6% |

**Por que 252?**
- Mercado aberto 252 dias/ano (sem fins de semana/feriados)
- Volatilidade cresce com √tempo, não linear

```python
        implied_volatility = max(0.05, min(0.50, implied_volatility))
```

**Proteção contra erros:**
- Mínimo 5% (se ficar abaixo)
- Máximo 50% (se ultrapassar)
- Exemplo: se calcular 0.03 → vira 0.05; se calcular 0.80 → vira 0.50

---

## 📐 PARTE 5: FUNÇÃO calculate_bands() (Linhas 119-128)

### O que faz?
Calcula **bandas de desvio padrão** baseadas em volatilidade.

```python
def calculate_bands(price, iv):
    daily_expected_move = price * iv * math.sqrt(1 / 365)
    upper_band_1 = price + daily_expected_move
    lower_band_1 = price - daily_expected_move
    return upper_band_1, lower_band_1
```

**A Fórmula:**
$$\text{Movimento Esperado} = \text{Preço} \times \text{IV} \times \sqrt{\frac{1}{365}}$$

**Exemplo Completo:**
```
Preço = 5234.50
IV Anualizada = 0.13 (13%)
Movimento = 5234.50 × 0.13 × sqrt(1/365)
Movimento = 5234.50 × 0.13 × 0.0524
Movimento = 35.59 pontos

Banda Superior = 5234.50 + 35.59 = 5270.09
Banda Inferior = 5234.50 - 35.59 = 5198.91
```

**Interpretação:**
- 68% de probabilidade ES ficar entre 5198.91 - 5270.09 **HOJE**
- Se sair disso = Movimento inesperado (oportunidade?)

---

## 💾 PARTE 6: FUNÇÃO save_to_json() (Linhas 130-149)

### O que faz?
Salva dados em arquivo JSON para **NinjaTrader ler**.

```python
def save_to_json(symbol, price, upper, lower):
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
```

**Resultado (arquivo `dados_iv_ES.json`):**
```json
{
    "symbol": "ES",
    "timestamp": 1713373522.1234,
    "price": 5234.5,
    "upper_band_1": 5270.09,
    "lower_band_1": 5198.91
}
```

**O que é `timestamp`?**
- `1713373522.1234` = Segundos desde 1º Jan 1970
- Útil para saber exatamente quando foi coletado

---

## 🔄 PARTE 7: FUNÇÃO main() - LOOP PRINCIPAL (Linhas 151-213)

### Inicialização (Linhas 151-165):
```python
def main():
    driver = iniciar_driver()
    if not driver:
        return
    
    try:
        print("=" * 80)
        print("MOTOR DE VOLATILIDADE IMPLÍCITA - BARCHART REAL-TIME (SELENIUM)")
        print("=" * 80)
        print("⏱️  SINCRONIZADOR: IV Engine começa AGORA (offset 0s)")
        print("   GEX Profile aguarda 30s e começa depois")
```

**SINCRONIZAÇÃO:**
- IV Engine = inicia em 0s
- GEX Profile = aguarda 30s, depois inicia
- Resultado: ambos rodam a cada 60s mas em horários diferentes!

```
Timeline:
0-30s:   IV Engine ███ (rodando), GEX Profile ░░░ (esperando)
30-60s:  IV Engine ███ (continuando), GEX Profile ███ (agora roda)
60-90s:  IV Engine ░░░ (esperando), GEX Profile ███ (continuando)
```

### Loop Infinito (Linhas 167-213):

```python
        ciclo = 0
        while True:
            ciclo += 1
            timestamp = time.strftime("%H:%M:%S %d/%m/%Y")
            print(f"\n[{timestamp}] CICLO {ciclo}: Atualizando {len(ATIVOS)} ativos...\n")
```

Contador de ciclos + hora formatada.

```python
            sucesso = 0
            erro = 0
            
            for symbol, params in ATIVOS.items():
                price, iv = get_iv_data(driver, symbol, params["url"])
```

** loop sobre 11 ativos:**
- Para cada símbolo em ATIVOS
- Chama `get_iv_data()` que:
  1. Abre URL no Selenium
  2. Aguarda 6 segundos
  3. Extrai preço e volatility
  4. Retorna (price, iv)

```python
                if price is None or iv is None:
                    erro += 1
                    continue
                
                upper, lower = calculate_bands(price, iv)
                
                if save_to_json(symbol, price, upper, lower):
                    sucesso += 1
                else:
                    erro += 1
```

Se conseguir dados:
1. Calcula bandas
2. Salva em JSON
3. Incrementa contador

```python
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
```

Se tem sucesso: aguarda 60s  
Se nenhum: aguarda 30s e tenta de novo

```python
    except KeyboardInterrupt:
        print("\n[INFO] Motor interrompido pelo usuário")
    except Exception as e:
        print(f"[ERRO GERAL] {e}")
    finally:
        print("\n🔌 Fechando driver...")
        driver.quit()
```

`finally` sempre executa (fecha Edge), mesmo se erro.

---

## 🎬 PARTE 8: PONTO DE ENTRADA (Linhas 215-216)

```python
if __name__ == "__main__":
    main()
```

Executa `main()` só se rodar `python iv_engine_multi.py` diretamente.

---

## 📊 FLUXO COMPLETO VISUAL

```
INÍCIO
  ↓
[Selenium inicializa Edge invisível]
  ↓
LOOP infinito (a cada 60s):
  ├─ Registra hora
  ├─ Para cada dos 11 ativos:
  │  ├─ Selenium abre https://barchart.com/futures/quotes/ES
  │  ├─ Aguarda 6s (JavaScript renderiza)
  │  ├─ Extrai <span data-field='last'>5234.50</span>
  │  ├─ Extrai <span data-field='percentChange'>0.50%</span>
  │  ├─ Calcula:
  │  │   ├─ IV Anualizada = 0.5% × sqrt(252) = 7.9%
  │  │   ├─ Movimento Diário = 5234.50 × 0.079 × sqrt(1/365) = 35.59
  │  │   ├─ Banda Superior = 5234.50 + 35.59 = 5270.09
  │  │   └─ Banda Inferior = 5234.50 - 35.59 = 5198.91
  │  └─ Salva: dados_iv_ES.json
  │
  ├─ Mostra resumo: "11/11 sucesso"
  ├─ Aguarda 60 segundos (sincronizado com GEX)
  └─ REPETE
```

---

## ✅ CHECKLIST PÓS-LEITURA

- [ ] Entendi Selenium vs requests
- [ ] Sei por que precisa time.sleep(6)
- [ ] Entendi CSS Selector
- [ ] Conheço fórmula IV: `vol_diária × sqrt(252)`
- [ ] Conheço fórmula bandas: `Preço × IV × sqrt(1/365)`
- [ ] Entendi sincronização com GEX
- [ ] Sei onde JSONs são salvos
- [ ] Entendi try/except/finally
**O que mudou:**
- Antes: `"ES": {"base_price": 5100, "base_iv": 0.12}`
- Depois: `"ES": {"barchart_symbol": "ES", "nome": "...", "tipo": "futures"}`

**Por quê?**
- Não precisamos mais de `base_price` (Barchart nos dá!)
- Precisamos de `barchart_symbol` (nome no Barchart)
- Adicionamos `tipo` (para extensões futuras)

### 2.2 Ativos Disponíveis

```python
    "ES":   {"barchart_symbol": "ES", "nome": "S&P 500 E-mini", "tipo": "futures"},
    "MES":  {"barchart_symbol": "MES", "nome": "S&P 500 Micro", "tipo": "futures"},
    
    "NQ":   {"barchart_symbol": "NQ", "nome": "Nasdaq 100 E-mini", "tipo": "futures"},
    "MNQ":  {"barchart_symbol": "MNQ", "nome": "Nasdaq 100 Micro", "tipo": "futures"},
    
    "YM":   {"barchart_symbol": "YM", "nome": "Dow Jones E-mini", "tipo": "futures"},
```

**Removemos:**
- ❌ MYM (Micro Dow - não existe no Barchart)
- ❌ RTY (Russell 2000 - não existe)
- ❌ MRTY (Micro Russell - não existe)
- ❌ FDAX (DAX - erro 404)

**Mantemos:**
- ✅ ES, MES, NQ, MNQ, YM (testados)
- ✅ Commodities: GC, CL, ZS, ZW, ZB, ZN (todas 100% funcionam)

### 2.3 Headers para Barchart

```python
# Headers para evitar bloqueio do Barchart
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...'
}
```

**O que faz:**
- Barchart bloqueia requests sem User-Agent (parece bot)
- Fingir ser navegador Chrome: `Mozilla/5.0 ...`
- Resultado: Barchart serve os dados normalmente

**Sem isto:**
```
requests.get(url)  # ❌ → erro 403 (bloqueado)
```

**Com isto:**
```
requests.get(url, headers=HEADERS)  # ✅ → dados recebidos
```

---

## PARTE 3: FUNÇÃO get_iv_data() - O CORAÇÃO DO SISTEMA (Linhas 39-97)

### 3.1 Assinatura e Docstring

```python
def get_iv_data(symbol, barchart_symbol):
    """
    Busca dados REAIS do Barchart:
    - Preço atual em tempo real
    - Volatilidade histórica convertida em IV aproximada
    
    Retorna: (preço_atual, volatilidade_implícita)
    """
```

**Isso significa:**
- Função recebe 2 parâmetros: `symbol` (ex: ES), `barchart_symbol` (ex: ES)
- Retorna tupla com 2 valores: `(preço, IV)`
- Exemplo: `(5234.50, 0.1345)`

### 3.2 Try/Except Wrapper

```python
    try:
        # Todas as operações aqui
```

**Por quê?**
- Se Barchart cair, internet cair, qualquer erro → captura
- Sem isto, motor inteiro morre
- Com isto, pula erro e tenta próximo ativo

### 3.3 Construir URL

```python
        # 1. URL DO BARCHART PARA O SÍMBOLO
        url = f"https://www.barchart.com/futures/quotes/{barchart_symbol}/general"
        
        print(f"   [Buscando] {symbol} em {url}...")
```

**Análise:**
- `f-string` substitui `{barchart_symbol}` pela variável
- Exemplo com ES: `https://www.barchart.com/futures/quotes/ES/general`
- Exemplo com NQ: `https://www.barchart.com/futures/quotes/NQ/general`
- Print mostra o que está fazendo (debug)

### 3.4 Fazer HTTP Request

```python
        # 2. FAZER REQUEST
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
```

**Quebra linha por linha:**

| Código | O que faz |
|--------|-----------|
| `requests.get(url, ...)` | Faz HTTP GET para URL |
| `headers=HEADERS` | Usa headers com User-Agent |
| `timeout=10` | Se demorar >10s, desiste |
| `response.raise_for_status()` | Se status 404/500/etc, lança erro |

**Resultado:**
- Se sucesso: `response` contém HTML da página
- Se erro: Pula para `except` (captura erro)

### 3.5 Parse HTML

```python
        # 3. PARSE HTML
        soup = BeautifulSoup(response.content, 'html.parser')
```

**O que faz:**
- `response.content` = HTML bruto (~50KB de código)
- `BeautifulSoup()` = Transforma em árvore navegável
- `soup` = Objeto que podemos buscar elementos

**Analogi​a:**
```
HTML bruto = floresta desorganizada
BeautifulSoup = Mapa com todas as árvores mapeadas
soup.find() = Ir até árvore específica
```

### 3.6 Extrair Preço Atual

```python
        # 4. EXTRAIR PREÇO ATUAL
        # Procura por elementos com a classe que contém o preço
        price_element = soup.find('span', {'class': 'lastprice'})
        
        if not price_element:
            # Fallback: tenta encontrar em outro lugar
            price_element = soup.find('span', {'data-field': 'lastPrice'})
        
        if price_element:
            price_text = price_element.get_text(strip=True)
            current_price = float(price_text.replace(',', ''))
        else:
            print(f"   [ERRO] Não conseguiu extrair preço de {symbol}")
            return None, None
```

**Breakdown passo a passo:**

**Passo 1: Procurar elemento**
```python
price_element = soup.find('span', {'class': 'lastprice'})
```
- `soup.find()` = Procura HTML por tag + classe
- Procura: `<span class="lastprice">5234.50</span>`
- Se encontrar, coloca em `price_element`
- Se não, retorna `None`

**Passo 2: Fallback (plano B)**
```python
if not price_element:
    price_element = soup.find('span', {'data-field': 'lastPrice'})
```
- Se não achou na primeira: tenta outro atributo
- Barchart pode mudar HTML, isso protege

**Passo 3: Validar**
```python
if price_element:
    # Tem o elemento, processa
else:
    print(f"   [ERRO] Não conseguiu extrair preço de {symbol}")
    return None, None  # Retorna None, None (falhas)
```

**Passo 4: Converter String para Número**
```python
price_text = price_element.get_text(strip=True)
# Resultado: "5,234.50" (string com vírgula)

current_price = float(price_text.replace(',', ''))
# .replace(',', '') → "5234.50" (sem vírgula)
# float() → 5234.50 (número, não string!)
```

**Por que `replace(',')?`**
- Barchart usa `5,234.50` (formato americano)
- Python não converte strings com vírgula: `float("5,234.50")` ❌ erro
- Temos que remover: `float("5234.50")` ✅ funciona

### 3.7 Extrair e Calcular Volatilidade

```python
        # 5. EXTRAIR VOLATILIDADE (% Change ou usando histórico)
        # O Barchart mostra mudanças % que podemos usar como proxy de volatilidade
        vol_element = soup.find('span', {'data-field': 'percentChange'})
        
        if vol_element:
            vol_text = vol_element.get_text(strip=True)
            # Volatilidade diária aproximada (em decimal)
            daily_vol = abs(float(vol_text.replace('%', '').replace(',', '')) / 100)
```

**Quebra:**

1. **Procurar elemento**
   ```python
   vol_element = soup.find('span', {'data-field': 'percentChange'})
   # Procura: <span data-field="percentChange">+0.50%</span>
   ```

2. **Extrair texto**
   ```python
   vol_text = vol_element.get_text(strip=True)
   # Resultado: "+0.50%" (string)
   ```

3. **Limpar string**
   ```python
   vol_text.replace('%', '')  # "+0.50" (remove %)
   .replace(',', '')          # "+0.50" (remove vírgula if any)
   ```

4. **Converter para número**
   ```python
   float(...)  # +0.50 (número)
   / 100       # 0.005 (decimal)
   abs(...)    # 0.005 (sempre positivo)
   ```

**Resultado:** `daily_vol = 0.005` (mudança diária em decimal)

### 3.8 Anualizar Volatilidade

```python
            # Converter para IV anualizada: vol_diária * sqrt(252)
            implied_volatility = daily_vol * math.sqrt(252)
```

**Matemática:**
```
Volatilidade Anualizada = Vol Diária * sqrt(252 dias úteis / ano)

Exemplo:
daily_vol = 0.005 (0.5% diário)
sqrt(252) = 15.87

IV = 0.005 * 15.87 = 0.0794 = 7.94% anual
```

**Por que sqrt(252)?**
- Variância se acumula como raiz quadrada
- 252 = dias úteis nos mercados (365 - feriados)
- Padrão financeiro internacional

### 3.9 Limitar Valores

```python
            # Capping entre 0.05 (5%) e 0.50 (50%)
            implied_volatility = max(0.05, min(0.50, implied_volatility))
```

**Função de capping:**
```python
max(0.05, min(0.50, valor))
```

**Como funciona:**
1. `min(0.50, valor)` → Se > 50%, retorna 50% (tira máximo)
2. `max(0.05, ...)` → Se < 5%, retorna 5% (tira mínimo)
3. Se entre 5%-50%, retorna valor

**Tabela:**
| Input | Output | Razão |
|-------|--------|-------|
| 0.001 (0.1%) | 0.05 (5%) | Muito baixo |
| 0.08 (8%) | 0.08 (8%) | Normal |
| 0.25 (25%) | 0.25 (25%) | Normal |
| 0.60 (60%) | 0.50 (50%) | Crash do mercado |

### 3.10 Fallback e Log

```python
        print(f"   ✓ {symbol}: Preço={current_price:.2f} | IV={implied_volatility:.2%}")
        return current_price, implied_volatility
        
    except requests.exceptions.RequestException as e:
        print(f"   [ERRO REDE] {symbol}: {e}")
        return None, None
    except Exception as e:
        print(f"   [ERRO PARSE] {symbol}: {e}")
        return None, None
```

**Quebra:**

1. **Log de sucesso**
   ```python
   print(f"   ✓ {symbol}: Preço={current_price:.2f} | IV={implied_volatility:.2%}")
   ```
   - `.2f` = 2 casas decimais (5234.50)
   - `.2%` = 2 casas + sinal % (13.45%)
   - Resultado: `✓ ES: Preço=5234.50 | IV=13.45%`

2. **Return na sucesso**
   ```python
   return current_price, implied_volatility
   ```
   - Retorna tupla (2 valores)
   - Quem chamar recebe estes valores

3. **Captura erros de rede**
   ```python
   except requests.exceptions.RequestException as e:
   ```
   - Se URL 404, timeout, internet down, etc
   - `as e` = captura informação do erro em "e"

4. **Captura outros erros**
   ```python
   except Exception as e:
   ```
   - Qualquer otro erro não identificado
   - Fallback de segurança

---

## PARTE 4: FUNÇÃO calculate_bands() (Linhas 99-107)

```python
def calculate_bands(price, iv):
    """
    Calcula as bandas de desvio padrão baseadas na IV.
    Fórmula: Preço * IV * sqrt(1/365)
    """
    daily_expected_move = price * iv * math.sqrt(1 / 365)
    upper_band_1 = price + daily_expected_move
    lower_band_1 = price - daily_expected_move
    
    return upper_band_1, lower_band_1
```

**Explicação já feita antes, mas resumo:**

| Variável | Fórmula | Significado |
|----------|---------|-------------|
| `daily_expected_move` | `price * iv * sqrt(1/365)` | Movimento esperado hoje |
| `upper_band` | `price + move` | Teto esperado (68% prob) |
| `lower_band` | `price - move` | Piso esperado (68% prob) |

---

## PARTE 5: FUNÇÃO save_to_json() (Linhas 109-127)

```python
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
```

**Igual ao antes - sem mudanças!**

---

## PARTE 6: FUNÇÃO main() - LOOP PRINCIPAL (Linhas 129-177)

```python
def main():
    """
    Loop principal: Coleta dados REAIS do Barchart para todos os ativos
    """
    print("=" * 80)
    print("MOTOR DE VOLATILIDADE IMPLÍCITA - BARCHART REAL-TIME")
    print("=" * 80)
```

**Cabeçalho visual**

```python
    print(f"Ativos monitorados: {', '.join(ATIVOS.keys())}")
    print(f"Fonte de dados: Barchart.com (TEMPO REAL)")
    print(f"Salvando em: {PASTA_OUTPUT}")
    print("=" * 80)
    print()
```

**Informações iniciais**

```python
    while True:
```

**Loop infinito**

```python
        try:
            timestamp = time.strftime("%H:%M:%S %d/%m/%Y")
            print(f"\n[{timestamp}] Atualizando {len(ATIVOS)} ativos do Barchart...")
```

**Timestamp atual**

```python
            sucesso = 0
            erro = 0
            
            for symbol, params in ATIVOS.items():
                # 1. BUSCA DADOS REAIS DO BARCHART
                price, iv = get_iv_data(symbol, params["barchart_symbol"])
```

**Loop pelos ativos**
- Chama `get_iv_data()` com symbol e barchart_symbol
- Se BuscatchART de ES, passa ("ES", "ES")

```python
                if price is None or iv is None:
                    erro += 1
                    print(f"  ✗ {symbol:5} | [FALHA NA BUSCA]")
                    continue
```

**Tratamento de erro**
- Se `get_iv_data()` retornou `None` (erro)
- Incrementa `erro`
- Pula para próximo ativo (`continue`)

```python
                # 2. CALCULA BANDAS DE DESVIO PADRÃO
                upper, lower = calculate_bands(price, iv)
                
                # 3. SALVA EM JSON
                if save_to_json(symbol, price, upper, lower):
                    sucesso += 1
                else:
                    erro += 1
```

**Processa dados**
- Se preço/IV válidos: calcula bandas
- Salva em JSON
- Se `True`: incrementa sucesso
- Se `False`: incrementa erro

```python
            print(f"\n{'=' * 80}")
            print(f"RESULTADO: {sucesso} sucesso | {erro} erro | Próxima atualização em 60 segundos")
            print(f"{'=' * 80}\n")
            time.sleep(60)
```

**Resumo e espera**

```python
        except KeyboardInterrupt:
            print("\n[INFO] Motor interrompido pelo usuário")
            break
        except Exception as e:
            print(f"[ERRO GERAL] {e}")
            time.sleep(10)
```

**Tratamento de erros do loop**

---

## RESUMO VISUAL DO FLUXO

```
INÍCIO
  │
  ├─→ Mostrar cabeçalho
  │
  └─→ LOOP infinito a cada 60 seg:
       │
       ├─→ Para CADA ativo (ES, NQ, GC, etc):
       │    │
       │    ├─→ Chamar get_iv_data()
       │    │    │
       │    │    ├─→ Construir URL
       │    │    ├─→ requests.get()
       │    │    ├─→ BeautifulSoup parse
       │    │    ├─→ Extrair price
       │    │    ├─→ Extrair + anualizar IV
       │    │    └─→ Return (price, iv)
       │    │
       │    ├─→ calculate_bands(price, iv)
       │    │    └─→ Return (upper, lower)
       │    │
       │    ├─→ save_to_json()
       │    │    └─→ Salva dados_iv_SYMBOL.json
       │    │
       │    └─→ Incrementa sucesso/erro
       │
       ├─→ Mostra resumo: "12/12 sucesso"
       │
       └─→ Espera 60 segundos
```

---

## CHECKLIST DE COMPREENSÃO

- [ ] Como `f-string` funciona
- [ ] O que é `requests.get()`
- [ ] Por que usar `headers=HEADERS`
- [ ] Como `BeautifulSoup` faz parse
- [ ] `soup.find()` procura elementos HTML
- [ ] `.get_text()` extrai texto dentro de tags
- [ ] `.replace()` remove caracteres
- [ ] `float()` converte string em número
- [ ] Como anualizar volatilidade: `vol_dia * sqrt(252)`
- [ ] Try/except captura erros
- [ ] Loop `for symbol, params in dict.items()`
- [ ] Return tupla `(price, iv)`
- [ ] json.dump() escreve JSON

**Próximo:** Execute e veja dados REAIS do Barchart sendo coletados! 🚀
