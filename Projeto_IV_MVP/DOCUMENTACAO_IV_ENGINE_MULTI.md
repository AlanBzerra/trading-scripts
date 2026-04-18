# 🔬 DOCUMENTAÇÃO LINHA POR LINHA: iv_engine_multi.py

## ESTRUTURA DO ARQUIVO

Este arquivo tem 4 partes principais:
1. **Imports** (linhas 1-5)
2. **Dicionário de Ativos** (linhas 7-27)
3. **Funções auxiliares** (linhas 29-81)
4. **Loop Principal** (linhas 83-118)

---

## PARTE 1: IMPORTS (Linhas 1-5)

```python
import json       # Trabalhar com arquivos JSON
import math       # Funções matemáticas (sqrt)
import time       # Funções de tempo (sleep, strftime)
import random     # Gerar números aleatórios
import os         # Trabalhar com diretórios/caminhos
```

### O que cada import faz?

| Import | Usar para | Exemplo |
|--------|-----------|---------|
| `json` | Ler/escrever arquivos `.json` | `json.dump(dados, arquivo)` |
| `math` | Funções matemáticas | `math.sqrt(16)` → 4 |
| `time` | Parar script, pegar hora | `time.sleep(60)`, `time.strftime()` |
| `random` | Números aleatórios | `random.uniform(-0.005, 0.005)` |
| `os` | Trabalhar com pastas/arquivos | `os.path.join(pasta, arquivo)` |

---

## PARTE 2: DICIONÁRIO DE ATIVOS (Linhas 7-27)

```python
# Linha 7-8: Comentário explicativo
# Mapeamento de símbolos com seus parâmetros (Preço Base, IV típica)
ATIVOS = {
```

### O que é ATIVOS?
- **Tipo**: Dicionário em Python (tipo especial de dados)
- **Função**: Armazenar dados sobre TODOS os ativos em um lugar
- **Format**: `{ "chave": {dados}, "chave2": {dados2} }`

```python
    # Índices (E-minis)
    "ES":   {"base_price": 5100,   "base_iv": 0.12, "nome": "S&P 500 E-mini"},
```

**Quebra linha por linha:**
- `"ES"` = Chave do dicionário (símbolo do ativo)
- `{"base_price": 5100, ...}` = Dados do ES (um dicionário aninhado)
  - `base_price`: Preço base do ativo (ES está em ~5100)
  - `base_iv`: IV típica do ES (12% = 0.12)
  - `nome`: Descrição legível para humanos

**Por que 0.12 e não 12?**
- 0.12 = 12% em formato decimal
- Usado em cálculos matemáticos
- 0.12 * 100 = 12%

```python
    "MES":  {"base_price": 5100,   "base_iv": 0.12, "nome": "S&P 500 Micro"},
```

- `MES` = Versão micro (1/10 do tamanho) do ES
- Mesmo preço base, mas contrato menor
- Comum para traders iniciantes

```python
    "NQ":   {"base_price": 20000,  "base_iv": 0.15, "nome": "Nasdaq 100 E-mini"},
    "MNQ":  {"base_price": 20000,  "base_iv": 0.15, "nome": "Nasdaq 100 Micro"},
```

- NQ = Nasdaq 100 (tech stocks)
- Preço ~20x maior que ES (20000)
- IV = 15% (mais volátil que ES)
- MNQ = versão micro

```python
    "YM":   {"base_price": 43000,  "base_iv": 0.11, "nome": "Dow Jones E-mini"},
    "MYM":  {"base_price": 43000,  "base_iv": 0.11, "nome": "Dow Jones Micro"},
    
    "RTY":  {"base_price": 19500,  "base_iv": 0.14, "nome": "Russell 2000 E-mini"},
    "MRTY": {"base_price": 19500,  "base_iv": 0.14, "nome": "Russell 2000 Micro"},
```

- YM = Dow Jones 30 (blue chip companies)
- Mais caro ainda (43000!)
- RTY = Russell 2000 (small cap stocks)
- MRTY = versão micro

```python
    # Commodities
    "GC":   {"base_price": 2300,   "base_iv": 0.08, "nome": "Ouro (Gold)"},
```

- GC = Ouro (Gold Contract)
- Preço em dólares (2300/oz)
- IV = 8% (menos volátil que ações)

```python
    "CL":   {"base_price": 85,     "base_iv": 0.25, "nome": "Petróleo (Crude Oil)"},
```

