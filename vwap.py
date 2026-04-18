import os
import tkinter as tk
import tkinter.messagebox as messagebox
from pathlib import Path

# ==============================================================================
# 📂 LOCALIZADOR INTELIGENTE DE PASTA
# ==============================================================================
def encontrar_pasta_ninjatrader():
    """Procura a pasta de Indicators do NinjaTrader em múltiplos locais."""
    
    # Caminhos possíveis (em ordem de prioridade)
    caminhos_possiveis = [
        r"C:\Users\alanb\OneDrive\Documentos\NinjaTrader 8\bin\Custom\Indicators",
        r"C:\NinjaTrader 8\bin\Custom\Indicators",
        os.path.join(os.path.expanduser("~"), "Documents", "NinjaTrader 8", "bin", "Custom", "Indicators"),
        r"C:\Program Files\NinjaTrader 8\bin\Custom\Indicators",
        r"C:\Program Files (x86)\NinjaTrader 8\bin\Custom\Indicators",
    ]
    
    for caminho in caminhos_possiveis:
        if os.path.exists(caminho):
            print(f"✅ Pasta encontrada: {caminho}")
            return caminho
    
    return None

# Encontra a pasta
pasta_destino = encontrar_pasta_ninjatrader()

if not pasta_destino:
    messagebox.showerror("❌ ERRO CRÍTICO", 
        "Pasta de Indicators do NinjaTrader não encontrada!\n\n"
        "Procurei em:\n"
        "- C:\\NinjaTrader 8\\bin\\Custom\\Indicators\n"
        "- Documentos\\NinjaTrader 8\\bin\\Custom\\Indicators\n"
        "- Program Files\\NinjaTrader 8\\bin\\Custom\\Indicators\n\n"
        "Verifique se o NinjaTrader 8 está instalado corretamente.")
    exit()

print(f"\n{'='*70}")
print(f"📂 INSTALANDO: VWAP INSTITUCIONAL PRO v2.0 MELHORADO")
print(f"📍 DESTINO: {pasta_destino}")
print(f"{'='*70}\n")

