# 🚀 PROJETO IV MVP - O que faz cada arquivo?

## 📋 Visão Geral do Projeto

Este projeto cria um indicador de **Volatilidade Implícita (IV)** que:
- 🐍 **Python coleta dados** de IV do mercado
- 📄 **Salva em JSON** (intermediária)
- 📊 **NinjaTrader lê** o JSON e plota no gráfico

---

## 📂 Estrutura do Projeto

```
Projeto_IV_MVP/
├── iv_engine.py              ← Motor de Coleta (Python)
├── instalador_nt8.py         ← Deploy (instala no NT)
└── dados_iv.json             ← Arquivo intermediário (criado automaticamente)
```

---

## 🐍 Arquivo 1: `iv_engine.py` (O Motor)

### O que faz?

```
Este programa RODA CONTINUAMENTE e:

1. A CADA 60 SEGUNDOS:
   └─ Busca a Volatilidade Implícita (IV) do mercado
   
2. CALCULA as bandas de desvio padrão:
   └─ Upper Band = Preço + (IV × √(1/365))
   └─ Lower Band = Preço - (IV × √(1/365))
   
3. SALVA em arquivo JSON:
   └─ dados_iv.json (NinjaTrader vai ler isso)
```

### Componentes do `iv_engine.py`

#### 1️⃣ `get_iv_data()`
```python
def get_iv_data():
    # BUSCA o preço atual e a IV
    # Retorna: (preço, volatilidade%)
    
    # ATUALMENTE: Simulado (random)
    # DEPOIS: Será scraping do Barchart/Yahoo
```

**O que vai futuramente:**
- Scraping do site de IV (Barchart, etc)
- Trata erros de conexão
- Retry automático se falhar

#### 2️⃣ `calculate_bands(price, iv)`
```python
def calculate_bands(price, iv):
    # CÁLCULO MATEMÁTICO:
    # Movimento Diário = Preço × IV × √(1/365)
    
    # Resultado:
    # upper_band = price + movement
    # lower_band = price - movement
    
    # ESTES são seus ALVOS DE TRADING!
```

**Por exemplo:**
```
Preço: 5100
IV: 12% (0.12)
Movimento diário calculado: 5100 × 0.12 × √(1/365)
                          = 5100 × 0.12 × 0.0523
                          = ≈ 32 pontos

Upper Band: 5100 + 32 = 5132 (alvo de ALTA)
Lower Band: 5100 - 32 = 5068 (alvo de BAIXA)
```

#### 3️⃣ `save_to_json(price, upper, lower)`
```python
def save_to_json(price, upper, lower):
    # CRIA arquivo JSON com:
    {
        "timestamp": 1713398400,
        "price": 5100.50,
        "upper_band_1": 5132.20,
        "lower_band_1": 5068.80
    }
    
    # SALVA em: dados_iv.json
```

#### 4️⃣ `main()` - O Loop Principal
```python
def main():
    # RODA INFINITAMENTE:
    while True:
        1. Busca IV e preço
        2. Calcula bandas
        3. Salva JSON
        4. AGUARDA 60 SEGUNDOS
        5. Repete
```

### Como Executar?

```bash
# Terminal PowerShell em: Projeto_IV_MVP

python iv_engine.py

# Resultado esperado:
# [SUCESSO] Preço: 5102.34 | Alvo Cima: 5134.12 | Alvo Baixo: 5070.56
# Aguardando 60 segundos para a próxima atualização...
```

**⚠️ IMPORTANTE:** Este programa roda 24/7 enquanto está ligado!

---

## 🔧 Arquivo 2: `instalador_nt8.py` (O Deploy)

### O que faz?

```
Este programa EXECUTA UMA VEZ e:

1. LÊ o código C# (está dentro do Python como string)
2. ESCREVE o arquivo .cs em:
   C:\Users\alanb\OneDrive\Documentos\NinjaTrader 8\bin\Custom\Indicators\
3. PRONTO! NinjaTrader pode compilar
```

### Componentes do `instalador_nt8.py`

#### 1️⃣ Definição de Caminhos
```python
PASTA_NINJATRADER = r"C:\Users\alanb\OneDrive\Documentos\NinjaTrader 8\bin\Custom\Indicators"
CAMINHO_JSON = r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP\dados_iv.json"
NOME_ARQUIVO_CS = "MKImpliedVolatilityMVP.cs"
```

**Recomendação:** Estes caminhos estão corretos para seu setup!

#### 2️⃣ Código C# Embutido
```python
CODIGO_CSHARP = f"""
namespace NinjaTrader.NinjaScript.Indicators
{
    public class MKImpliedVolatilityMVP : Indicator
    {
        // Este indicador:
        // 1. LÊ o arquivo JSON a cada barra
        // 2. EXTRAI os valores (upper_band, lower_band)
        // 3. PLOTA no gráfico (linhas vermelha e verde)
    }
}
"""
```

#### 3️⃣ Função Principal
```python
def instalar_indicador():
    # Verifica se a pasta do NT existe
    # Escreve o arquivo .cs
    # Mostra instruções finais
```

### Como Executar?

