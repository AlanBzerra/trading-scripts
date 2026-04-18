import os
import tkinter.messagebox as messagebox

# ==============================================================================
# 📂 LOCALIZADOR INTELIGENTE DE PASTA
# ==============================================================================
caminhos = [
    r"C:\Users\alanb\OneDrive\Documentos\NinjaTrader 8\bin\Custom\Indicators",
    r"C:\NinjaTrader 8\bin\Custom\Indicators",
    os.path.join(os.path.expanduser("~"), "Documents", "NinjaTrader 8", "bin", "Custom", "Indicators")
]
pasta_destino = ""
for p in caminhos:
    if os.path.exists(p):
        pasta_destino = p
        break

if not pasta_destino:
    messagebox.showerror("❌ ERRO CRÍTICO", 
        "Pasta de Indicators do NinjaTrader não encontrada!\n\n"
        "Procurei em:\n"
        "- C:\\Users\\alanb\\OneDrive\\Documentos\\NinjaTrader 8\\bin\\Custom\\Indicators\n"
        "- C:\\NinjaTrader 8\\bin\\Custom\\Indicators\n"
        "- Documentos\\NinjaTrader 8\\bin\\Custom\\Indicators\n\n"
        "Verifique se o NinjaTrader 8 está instalado corretamente.")
    exit()

print(f"\n{'='*70}")
print(f"📂 INSTALANDO: DELTA CUMULATIVE PRO v2.0 (PROFISSIONAL)")
print(f"📍 DESTINO: {pasta_destino}")
print(f"{'='*70}\n")