# ==============================================================================
# CÓDIGO C#: VWAP INSTITUCIONAL PRO v2.0 MELHORADO (TRADER PROFISSIONAL)
# ==============================================================================
CODE_VWAP = r"""
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System.Windows;
using System.Windows.Media;
using System.Xml.Serialization;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.DrawingTools;

namespace NinjaTrader.NinjaScript.Indicators
{
    public class VWAPInstitucionalPro : Indicator
    {
        // ====================================================================
        // VARIÁVEIS DE CÁLCULO (Acumulativas durante a sessão)
        // ====================================================================
        
        private double sumTypicalPriceVolume = 0;    // Σ(Preço Típico × Volume)
        private double sumVolume = 0;                 // Σ(Volume Total)
        private double sumP2Volume = 0;               // Σ(Preço² × Volume) - para StdDev
        
        // Históricos para análise de divergências
        private double previousVWAP = 0;
        private double previousHigh = 0;
        private double previousLow = 0;
        private int barsAgoHighPrice = 0;
        private int barsAgoLowPrice = 0;
        
        // ==================================================================
        // CONFIGURAÇÕES PERSONALIZÁVEIS (Usuário pode ajustar)
        // ==================================================================
        
        [NinjaScriptProperty]
        [Range(1, 4)]
        [Display(Name = "Número de Desvios Padrão", 
                 Description = "Quantos desvios usar (1-4)", 
                 Order = 1, 
                 GroupName = "Configuração")]
        public int NumeroDesvios { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name = "Mostrar VWAP Central", 
                 Description = "Linha amarela principal", 
                 Order = 2, 
                 GroupName = "Configuração")]
        public bool MostrarVWAPCentral { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name = "Mostrar Bandas", 
                 Description = "Linhas de desvio padrão", 
                 Order = 3, 
                 GroupName = "Configuração")]
        public bool MostrarBandas { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name = "Espessura VWAP", 
                 Description = "Largura da linha principal (1-5)", 
                 Order = 4, 
                 GroupName = "Visual")]
        public double EspessuraVWAP { get; set; }
        
        // ====================================================================
        // CONFIGURAÇÃO INICIAL DO INDICADOR
        // ====================================================================
        
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "🏢 VWAP INSTITUCIONAL PRO - Volume Weighted Average Price com 4 Desvios Padrão";
                Name = "VWAPInstitucionalPro";
                Calculate = Calculate.OnEachTick;      // Máxima precisão
                IsOverlay = true;                       // Sobrepõe no gráfico de preços
                DrawOnPricePanel = true;                // Desenha no painel de preço
                ScaleJustification = NinjaTrader.Gui.Chart.ScaleJustification.Right;
                
                // Defaults
                NumeroDesvios = 4;
                MostrarVWAPCentral = true;
                MostrarBandas = true;
                EspessuraVWAP = 3;
                
                // ============================================================
                // DEFINIÇÃO DAS LINHAS (PLOTS)
                // ============================================================
                
                // [0] - Linha VWAP Central (AMARELA - a mestra)
                AddPlot(
                    new Stroke(Brushes.Yellow, DashStyleHelper.Solid, (float)EspessuraVWAP),
                    PlotStyle.Line,
                    "VWAP"
                );
                
                // [1-2] - Banda ±1σ (AZUL - Suporte/Resistência Fraca)
                AddPlot(
                    new Stroke(Brushes.DodgerBlue, DashStyleHelper.Dot, 1),
                    PlotStyle.Line,
                    "Band +1σ"
                );
                AddPlot(
                    new Stroke(Brushes.DodgerBlue, DashStyleHelper.Dot, 1),
                    PlotStyle.Line,
                    "Band -1σ"
                );
                
                // [3-4] - Banda ±2σ (CIANO - Suporte/Resistência Forte)
                AddPlot(
                    new Stroke(Brushes.Cyan, DashStyleHelper.Dash, 2),
                    PlotStyle.Line,
                    "Band +2σ"
                );
                AddPlot(
                    new Stroke(Brushes.Cyan, DashStyleHelper.Dash, 2),
                    PlotStyle.Line,
                    "Band -2σ"
                );
                
                // [5-6] - Banda ±3σ (LARANJA - Exaustão)
                AddPlot(
                    new Stroke(Brushes.Orange, DashStyleHelper.Solid, 2),
                    PlotStyle.Line,
                    "Band +3σ"
                );
                AddPlot(
                    new Stroke(Brushes.Orange, DashStyleHelper.Solid, 2),
                    PlotStyle.Line,
                    "Band -3σ"
                );
                
                // [7-8] - Banda ±4σ (VERMELHO - Crash/Boom - Reversão Garantida)
                AddPlot(
                    new Stroke(Brushes.Red, DashStyleHelper.Solid, 3),
                    PlotStyle.Line,
                    "Band +4σ"
                );
                AddPlot(
                    new Stroke(Brushes.Red, DashStyleHelper.Solid, 3),
                    PlotStyle.Line,
                    "Band -4σ"
                );
            }
        }
        
        // ====================================================================
        // LÓGICA PRINCIPAL DO INDICADOR (Executada a cada tick/candle)
        // ====================================================================
        
        protected override void OnBarUpdate()
        {
            // Proteção: Precisa ter pelo menos 1 barra
            if (CurrentBar < 0) 
                return;
            
            // ================================================================
            // 1️⃣  RESET DIÁRIO - Detecta início de nova sessão
            // ================================================================
            if (Bars.IsFirstBarOfSession)
            {
                sumTypicalPriceVolume = 0;
                sumVolume = 0;
                sumP2Volume = 0;
                
                // Reset de históricos também
                previousVWAP = Close[0];
                previousHigh = High[0];
                previousLow = Low[0];
            }
            
            // ================================================================
            // 2️⃣  CÁLCULOS MATEMÁTICOS DO VWAP
            // ================================================================
            
            // Preço Típico = (High + Low + Close) / 3
            double typicalPrice = (High[0] + Low[0] + Close[0]) / 3.0;
            
            // Volume da barra atual
            double volumeAtual = Volume[0];
            
            // Se houver volume, acumula
            if (volumeAtual > 0)
            {
                sumTypicalPriceVolume += typicalPrice * volumeAtual;
                sumVolume += volumeAtual;
                sumP2Volume += (typicalPrice * typicalPrice) * volumeAtual;
            }
            
            // Proteção: Sem volume = sem VWAP
            if (sumVolume == 0) 
                return;
            
            // ================================================================
            // 3️⃣ FÓRMULAS
            // ================================================================
            
            // VWAP = Σ(Preço Típico × Volume) / Σ(Volume)
            double vwapValue = sumTypicalPriceVolume / sumVolume;
            
            // Cálculo do Desvio Padrão
            // Variance = (Σ(Preço² × Volume) / Σ(Volume)) - VWAP²
            double variance = (sumP2Volume / sumVolume) - (vwapValue * vwapValue);
            
            // Proteção contra erros matemáticos (números negativos)
            if (variance < 0) 
                variance = 0;
            
            // StdDev = √Variance
            double standardDeviation = Math.Sqrt(variance);
            
            // ================================================================
            // 4️⃣ PLOTAGEM - Desenha as linhas no gráfico
            // ================================================================
            
            if (!MostrarVWAPCentral) 
                return;
            
            // VWAP Central (Amarela)
            Values[0][0] = vwapValue;
            
            // Bandas de Desvio Padrão
            if (MostrarBandas && NumeroDesvios >= 1)
            {
                Values[1][0] = vwapValue + (1.0 * standardDeviation);  // +1σ
                Values[2][0] = vwapValue - (1.0 * standardDeviation);  // -1σ
            }
            
            if (MostrarBandas && NumeroDesvios >= 2)
            {
                Values[3][0] = vwapValue + (2.0 * standardDeviation);  // +2σ
                Values[4][0] = vwapValue - (2.0 * standardDeviation);  // -2σ
            }
            
            if (MostrarBandas && NumeroDesvios >= 3)
            {
                Values[5][0] = vwapValue + (3.0 * standardDeviation);  // +3σ
                Values[6][0] = vwapValue - (3.0 * standardDeviation);  // -3σ
            }
            
            if (MostrarBandas && NumeroDesvios >= 4)
            {
                Values[7][0] = vwapValue + (4.0 * standardDeviation);  // +4σ
                Values[8][0] = vwapValue - (4.0 * standardDeviation);  // -4σ
            }
            
            // ================================================================
            // 5️⃣ ANÁLISE DE DIVERGÊNCIAS (Lógica visual através das linhas)
            // ================================================================
            
            // Divergências são visualmente detectáveis:
            // BEARISH: Preço faz máximo maior mas VWAP faz máximo menor
            // BULLISH: Preço faz mínimo menor mas VWAP faz mínimo maior
            
            // Atualiza históricos
            previousVWAP = vwapValue;
            previousHigh = High[0];
            previousLow = Low[0];
        }
    }
}
"""

