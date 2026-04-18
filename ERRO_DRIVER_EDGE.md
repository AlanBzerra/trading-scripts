# Erro: msedgedriver não encontrado

## O Problema
O script Selenium não consegue encontrar o `msedgedriver.exe` que é necessário para controlar o navegador Edge.

### Causa
- O arquivo `msedgedriver.exe` não está instalado ou em uma localização acessível
- Selenium procura o driver em locais específicos ou na variável PATH do Windows
- Internet não disponível para usar webdriver-manager (baixa automaticamente)

## ✅ Solução: Instalar o Driver Edge Manualmente

### Opção 1: Download com acesso à Internet (RECOMENDADO)

**Passo 1:** Verifique a versão do seu Edge
```powershell
# No caso do seu sistema, versão é Edge 147
```

**Passo 2:** Acesse o site de downloads do Edge Chromium WebDriver
```
https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/
```

**Passo 3:** Baixe a versão correspondente (procure por "147" ou versão maior)
- A versão deve corresponder à sua versão do Edge
- Baixe para Windows (escolha a arquitetura: x64 ou x86)

**Passo 4:** Extraia o arquivo baixado
```powershell
# O arquivo será um .zip contendo msedgedriver.exe
Expand-Archive "C:\Downloads\edgedriver_win64.zip" -DestinationPath "C:\WebDriver"
```

**Passo 5:** Verifique se o arquivo está no lugar certo
```powershell
Test-Path "C:\WebDriver\msedgedriver.exe"
```
Deve retornar: `True`

### Opção 2: Se o Download não funcionar

Se você tiver acesso a outro computador com internet:

1. Baixe em outro PC em: https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/
2. Copie o arquivo `msedgedriver.exe` para um pendrive
3. Cole em `C:\WebDriver\msedgedriver.exe` no seu computador

### Opção 3: Adicionar à Variável PATH

Se preferir não criar a pasta `C:\WebDriver`:

1. Coloque o `msedgedriver.exe` em uma pasta de sua escolha
2. Adicione essa pasta à variável PATH do Windows:
   - Clique direito em Iniciar → Configurações
   - Procure por "Variáveis de Ambiente"
   - Clique em "Editar as variáveis de ambiente do sistema"
   - Em "Variáveis de Usuário", clique em "Novo"
   - Nome: `PATH`
   - Valor: `C:\sua_pasta_aqui`
   - Clique OK e reinicie o terminal

## 🔍 Como Verificar se Tudo Está Correto

Após instalar o driver, teste:

```powershell
# Ative a venv
& "C:\Users\alanb\Downloads\WebDriver\.venv\Scripts\Activate.ps1"

# Teste o script
python gex_profile_v7.py
```

Você deve ver:
```
--- INICIANDO ROBÔ DE GAMA ESTRUTURAL (B&S MODEL) ---
👻 Iniciando Driver V7 (GEX Real Engine)...
✅ Driver iniciado com sucesso!
```

## 📊 Tabela de Compatibilidade

| Edge Version | WebDriver Version |
|--------------|------------------|
| 147+         | 147+             |
| 146          | 146              |
| 145          | 145              |

Use: https://www.microsoft.com/edge para verificar sua versão do Edge

## ⚠️ Erros Comuns e Soluções

### Erro: "Port 4444 in use"
**Solução:** Feche o script anterior:
```powershell
Stop-Process -Name "msedge*" -Force
```

### Erro: "Permission denied"
**Solução:** O arquivo pode estar sem permissão:
```powershell
Unblock-File -Path "C:\WebDriver\msedgedriver.exe"
```

### Erro: "Different browser version"
**Solução:** Baixe exatamente a mesma versão do Edge que está instalada

## 🎯 Resumo Rápido

Se você não tem internet agora:
1. [ ] Pegue um computador/celular com internet
2. [ ] Acesse: https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/
3. [ ] Baixe a versão 147 (ou maior, x64)
4. [ ] Extraia em: `C:\WebDriver\msedgedriver.exe`
5. [ ] Volte e execute o script normalmente

---
**Última atualização:** 16/04/2026
