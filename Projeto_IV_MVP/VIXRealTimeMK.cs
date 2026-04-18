/*
================================================================================
VIX REAL-TIME PLOT - NinjaTrader 8 Indicator
================================================================================

Lê arquivo vix_real_time.json (gerado pelo vix_real_time_engine.py)
Plota a linha do VIX como um painel abaixo do gráfico

Interpretação:
- VIX < 15: Verde (Mercado calmo)
- VIX 15-20: Amarelo (Normal)
- VIX 20-30: Laranja (Preocupação)
- VIX > 30: Vermelho (Medo)
*/

using System;
using System.ComponentModel;
using System.IO;
using Newtonsoft.Json.Linq;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Indicators
{
    public partial class VIXRealTimeMK : Indicator
    {
        private string filePath = @"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP\vix_real_time.json";
        private double currentVIX = 0;
        private DateTime lastUpdate = DateTime.MinValue;
        private bool fileExists = false;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "VIX Real-Time Index (Índice de Medo)";
                Name = "VIX Real-Time MK";
                Calculate = Calculate.OnBarClose;
                IsOverlay = false;
                DisplayInDataBox = true;
                
                AddPlot(Brushes.White, "VIX Value");
                AddPlot(Brushes.LimeGreen, "Support 15");
                AddPlot(Brushes.Orange, "Warning 25");
                AddPlot(Brushes.Red, "Danger 40");
            }
            else if (State == State.Configure)
            {
                fileExists = File.Exists(filePath);
            }
        }

        protected override void OnBarUpdate()
        {
            // Tenta ler arquivo JSON a cada vela
            try
            {
                if (fileExists && File.Exists(filePath))
                {
                    // Lê arquivo
                    string json = File.ReadAllText(filePath);
                    JObject data = JObject.Parse(json);
                    
                    // Extrai valor do VIX
                    double vixValue = (double)data["value"];
                    string interpretation = (string)data["interpretation"];
                    
                    // Só atualiza se mudou
                    if (vixValue != currentVIX)
                    {
                        currentVIX = vixValue;
                        lastUpdate = DateTime.Now;
                        
                        // Log
                        Print($"[VIX] {currentVIX:F2} - {interpretation}");
                    }
                }
            }
            catch (Exception ex)
            {
                // Silencioso, tenta novamente na próxima vela
                //Print($"[VIX Error] {ex.Message}");
            }
            
            // Plota valores
            Plot0[0] = currentVIX;
            Plot1[0] = 15;  // Support line
            Plot2[0] = 25;  // Warning line
            Plot3[0] = 40;  // Danger line
            
            // Cor dinâmica
            if (currentVIX < 15)
            {
                PlotBrushes[0][0] = Brushes.LimeGreen;
            }
            else if (currentVIX < 20)
            {
                PlotBrushes[0][0] = Brushes.Yellow;
            }
            else if (currentVIX < 30)
            {
                PlotBrushes[0][0] = Brushes.Orange;
            }
            else
            {
                PlotBrushes[0][0] = Brushes.Red;
            }
        }

        public override bool IsIndicatorPanel => true;
    }
}

#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
    public partial class Indicator : NinjaTrader.Cbi.Indicator { }
}

#endregion