- CL = Crude Oil (petróleo bruto)
- Preço em dólares por barril (~85)
- IV = 25% (MUITO VOLÁTIL!)

```python
    "ZS":   {"base_price": 1050,   "base_iv": 0.18, "nome": "Soja"},
    "ZW":   {"base_price": 530,    "base_iv": 0.20, "nome": "Trigo"},
```

- ZS = Soja (Soybean)
- ZW = Trigo (Wheat)
- Commodities agrícolas

```python
    # Bonds (Títulos de Governos)
    "ZB":   {"base_price": 120,    "base_iv": 0.06, "nome": "US Bond 30-year"},
    "ZN":   {"base_price": 108,    "base_iv": 0.07, "nome": "US Bond 10-year"},
```

- ZB = Títulos de 30 anos (longo prazo)
- ZN = Títulos de 10 anos (médio prazo)
- IV muito baixa (6-7%, menos volátil)

```python
    # Forex/DAX
    "FDAX": {"base_price": 18000,  "base_iv": 0.13, "nome": "DAX Alemanha"},
}  # Fecha o dicionário
```

- FDAX = DAX (índice alemão)
- Europeu, 18000 pontos

```python
PASTA_OUTPUT = r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP"
```

- `PASTA_OUTPUT` = Variável que armazena onde salvar os arquivos JSON
- `r"..."` = String "raw" (não interpreta barras invertidas)
- Sem `r`, `\U` seria interpretado como Unicode!

---

## PARTE 3: FUNÇÕES AUXILIARES (Linhas 29-81)

### FUNÇÃO 1: get_iv_data() (Linhas 29-42)

```python
def get_iv_data(symbol, base_price, base_iv):
    """
    Simula a coleta de dados reais de IV com variação realista
    """
```

- `def` = Define uma função
- `get_iv_data(symbol, base_price, base_iv)` = Nome e 3 parâmetros
- `"""..."""` = Docstring (documentação da função)

```python
    # Variação suave no preço (±0.5%)
    price_variation = base_price * random.uniform(-0.005, 0.005)
```

**O que faz?**
- `random.uniform(-0.005, 0.005)` = Número aleatório entre -0.5% e +0.5%
- `base_price * ...` = Multiplica pelo preço base
  - Ex: 5100 * 0.003 = 15.3 pontos de variação
- `price_variation` = Armazena este valor

**Por que ±0.5%?**
- Realista: você não espera 50% de movimento em 1 minuto
- Tradução: movimento pequeno e suave

```python
    current_price = base_price + price_variation
```

- Pega o preço base e adiciona a variação
- Ex: 5100 + 15.3 = 5115.3

```python
    # Variação na IV (±15% do valor)
    iv_variation = base_iv * random.uniform(-0.15, 0.15)
```

- Similar ao preço
- Mas IV varia mais: ±15% (não ±0.5%)
- Realismo: volatilidade muda rápido

```python
    implied_volatility = base_iv + iv_variation
```

- Pega IV base e adiciona variação

```python
    return current_price, implied_volatility
```

- `return` = Devolve dois valores
- Função termina aqui
- Quem chamar `get_iv_data()` recebe estes 2 valores

---

### FUNÇÃO 2: calculate_bands() (Linhas 44-51)

```python
def calculate_bands(price, iv):
    """
    Calcula as bandas de desvio padrão baseadas na IV.
    Fórmula: Preço * IV * sqrt(1/365)
    """
```

- Recebe preço e IV
- Retorna as bandas (superior e inferior)

```python
    daily_expected_move = price * iv * math.sqrt(1 / 365)
```

**Fórmula de Volatilidade Implícita:**
- `price` = Preço atual
- `iv` = Volatilidade Implícita (12% = 0.12)
- `math.sqrt(1 / 365)` = Raiz quadrada de (1 dia / 365 dias do ano)
  - `1 / 365` = 0.00274...
  - `sqrt(0.00274)` = 0.0524...
- Resultado = Movimento diário esperado

**Exemplo real:**
```
Preço = 5100
IV = 0.12 (12%)
Movimento = 5100 * 0.12 * sqrt(1/365)
Movimento = 5100 * 0.12 * 0.0524
Movimento = 32 pontos
```

```python
    upper_band_1 = price + daily_expected_move
    lower_band_1 = price - daily_expected_move
    
    return upper_band_1, lower_band_1
```