# ==============================================================================
# CÓDIGO C#: DELTA CUMULATIVE PRO v2.0 (PROFISSIONAL + FOOTPRINT COMPATÍVEL)
# ==============================================================================
CODE_DELTA = r"""
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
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
    public class DeltaCumulativePro : Indicator
    {
        // ====================================================================
        // VARIÁVEIS DE CÁLCULO
        // ====================================================================
        private double sessionDelta = 0;           // Delta acumulado da sessão
        private double barDelta = 0;               // Delta da barra atual
        
        // ====================================================================
        // CONFIGURAÇÕES PERSONALIZÁVEIS
        // ====================================================================
        
        [NinjaScriptProperty]
        [Display(Name = "Tipo de Visualização", 
                 Description = "Line = Linha continuada | Histogram = Histograma flutuante", 
                 Order = 1, 
                 GroupName = "Configuração")]
        public string TipoVisualizacao { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name = "Escala Delta", 
                 Description = "Multiplicador para visibilidade (1, 10, 100, 1000)", 
                 Order = 2, 
                 GroupName = "Configuração")]
        public int EscalaDelta { get; set; }
        
        [NinjaScriptProperty]
        [XmlIgnore]
        [Display(Name = "Cor Delta Positivo", Order = 3, GroupName = "Cores")]
        public Brush CorPositivo { get; set; }
        
        [NinjaScriptProperty]
        [XmlIgnore]
        [Display(Name = "Cor Delta Negativo", Order = 4, GroupName = "Cores")]
        public Brush CorNegativo { get; set; }
        
        [Browsable(false)]
        public string CorPositivoSerialize 
        { 
            get { return Serialize.BrushToString(CorPositivo); } 
            set { CorPositivo = Serialize.StringToBrush(value); } 
        }
        
        [Browsable(false)]
        public string CorNegativoSerialize 
        { 
            get { return Serialize.BrushToString(CorNegativo); } 
            set { CorNegativo = Serialize.StringToBrush(value); } 
        }
        
        // ====================================================================
        // CONFIGURAÇÃO INICIAL DO INDICADOR
        // ====================================================================
        
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "🔴🟢 DELTA CUMULATIVE PRO v2.0 - Fluxo de Agressão (Compatível com Footprint)";
                Name = "DeltaCumulativePro";
                Calculate = Calculate.OnEachTick;
                IsOverlay = false;
                DrawOnPricePanel = false;
                
                // Defaults
                TipoVisualizacao = "Line";
                EscalaDelta = 100;
                CorPositivo = Brushes.DodgerBlue;
                CorNegativo = Brushes.Red;
                
                // PLOT: Linha contínua de Delta (visível em qualquer timeframe/footprint)
                AddPlot(new Stroke(Brushes.Gray, DashStyleHelper.Solid, 2), PlotStyle.Line, "SessionDelta");
                AddLine(Brushes.DarkGray, 0, "ZeroLine");
            }
            else if (State == State.Configure)
            {
                // CRUCIAL: Precisamos de dados de TICK para calcular agressão
                AddDataSeries(BarsPeriodType.Tick, 1);
            }
        }
        
        // ====================================================================
        // LÓGICA PRINCIPAL: CÁLCULO DO DELTA
        // ====================================================================
        
        protected override void OnBarUpdate()
        {
            // Reset no início da sessão
            if (Bars.IsFirstBarOfSession)
            {
                sessionDelta = 0;
                barDelta = 0;
            }
            
            // Plot o valor acumulado (escalonado para visibilidade)
            Values[0][0] = sessionDelta / EscalaDelta;
            
            // Cor dinâmica baseada no delta
            if (sessionDelta >= 0)
                PlotBrushes[0][0] = CorPositivo;
            else
                PlotBrushes[0][0] = CorNegativo;
        }
        
        // ====================================================================
        // MOTOR REAL: ANÁLISE DE AGRESSÃO A CADA TICK
        // ====================================================================
        
        protected override void OnMarketData(MarketDataEventArgs e)
        {
            // Só processa transações reais (Last Price)
            if (e.MarketDataType != MarketDataType.Last) 
                return;
            
            double price = e.Price;
            long volume = e.Volume;
            bool isBuy = false;
            
            // ================================================================
            // LÓGICA DE AGRESSÃO: Quem agrediu? (Comprador ou Vendedor?)
            // ================================================================
            
            if (price >= e.Ask)
            {
                // Preço no Ask ou acima = COMPRADOR agressivo
                isBuy = true;
            }
            else if (price <= e.Bid)
            {
                // Preço no Bid ou abaixo = VENDEDOR agressivo
                isBuy = false;
            }
            else
            {
                // Preço ficou no spread = Usa regra de TickUp/TickDown
                // Compara com o preço anterior
                if (BarsInProgress == 0 && CurrentBar > 0)
                    isBuy = (price >= Close[0]);
                else
                    return; // Ignora ticks duvidosos
            }
            
            // ================================================================
            // ATUALIZA O DELTA
            // ================================================================
            
            if (isBuy)
                sessionDelta += volume;  // Compradores ganham volume
            else
                sessionDelta -= volume;  // Vendedores ganham volume
            
            // Atualiza também o delta da barra atual
            barDelta = isBuy ? volume : -volume;
        }
        
        // ================================================================
        // ANÁLISE E INTERPRETAÇÃO DO DELTA
        // ================================================================
        
        /// <summary>
        /// Retorna a interpretação do Delta atual
        /// </summary>
        public string GetDeltaInterpretacao()
        {
            if (sessionDelta > 10000) return "🔵 COMPRA EXTREMA";
            if (sessionDelta > 5000) return "🔵 COMPRA FORTE";
            if (sessionDelta > 1000) return "🔵 COMPRA";
            if (sessionDelta > 0) return "🔵 Toque de COMPRA";
            if (sessionDelta < -10000) return "🔴 VENDA EXTREMA";
            if (sessionDelta < -5000) return "🔴 VENDA FORTE";
            if (sessionDelta < -1000) return "🔴 VENDA";
            if (sessionDelta < 0) return "🔴 Toque de VENDA";
            return "⚪ NEUTRO";
        }
    }
}
"""

caminho_final = os.path.join(pasta_destino, "DeltaCumulativePro.cs")
try:
    with open(caminho_final, "w", encoding="utf-8") as f:
        f.write(CODE_DELTA)
    print("✅ DeltaCumulativePro Instalado!")
except Exception as e:
    messagebox.showerror("Erro", str(e))
    exit()

messagebox.showinfo("Sucesso", "✅ DELTA CUMULATIVE PRO INSTALADO!\n\nEste indicador mostra o saldo de agressão do dia.\n\n👉 Aperte F5 no NinjaTrader.\n👉 Adicione ao gráfico (ele vai aparecer num painel novo embaixo).")