import streamlit as st
from openbb import obb
import pandas as pd

# 1. Configuração da Página
st.set_page_config(page_title="Dark Pool Monitor", page_icon="🕵️‍♂️", layout="centered")

st.title("🕵️‍♂️ Monitor Dark Pool")

# 2. Entrada do Usuário (para você poder mudar o ativo na tela)
ativo = st.text_input("Digite o Símbolo do Ativo:", value="SPY").upper()

if st.button("Buscar Dados"):
    with st.spinner(f"Consultando Dark Pools para {ativo}..."):
        try:
            # Tenta buscar os dados
            df = obb.equity.shorts.short_volume(symbol=ativo).to_dataframe()

            # Pega apenas a última data disponível
            ultimo_dado = df.iloc[-1]
            
            # Extrai as variáveis
            vol_total = float(ultimo_dado['total_volume'])
            vol_short = float(ultimo_dado['short_volume'])
            
            # CÁLCULO MÁGICO
            vol_comprador = vol_total - vol_short
            net_short = vol_short - vol_comprador
            porcentagem_short = (vol_short / vol_total) * 100

            # --- EXIBIÇÃO VISUAL (Substituindo os prints) ---
            
            st.subheader(f"📅 Data do Dado: {ultimo_dado.name}")
            
            # Criando colunas para métricas bonitas
            col1, col2, col3 = st.columns(3)
            
            col1.metric("Volume Total", f"{vol_total:,.0f}")
            col2.metric("Volume Short (Venda)", f"{vol_short:,.0f}")
            col3.metric("% Short", f"{porcentagem_short:.2f}%")
            
            st.divider() # Linha divisória
            
            # Exibindo o Net Short com destaque
            st.metric("⚖️ NET SHORT", f"{net_short:,.0f}", delta_color="inverse")
# Lógica de Decisão Melhorada (Níveis de Risco)
            if porcentagem_short >= 60:
                st.error(f"🚨 ALERTA CRÍTICO: PRESSÃO VENDEDORA EXTREMA ({porcentagem_short:.2f}%)")
                st.write("Dica: Possível exaustão de venda ou início de crash. Cuidado com longs.")
                
            elif 50 <= porcentagem_short < 60:
                st.warning(f"⚠️ ATENÇÃO: VENDA INSTITUCIONAL ALTA ({porcentagem_short:.2f}%)")
                st.write("Dica: Os 'tubarões' estão vendendo muito, mesmo que não seja extremo. O viés é de baixa.")
                
            elif porcentagem_short < 45:
                st.success(f"✅ SINAL: ALÍVIO NA VENDA / POSSÍVEL COMPRA ({porcentagem_short:.2f}%)")
                st.write("Dica: Pouca aposta na queda. O caminho para subir está mais livre.")
                
            else:
                st.info(f"😐 MERCADO NEUTRO / INDEFINIDO ({porcentagem_short:.2f}%)")

            # Mostra a tabela de dados brutos se quiser conferir
            with st.expander("Ver dados brutos"):
                st.dataframe(df.tail())

        except AttributeError:
            st.error("❌ ERRO CRÍTICO: O 'Motor' de dados não foi encontrado.")
            st.info("Dica: No terminal, rode: pip install openbb-stockgrid")
            
        except Exception as e:
            st.error(f"❌ Erro inesperado: {e}")