- Banda superior = Preço + movimento esperado
  - Ex: 5100 + 32 = 5132
- Banda inferior = Preço - movimento esperado
  - Ex: 5100 - 32 = 5068

**Interpretação:**
- 68% de probabilidade do preço ficar entre 5068-5132 (1 desvio padrão)
- Se sair disso = movimento inesperado (oportunidade de trade?)

---

### FUNÇÃO 3: save_to_json() (Linhas 53-73)

```python
def save_to_json(symbol, price, upper, lower):
    """
    Salva dados em arquivo JSON específico do ativo
    """
```

- Recebe símbolo e 3 valores numéricos

```python
    filepath = os.path.join(PASTA_OUTPUT, f"dados_iv_{symbol}.json")
```

- `os.path.join()` = Junta caminho de pasta com nome de arquivo
  - Automaticamente coloca `/` ou `\` certo no Windows/Mac/Linux
- `f"dados_iv_{symbol}.json"` = F-string com interpolação
  - `{symbol}` = Substitui pela variável
  - Ex: symbol="ES" → "dados_iv_ES.json"
- Resultado: `C:\...\dados_iv_ES.json`

```python
    data = {
        "symbol": symbol,
        "timestamp": time.time(),
        "price": price,
        "upper_band_1": upper,
        "lower_band_1": lower
    }
```

- Cria dicionário com os dados
- `time.time()` = Timestamp Unix (segundos desde 1970)
- Estrutura clara: todos os dados juntos

```python
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=4)
        return True
```

- `try:` = Tenta executar este bloco
- `with open(filepath, 'w') as f:` = Abre arquivo para escrita
  - `'w'` = Write (escrever)
  - `as f` = Chama arquivo de "f"
  - `with` = Fecha automaticamente depois
- `json.dump(data, f, indent=4)` = Escreve dados como JSON
  - `indent=4` = Formata bonito com 4 espaços
- `return True` = Indica sucesso

```python
    except Exception as e:
        print(f"[ERRO] Falha ao salvar {symbol}: {e}")
        return False
```

- `except:` = Se der erro, execute isto
- `Exception as e` = Captura qualquer erro em "e"
- `print(...)` = Mostra mensagem de erro
- `return False` = Indica falha

---

## PARTE 4: FUNÇÃO MAIN() - LOOP PRINCIPAL (Linhas 75-118)

### Inicialização (Linhas 75-86)

```python
def main():
    """
    Loop principal: coleta dados para TODOS os ativos simultaneamente
    """
    print("=" * 70)
    print("MOTOR DE VOLATILIDADE IMPLÍCITA - MULTI-ATIVOS")
    print("=" * 70)
```

- `"=" * 70` = Repete "=" 70 vezes
- Resultado: `======================================================================`
- Apenas visual, para ficar bonito

```python
    print(f"Ativos monitorados: {', '.join(ATIVOS.keys())}")
```

- `ATIVOS.keys()` = Pega todas as chaves do dicionário
  - Resultado: `['ES', 'MES', 'NQ', 'MNQ', ...]`
- `', '.join(...)` = Junta com vírgula e espaço
  - Resultado: `ES, MES, NQ, MNQ, ...`
- `f"..."` = F-string que mostra isto

```python
    print(f"Salvando em: {PASTA_OUTPUT}")
    print("=" * 70)
    print()
```

- Mostra onde estão salvando os arquivos
- Linha em branco `print()` para espaçar

### Loop Infinito (Linhas 88-119)

```python
    while True:
```

- `while True:` = Loop que roda para sempre
- Só sai com `Ctrl+C` ou `break`

```python
        try:
            timestamp = time.strftime("%H:%M:%S")
            print(f"[{timestamp}] Atualizando {len(ATIVOS)} ativos...")
```

- `time.strftime("%H:%M:%S")` = Formata hora atual
  - `%H` = Hora (0-23)
  - `%M` = Minuto (0-59)
  - `%S` = Segundo (0-59)
  - Resultado: "14:35:22"
- `len(ATIVOS)` = Quantos ativos tem (17)
- Output: `[14:35:22] Atualizando 17 ativos...`

```python
            sucesso = 0
```

- Contador de quantos ativos foram salvos com sucesso

```python
            for symbol, params in ATIVOS.items():