```bash
# Terminal PowerShell em: Projeto_IV_MVP

python instalador_nt8.py

# Resultado esperado:
# [SUCESSO] Código injetado com sucesso em:
#  -> C:\Users\alanb\OneDrive\Documentos\NinjaTrader 8\bin\Custom\Indicators\MKImpliedVolatilityMVP.cs
# 
# =======================================================
# PASSO FINAL (MANDATÓRIO):
# 1. Abra o NinjaTrader 8.
# 2. Vá em New > NinjaScript Editor.
# 3. Pressione a tecla F5 para compilar a biblioteca DLL.
# =======================================================
```

**⚠️ IMPORTANTE:** Execute APENAS UMA VEZ!

---

## 📄 Arquivo 3: `dados_iv.json` (O Intermediário)

### O que é?

```json
{
    "timestamp": 1713398400,
    "price": 5100.50,
    "upper_band_1": 5132.20,
    "lower_band_1": 5068.80
}
```

### Como é criado?

1. `iv_engine.py` **cria/atualiza** este arquivo a cada 60 segundos
2. NinjaTrader **lê** este arquivo a cada barra

### Importante:

- ✅ Criado automaticamente por `iv_engine.py`
- ✅ **NÃO EDITE MANUALMENTE**
- ✅ Fica em: `C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP\dados_iv.json`

---

## 🔄 Fluxo Completo do Projeto

```
ETAPA 1: Setup (UMA VEZ)
═════════════════════════
python instalador_nt8.py
    ↓ Cria indicador no NT
    ↓
Abra NinjaTrader → F5 → Compila


ETAPA 2: Coleta (CONTÍNUO - 24/7)
═══════════════════════════════════
python iv_engine.py
    ↓ A cada 60 segundos:
    ↓
    ├─ Busca IV + Preço
    ├─ Calcula bandas
    └─ Salva dados_iv.json


ETAPA 3: Visualização (AUTOMÁTICA)
═══════════════════════════════════
NinjaTrader 8 com indicador adicionado
    ↓ A cada barra:
    ↓
    ├─ Lê dados_iv.json
    ├─ Extrai upper/lower
    └─ Plota no gráfico (linhas vermelha + verde)
```

---

## 🎯 SEU ERRO ESPECÍFICO

### ❌ O que você tentou:
```bash
python instalador_n18.py
```

### ✅ O correto é:
```bash
python instalador_nt8.py
```

**Diferença:**
- `n18` = Digitação ERRADA (não existe!)
- `nt8` = Correto (NT = NinjaTrader, 8 = versão 8)

---

## 🚀 Passo-a-Passo: Como Começar

### 1️⃣ PRIMEIRA VEZ (Setup)

```bash
# No PowerShell, na pasta Projeto_IV_MVP:

python instalador_nt8.py

# Resultado:
# [SUCESSO] Código injetado em MKImpliedVolatilityMVP.cs
```

Depois:
1. Abra NinjaTrader
2. Menu: New → NinjaScript Editor
3. Pressione F5

---

### 2️⃣ SEMPRE (Coleta de Dados)

```bash
# No PowerShell, MANTER RODANDO:

python iv_engine.py

# Resultado:
# [SUCESSO] Preço: 5102.34 | Alvo Cima: 5134.12 | Alvo Baixo: 5070.56
# Aguardando 60 segundos para a próxima atualização...
```

⚠️ **DEIXE RODANDO 24/7!** (ou pelo menos enquanto estiver operando)

---

### 3️⃣ NO NINJATRADER

1. Abra um gráfico (ES, NQ, qualquer ativo)
2. Clique direito → Add Indicator
3. Procure "MK Implied Volatility MVP"
4. Adicione
5. Você verá 2 linhas:
   - 🔴 Vermelha = Upper Band (alvo de ALTA)
   - 🟢 Verde = Lower Band (alvo de BAIXA)

---

## 📊 Exemplo de Uso

### Cenário Real

```
Preço atual: 5100 (ES)
IV: 12%
Bandas calculadas:
  - Upper: 5132 (alvo se subir)
  - Lower: 5068 (alvo se cair)

TRADING:
━━━━━━━
Comprei em 5100
├─ Stop Loss: 5065 (abaixo da lower band)
└─ Take Profit: 5132 (upper band)

Ganho potencial: 32 pontos
Risco: 35 pontos
Ratio: 0.9:1 (aceitável)
```

---

## ✅ Checklist Final

Antes de começar a usar:

- [ ] `iv_engine.py` está na pasta `Projeto_IV_MVP`?
- [ ] `instalador_nt8.py` está na pasta `Projeto_IV_MVP`? (não "n18"!)
- [ ] Executou `python instalador_nt8.py` com sucesso?
- [ ] Abriu NinjaTrader e compilou (F5)?
- [ ] Executou `python iv_engine.py` e está rodando?
- [ ] Indicador "MK Implied Volatility MVP" aparece no gráfico?
- [ ] 2 linhas (vermelha e verde) aparecem no gráfico?

**Se TODOS = SIM → Está funcionando!** ✅

---

**Criado:** 17/04/2026  
**Versão:** MVP (Minimum Viable Product)  
**Status:** Pronto para testes
