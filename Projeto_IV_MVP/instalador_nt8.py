import os
import shutil

# =====================================================================
# DEPLOY AUTOMATIZADO PARA O NINJATRADER 8 (MULTI-ATIVOS)
# =====================================================================

# 1. Os caminhos que você me forneceu
PASTA_NINJATRADER = r"C:\Users\alanb\OneDrive\Documentos\NinjaTrader 8\bin\Custom\Indicators"
PASTA_DADOS = r"C:\Users\alanb\Downloads\WebDriver\Projeto_IV_MVP"
NOME_ARQUIVO_CS = "MKImpliedVolatilityMVP.cs"

# 2. O Código C# completo como um bloco de texto (String)
CODIGO_CSHARP = f"""#region Using declarations
using System;
using System.IO;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
#endregion

namespace NinjaTrader.NinjaScript.Indicators
{{
    public class MKImpliedVolatilityMVP : Indicator
    {{
        // Pasta onde estão os arquivos de dados
        private string pastaBase = @"{PASTA_DADOS}";

        protected override void OnStateChange()
        {{
            if (State == State.SetDefaults)
            {{
                Description = @"Lê dados de IV do motor Python multi-ativos e plota bandas de Desvio Padrão.";
                Name = "MK Implied Volatility MVP";
                Calculate = Calculate.OnBarClose;
                IsOverlay = true;
                DisplayInDataBox = true;
                DrawOnPricePanel = true;

                AddPlot(new Stroke(Brushes.Red, 2), PlotStyle.Line, "Alvo IV Superior");
                AddPlot(new Stroke(Brushes.LimeGreen, 2), PlotStyle.Line, "Alvo IV Inferior");
            }}
        }}

        protected override void OnBarUpdate()
        {{
            if (CurrentBar < 1) return;

            try
            {{
                // Obtém o símbolo do gráfico atual (ex: ES, NQ, GC, etc)
                string symbol = this.Instrument.MasterInstrument.Name.Split(' ')[0];
                
                // Constrói o caminho do arquivo JSON para este ativo
                string jsonFilePath = Path.Combine(pastaBase, "dados_iv_" + symbol + ".json");

                if (File.Exists(jsonFilePath))
                {{
                    using (FileStream fs = new FileStream(jsonFilePath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                    using (StreamReader sr = new StreamReader(fs))
                    {{
                        string jsonContent = sr.ReadToEnd();
                        
                        double upper = ExtractValue(jsonContent, "\\"upper_band_1\\":");
                        double lower = ExtractValue(jsonContent, "\\"lower_band_1\\":");

                        if (upper > 0 && lower > 0)
                        {{
                            Values[0][0] = upper; 
                            Values[1][0] = lower; 
                        }}
                    }}
                }}
                else
                {{
                    // Se arquivo não existir, tenta avisar
                    if (CurrentBar == 1)
                        Print("Aviso: arquivo dados_iv_" + symbol + ".json não encontrado em " + pastaBase);
                }}
            }}
            catch (Exception e)
            {{
                // Silencia erros de leitura para não poluir log
            }}
        }}

        private double ExtractValue(string json, string key)
        {{
            try
            {{
                int startIndex = json.IndexOf(key);
                if (startIndex != -1)
                {{
                    startIndex += key.Length;
                    int endIndex = json.IndexOf(",", startIndex);
                    if (endIndex == -1) endIndex = json.IndexOf("}}", startIndex);
                    
                    string valStr = json.Substring(startIndex, endIndex - startIndex).Trim();
                    
                    double result;
                    if (double.TryParse(valStr, System.Globalization.NumberStyles.Any, System.Globalization.CultureInfo.InvariantCulture, out result))
                    {{
                        return result;
                    }}
                }}
            }}
            catch {{}}
            
            return 0;
        }}
    }}
}}
"""

def instalar_indicador():
    print("Iniciando processo de deploy...")
    
    # Verifica se a pasta do NinjaTrader existe
    if not os.path.exists(PASTA_NINJATRADER):
        print(f"[ERRO FATAL] A pasta de destino não foi encontrada: {PASTA_NINJATRADER}")
        print("Verifique se o OneDrive está sincronizado corretamente.")
        return

    # Caminho final do arquivo
    caminho_final = os.path.join(PASTA_NINJATRADER, NOME_ARQUIVO_CS)

    # Escreve o arquivo diretamente na pasta do NinjaTrader
    try:
        with open(caminho_final, "w", encoding="utf-8") as f:
            f.write(CODIGO_CSHARP)
        print(f"[SUCESSO] Código injetado com sucesso em:")
        print(f" -> {caminho_final}")
        print("\n=======================================================")
        print("PASSO FINAL (MANDATÓRIO):")
        print("1. Abra o NinjaTrader 8.")
        print("2. Vá em New > NinjaScript Editor.")
        print("3. Pressione a tecla F5 para compilar a biblioteca DLL.")
        print("=======================================================")
    except Exception as e:
        print(f"[ERRO] Falha ao injetar o arquivo: {e}")

if __name__ == "__main__":
    instalar_indicador()