```

- **LOOP CRÍTICO**: Itera sobre cada ativo do dicionário
- `symbol` = Chave (ex: "ES")
- `params` = Dados (ex: {"base_price": 5100, ...})
- `.items()` = Pega chave E valor simultaneamente

```python
                # Coleta dados
                price, iv = get_iv_data(symbol, params["base_price"], params["base_iv"])
```

- Chama função `get_iv_data()`
- Passa:
  - `symbol` = símbolo do ativo
  - `params["base_price"]` = Acessa "base_price" dentro de params
  - `params["base_iv"]` = Acessa "base_iv" dentro de params
- Recebe: `price` e `iv` (2 valores)

```python
                # Calcula bandas
                upper, lower = calculate_bands(price, iv)
```

- Chama `calculate_bands()`
- Recebe bandas superior e inferior

```python
                # Salva JSON
                if save_to_json(symbol, price, upper, lower):
```

- Chama `save_to_json()`
- `if ...` = Se retornar True (sucesso)

```python
                    sucesso += 1
```

- `+=` = Incrementa (sucesso = sucesso + 1)
- Incrementa contador

```python
                    print(f"  ✓ {symbol:5} | Preço: {price:8.2f} | Cima: {upper:8.2f} | Baixo: {lower:8.2f}")
```

- ✓ = Símbolo de sucesso
- `{symbol:5}` = Alinha símbolo com 5 caracteres
- `{price:8.2f}` = Alinha preço com 8 dígitos, 2 casas decimais
- `2f` = "float com 2 casas"
- Exemplo: `  ✓ ES    | Preço:  5101.23 | Cima:  5132.45 | Baixo:  5069.01`

```python
            print(f"\n✓ {sucesso}/{len(ATIVOS)} ativos atualizados com sucesso")
```

- `\n` = Nova linha
- Mostra resumo: `✓ 17/17 ativos atualizados com sucesso`

```python
            print(f"Próxima atualização em 60 segundos...\n")
            time.sleep(60)
```

- `time.sleep(60)` = Para por 60 segundos
- Espera 60 segundos antes de próxima iteração

### Tratamento de Erros (Linhas 115-119)

```python
        except KeyboardInterrupt:
            print("\n[INFO] Motor interrompido pelo usuário")
            break
```

- `KeyboardInterrupt` = Usuário pressionou Ctrl+C
- `break` = Sai do loop (encerra programa)

```python
        except Exception as e:
            print(f"[ERRO] Falha geral no motor: {e}")
            time.sleep(10)
```

- `Exception` = Qualquer outro erro
- Mostra o erro
- Espera 10 segundos e tenta de novo

---

## PARTE 5: PONTO DE ENTRADA (Linhas 120-121)

```python
if __name__ == "__main__":
    main()
```

- `if __name__ == "__main__":` = "Se este arquivo for executado diretamente (não importado)"
- `main()` = Chama a função principal
- **Sem isto**, código não rodaria!

---

## RESUMO VISUAL DO FLUXO

```
INÍCIO
  ↓
Carregar ATIVOS (dicionário com 17 ativos)
  ↓
Mostrar cabeçalho (qual pasta, quantos ativos)
  ↓
LOOP infinito:
  ├─ Pega hora atual
  ├─ Para CADA ativo:
  │  ├─ Gera dados aleatórios variados
  │  ├─ Calcula bandas de volatilidade
  │  ├─ Salva em arquivo JSON específico
  │  └─ Mostra resultado (✓ ou erro)
  ├─ Mostra resumo (17/17 sucesso)
  ├─ Espera 60 segundos
  └─ REPETE

Se usuário pressionar Ctrl+C:
  → Para programa e mostra "Interrompido pelo usuário"
```

---

## CHECKLIST DE COMPREENSÃO

Após ler este documento, você deve entender:

- [ ] Para que serve cada import
- [ ] Como funciona um dicionário e `.items()`
- [ ] O que é `.join()` e `*` (repetição)
- [ ] F-strings com `{variavel}`
- [ ] Formatação de números: `.2f`, `:8`
- [ ] Try/except para capturar erros
- [ ] `with open()` para ler/escrever arquivos
- [ ] `json.dump()` para escrever JSON
- [ ] `time.strftime()` para formatar hora
- [ ] Loop infinito com `while True` e `break`
- [ ] `+=` para incremento
- [ ] Função `len()` para contar items

**Próximo passo**: Executar `python iv_engine_multi.py` e ver o output em tempo real!