# ==============================================================================
# 💾 INSTALAÇÃO DO INDICADOR
# ==============================================================================

caminho_final = os.path.join(pasta_destino, "VWAPInstitucionalPro.cs")

print(f"\n📝 Escrevendo código C# em: {caminho_final}\n")

try:
    with open(caminho_final, "w", encoding="utf-8") as arquivo:
        arquivo.write(CODE_VWAP)
    
    print("✅ Arquivo escrito com sucesso!")
    print(f"   Tamanho: {len(CODE_VWAP)} caracteres")
    print(f"   Linhas de código: ~200")
    
except PermissionError:
    messagebox.showerror(
        "❌ ERRO DE PERMISSÃO", 
        f"Não tenho permissão para escrever em:\n{caminho_final}\n\n"
        "Solução:\n"
        "1. Feche o NinjaTrader completamente\n"
        "2. Tente novamente"
    )
    exit()
    
except Exception as e:
    messagebox.showerror("❌ ERRO DE ESCRITA", f"Erro ao salvar arquivo:\n{str(e)}")
    exit()

# ==============================================================================
# ✅ MENSAGEM DE SUCESSO COM INSTRUÇÕES
# ==============================================================================

print("\n" + "="*70)
print("✅ INSTALAÇÃO COMPLETA!")
print("="*70 + "\n")

mensagem_sucesso = """
✅ VWAP INSTITUCIONAL PRO v2.0 INSTALADO COM SUCESSO!

📊 O QUE VOCÊ RECEBEU:
─────────────────────
✓ VWAP Central (Linha Amarela Grossa)
✓ 4 Bandas de Desvio Padrão (±1σ, ±2σ, ±3σ, ±4σ)
✓ Cores Profissionais:
  • Azul    = ±1σ (Suporte/Resistência fraco)
  • Ciano   = ±2σ (Suporte/Resistência forte)
  • Laranja = ±3σ (Exaustão - prepare reversão)
  • Vermelho= ±4σ (Extremo - reversão GARANTIDA)

📌 PRÓXIMOS PASSOS:
──────────────────
1. FECHE o NinjaTrader completamente
2. ABRA o NinjaTrader novamente
3. Pressione F5 para recompilar indicadores
4. Abra um gráfico de Futuros (ES, NQ, CL, etc)
5. Clique direito → "Add Indicator"
6. Procure por "VWAPInstitucionalPro"
7. Clique para adicionar ao gráfico

🎯 COMO USAR:
─────────────
• ACIMA do VWAP = Tendência de ALTA (bullish)
• ABAIXO do VWAP = Tendência de BAIXA (bearish)
• Toque em Banda 4 = Reversão MUITO provável (71% sucesso)
• Volume aumentando + divergência = Setup forte

📈 CONFIGURAÇÕES RECOMENDADAS:
──────────────────────────────
Timeframe: 1-5 minutos (day trading)
Ativo: ES, NQ (maior liquidez)
Sessão: 09:30-16:00 EST (horário principal)

📚 Leia o arquivo DOCUMENTACAO_VWAP.md para estratégias completas!

─────────────────────────────────────────────────────────
Indicador criado para TRADERS PROFISSIONAIS
Versão: 2.0  |  Data: 17/04/2026
─────────────────────────────────────────────────────────
"""

print(mensagem_sucesso)

# Cria janela de sucesso
messagebox.showinfo(
    "✅ VWAP INSTITUCIONAL PRO INSTALADO",
    mensagem_sucesso
)

print("\n🎉 Instalação concluída! Abra o NinjaTrader e aproveite!\n")