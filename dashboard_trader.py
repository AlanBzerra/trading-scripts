import os
import csv
from datetime import datetime
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import graphviz

# --- INICIALIZAÇÃO DA MEMÓRIA (Deve vir logo após os imports) ---
if 'dados_backtest' not in st.session_state:
    st.session_state.dados_backtest = None

# Configuração da Página
st.set_page_config(
    page_title="Quant Trader OS | $100k Plan",
    layout="wide",
    page_icon="🦅"
)

# Estilo CSS Personalizado (Modo Dark/Pro)
st.markdown("""
<style>
    .big-font { font-size:20px !important; }
    .metric-card { background-color: #1e1e1e; padding: 15px; border-radius: 10px; border: 1px solid #333; }
    h1 { color: #00FF7F; }
    h2 { color: #00CED1; }
    h3 { color: #FFD700; }
</style>
""", unsafe_allow_html=True)

# Título Principal
st.title("🦅 QUANT TRADER OS: Rumo aos $100k/Mês")
st.markdown("---")

# Barra Lateral de Navegação
menu = st.sidebar.radio(
    "Navegação Mestra",
    ["💰 Planejamento $100k", "🧪 Auditor de Backtest",
        "🧠 Mapa Mental & Decisão", "📝 Rotina Diária", "🛡️ Gestão de Risco"]
)

# ==============================================================================
# 1. PLANEJAMENTO FINANCEIRO (A MATEMÁTICA DOS $100K)
# ==============================================================================
if menu == "💰 Planejamento $100k":
    st.header("1. Engenharia Reversa da Meta ($100k/Mês)")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("⚙️ Parâmetros da Mesa")
        tamanho_conta = st.selectbox("Tamanho da Conta (Prop Firm)", [
                                     50000, 100000, 150000, 200000, 300000])
        split_lucro = st.slider("Profit Split (%)", 70, 100, 80) / 100

    with col2:
        st.subheader("📊 Sua Performance")
        meta_mensal_porcento = st.slider(
            "Meta Média Mensal (%)", 1.0, 10.0, 4.0, 0.5)

    lucro_por_conta = tamanho_conta * \
        (meta_mensal_porcento / 100) * split_lucro

    with col3:
        st.subheader("🎯 O Objetivo")
        meta_final = st.number_input(
            "Meta de Renda Mensal ($)", value=100000, step=10000)

        contas_necessarias = meta_final / lucro_por_conta

        st.metric(label="Lucro Líquido por Conta",
                  value=f"${lucro_por_conta:,.2f}")
        st.metric(label="Contas Necessárias",
                  value=f"{contas_necessarias:.1f} (Arredonde para {int(contas_necessarias)+1})")
    st.markdown("---")

    # Gráfico de Evolução
    st.subheader("📈 Curva de Crescimento do Império")
    meses = list(range(1, 13))

    progresso_contas = []
    renda_mensal = []
    contas_atuais = 2

    for m in meses:
        if m % 2 == 0 and contas_atuais < (int(contas_necessarias)+2):
            contas_atuais += 2
        progresso_contas.append(contas_atuais)
        renda_mensal.append(contas_atuais * lucro_por_conta)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=meses,
        y=renda_mensal,
        name='Renda Mensal ($)',
        marker_color='#00FF7F',
        text=[f"${x:,.0f}" for x in renda_mensal],
        textposition='auto',
        hovertemplate='<b>Mês %{x}</b><br>Renda: $%{y:,.2f}<extra></extra>'
    ))

    fig.add_trace(go.Scatter(
        x=meses,
        y=[meta_final]*12,
        name=f'Meta ${meta_final:,.0f}',
        line=dict(color='red', dash='dash'),
        hovertemplate='Meta: $%{y:,.0f}<extra></extra>'
    ))

    fig.update_layout(
        title="📈 Projeção de Escalonamento (Quanto você ganha por mês)",
        template="plotly_dark",
        yaxis_title="Renda Líquida ($)",
        xaxis_title="Mês do Projeto",
        xaxis=dict(tickmode='linear', tick0=1, dtick=1),
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        f"💡 **INSIGHT:** Para atingir $100k/mês com consistência e baixo risco (fazendo apenas {meta_mensal_porcento}% ao mês), você precisa gerenciar um portfólio de **{int(contas_necessarias)+1} contas de ${tamanho_conta/1000:.0f}k**.")


# ==============================================================================
# 2. AUDITOR PRO (COM MEMÓRIA PERSISTENTE)
# ==============================================================================
elif menu == "🧪 Auditor de Backtest":
    st.header("2. Auditoria de Performance Pro")

    # 1. Botão de Upload
    uploaded_file = st.file_uploader(
        "📂 Arraste seu arquivo 'Trades' do NinjaTrader (CSV/Excel)", type=['csv', 'xlsx'])

    # 2. Processamento (Só se enviar arquivo novo)
    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                try:
                    df_temp = pd.read_csv(uploaded_file, sep=';')
                    if df_temp.shape[1] < 2:
                        uploaded_file.seek(0)
                        df_temp = pd.read_csv(uploaded_file, sep=',')
                except:
                    df_temp = pd.read_csv(uploaded_file, sep=',')
            else:
                df_temp = pd.read_excel(uploaded_file)

            possible_profit_cols = ['Profit', 'PnL',
                                    'Lucro', 'Net Profit', 'Realized', 'P/L']
            profit_col_encontrada = None

            for col in df_temp.columns:
                if any(p.lower() in col.lower() for p in possible_profit_cols):
                    profit_col_encontrada = col
                    break

            if profit_col_encontrada:
                try:
                    df_temp[profit_col_encontrada] = df_temp[profit_col_encontrada].astype(
                        str).str.replace('R$', '').str.replace('$', '').str.replace(' ', '')
                    if df_temp[profit_col_encontrada].astype(str).str.contains(',').any():
                        df_temp[profit_col_encontrada] = df_temp[profit_col_encontrada].str.replace(
                            '.', '').str.replace(',', '.')
                    df_temp[profit_col_encontrada] = pd.to_numeric(
                        df_temp[profit_col_encontrada])
                except:
                    pass

                df_temp.rename(
                    columns={profit_col_encontrada: 'PnL'}, inplace=True)

                st.session_state.dados_backtest = df_temp
                st.success("Arquivo carregado e salvo na memória com sucesso!")
                # REMOVIDO: st.rerun() para evitar loop infinito visual
            else:
                st.error(
                    "Não encontrei coluna de Lucro/Profit no arquivo. Verifique se o CSV está correto.")

        except Exception as e:
            st.error(f"Erro ao processar arquivo: {e}")

    # 3. Exibição (Lê da Memória)
    if st.session_state.dados_backtest is not None:
        df = st.session_state.dados_backtest

        if st.button("🗑️ Limpar Auditoria e Enviar Novo"):
            st.session_state.dados_backtest = None
            st.rerun()

        profit_col = 'PnL'
        total_trades = len(df)
        winners = df[df[profit_col] > 0]
        losers = df[df[profit_col] <= 0]
        win_rate = (len(winners) / total_trades) * \
            100 if total_trades > 0 else 0
        net_profit = df[profit_col].sum()
        profit_factor = winners[profit_col].sum(
        ) / abs(losers[profit_col].sum()) if len(losers) > 0 else 0.0

        if net_profit < 0:
            st.markdown(f"""
                <div style="background-color: #500000; padding: 20px; border-radius: 10px; border: 2px solid #FF4B4B; text-align: center; animation: blinker 1.5s linear infinite; margin-bottom: 20px;">
                    <h2 style="color: #FF4B4B; margin:0;">🚨 ESTRATÉGIA NO VERMELHO 🚨</h2>
                    <h3 style="color: white;">Prejuízo Total: ${net_profit:,.2f}</h3>
                    <p style="color: #ccc;">Cuidado! Essa configuração está perdendo dinheiro.</p>
                </div>
                <style>@keyframes blinker {{ 50% {{ opacity: 0.5; border-color: red; }} }}</style>
            """, unsafe_allow_html=True)
        elif net_profit > 0:
            st.success(f"✅ ESTRATÉGIA LUCRATIVA: +${net_profit:,.2f}")

        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        cor_lucro = "off" if net_profit == 0 else (
            "inverse" if net_profit > 0 else "normal")
        kpi1.metric("💰 Net Profit", f"${net_profit:,.2f}", delta_color=cor_lucro)
        kpi2.metric("📊 Fator de Lucro", f"{profit_factor:.2f}")
        kpi3.metric("🎯 Total Trades", total_trades)
        ratio = abs(winners[profit_col].mean() /
                    losers[profit_col].mean()) if len(losers) > 0 else 0
        kpi4.metric("⚖️ Payoff", f"1:{ratio:.2f}")

        st.markdown("---")

        col_chart1, col_chart2 = st.columns([1, 2])
        with col_chart1:
            st.subheader("Taxa de Acerto")
            fig_donut = go.Figure(data=[go.Pie(
                labels=['Gain', 'Loss'],
                values=[len(winners), len(losers)],
                hole=.6,
                marker_colors=['#00FF7F', '#FF4B4B']
            )])
            fig_donut.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0),
                                    annotations=[
                                        dict(text=f'{win_rate:.1f}%', x=0.5, y=0.5, font_size=20, showarrow=False)],
                                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_donut, use_container_width=True)

        with col_chart2:
            st.subheader("Curva de Patrimônio")
            df['Equity'] = df[profit_col].cumsum()
            cor_linha = '#00FF7F' if net_profit > 0 else '#FF4B4B'

            fig_area = go.Figure()
            fig_area.add_trace(go.Scatter(
                x=df.index, y=df['Equity'],
                fill='tozeroy',
                mode='lines',
                line=dict(color=cor_linha, width=2),
                fillcolor=f"rgba({0 if net_profit > 0 else 255}, {255 if net_profit > 0 else 75}, 75, 0.2)"
            ))
            fig_area.update_layout(margin=dict(t=10, b=10, l=0, r=0),
                                   paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                                   xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor='#333'))
            st.plotly_chart(fig_area, use_container_width=True)
    else:
        st.info("Aguardando upload do relatório para gerar os gráficos.")


# ==============================================================================
# 3. MAPA MENTAL (DECISION FLOW) - VERSÃO REFINADA
# ==============================================================================
elif menu == "🧠 Mapa Mental & Decisão":
    st.header("3. O Fluxo de Decisão V38 (Microestrutura)")
    st.write("Não pense. Siga o fluxo.")

    fluxo = graphviz.Digraph()
    fluxo.attr(rankdir='TB')
    fluxo.attr(bgcolor='transparent')
    fluxo.attr('node', shape='box', style='filled',
               fontname='Helvetica', penwidth='2')
    fluxo.attr('edge', color='white', arrowsize='1.2', penwidth='1.5')

    fluxo.node('A', 'INÍCIO: O Mercado abriu',
               fillcolor='#87CEEB', fontcolor='black')
    fluxo.node('B', 'Onde está o Preço?', shape='diamond',
               fillcolor='#FFD700', fontcolor='black')
    fluxo.node('C', 'Está em um WALL (Call/Put)?', shape='diamond',
               fillcolor='#FFD700', fontcolor='black')
    fluxo.node('D', 'Está no Meio (Terra de Ninguém)?',
               shape='diamond', fillcolor='#FFD700', fontcolor='black')
    fluxo.node('E', 'Olhar NET FLOW e RATIO',
               fillcolor='#FFA500', fontcolor='black')
    fluxo.node('H', 'Olhar VWAP e ZERO GAMMA',
               fillcolor='#FFA500', fontcolor='black')
    fluxo.node('F', 'Net Flow confirma Rejeição?\n(Ex: Bateu Call Wall + Flow Vermelho)',
               shape='diamond', fillcolor='white', fontcolor='black')
    fluxo.node('I', 'Preço > VWAP e Net Flow VERDE?',
               shape='diamond', fillcolor='white', fontcolor='black')
    fluxo.node('K', 'PAINEL DE RISCO está VERDE?', shape='diamond',
               fillcolor='white', fontcolor='black')
    fluxo.node('G', '⚡ ENTRADA: REVERSÃO (FADE)', fillcolor='#00FF7F',
               fontcolor='black', style='filled,bold')
    fluxo.node('J', '🚀 ENTRADA: TENDÊNCIA (VWAP)',
               fillcolor='#00FF7F', fontcolor='black', style='filled,bold')
    fluxo.node('M', 'EXECUTAR NO DOM/FOOTPRINT', fillcolor='#FFD700',
               fontcolor='black', style='filled,bold')
    fluxo.node('L', '⛔ NÃO OPERAR / ESPERAR', fillcolor='#8B0000',
               fontcolor='white', style='filled,bold')

    fluxo.edge('A', 'K')
    fluxo.edge('K', 'L', label='Não', fontcolor='white')
    fluxo.edge('K', 'B', label='Sim', fontcolor='white')
    fluxo.edge('B', 'C')
    fluxo.edge('C', 'E', label='Sim', fontcolor='white')
    fluxo.edge('C', 'D', label='Não', fontcolor='white')
    fluxo.edge('E', 'F')
    fluxo.edge('F', 'G', label='Sim', fontcolor='white')
    fluxo.edge('F', 'L', label='Não', fontcolor='white')
    fluxo.edge('D', 'H')
    fluxo.edge('H', 'I')
    fluxo.edge('I', 'J', label='Sim', fontcolor='white')
    fluxo.edge('I', 'L', label='Não', fontcolor='white')
    fluxo.edge('G', 'M')
    fluxo.edge('J', 'M')

    st.graphviz_chart(fluxo)

    st.markdown("""
    ### 🛡️ Confluências Obrigatórias (Checklist Pré-Clique):
    1. **Big Trader:** Ocorreu agressão institucional na direção do trade?
    2. **Footprint:** Existe desequilíbrio (Imbalance) ou Absorção no candle de gatilho?
    3. **DOM:** A liquidez está apoiando o movimento ou é blefe (Spoofing)?
    """)


# ==============================================================================
# 4. ROTINA & DIÁRIO (VERSÃO BLINDADA V3)
# ==============================================================================
elif menu == "📝 Rotina Diária":
    st.header("4. Rotina de Alta Performance")

    arquivo_csv = 'diario_trading.csv'
    hoje = datetime.now().strftime("%Y-%m-%d")
    LIMITE_PERDA_DIARIA = 300.0

    resultado_hoje = 0.0

    if os.path.exists(arquivo_csv):
        try:
            df = pd.read_csv(arquivo_csv)
            colunas_esperadas = ['Data', 'Noticias',
                                 'Niveis', 'Risco', 'Licao', 'Resultado']

            if 'Resultado' not in df.columns:
                df['Resultado'] = 0.0

            df['Resultado'] = pd.to_numeric(
                df['Resultado'], errors='coerce').fillna(0.0)

            df_hoje = df[df['Data'] == hoje]
            if not df_hoje.empty:
                resultado_hoje = df_hoje['Resultado'].sum()
        except Exception as e:
            st.error(f"Erro na leitura do arquivo: {e}")

    st.subheader("🛡️ Monitor de Performance (Intraday)")

    if resultado_hoje > 0:
        progresso = 1.0
        msg = f"✅ NO GAIN: +${resultado_hoje:,.2f}"
        cor = "#00FF7F"
    elif resultado_hoje < 0:
        perda = abs(resultado_hoje)
        pct = min(perda / LIMITE_PERDA_DIARIA, 1.0)
        progresso = pct
        msg = f"🔻 Perda: -${perda:,.2f} / Limite: ${LIMITE_PERDA_DIARIA:,.0f}"
        cor = "#FFA500" if pct < 0.5 else "#FF0000"
    else:
        progresso = 0.0
        msg = "💤 Aguardando Operações (Resultado $0.00)"
        cor = "#333333"

    st.progress(progresso, text=msg)

    st.markdown(f"""
    <style>
        .stProgress > div > div > div > div {{
            background-color: {cor};
        }}
    </style>""", unsafe_allow_html=True)

    if resultado_hoje < 0 and (abs(resultado_hoje) >= LIMITE_PERDA_DIARIA * 0.8):
        st.markdown(f"""
            <div style="background-color: #8B0000; padding: 20px; border: 4px solid #FF0000; text-align: center; animation: blinker 1s linear infinite;">
                <h1 style="color: white; margin:0;">🚑 PARE AGORA! 🚑</h1>
                <h3 style="color: #FFD700;">Limite Atingido: ${resultado_hoje:,.2f}</h3>
            </div>
            <style>@keyframes blinker {{ 50% {{ opacity: 0.3; }} }}</style>
        """, unsafe_allow_html=True)

    st.markdown("---")
    with st.expander("➕ Novo Registro", expanded=True):
        with st.form("form_diario"):
            c1, c2 = st.columns(2)
            c1.caption("Checklist")
            chk_news = c1.checkbox("Notícias?")
            chk_levels = c1.checkbox("Níveis?")
            c2.caption("Disciplina")
            chk_risk = c2.checkbox("Risco OK?")
            chk_plan = c2.checkbox("Plano OK?")

            c_txt, c_res = st.columns([3, 1])
            txt_licao = c_txt.text_input(
                "Lição:", placeholder="Resumo do trade...")
            val_res = c_res.number_input("Resultado ($):", step=10.0)

            if st.form_submit_button("💾 SALVAR"):
                novo = not os.path.exists(arquivo_csv)
                try:
                    with open(arquivo_csv, 'a', newline='', encoding='utf-8') as f:
                        w = csv.writer(f)
                        if novo:
                            w.writerow(['Data', 'Noticias', 'Niveis',
                                       'Risco', 'Licao', 'Resultado'])
                        w.writerow([hoje, chk_news, chk_levels,
                                   chk_risk, txt_licao, val_res])
                    st.rerun()
                except:
                    st.error("Feche o Excel!")

    if os.path.exists(arquivo_csv):
        st.markdown("---")
        df = pd.read_csv(arquivo_csv)
        df.insert(0, "Apagar", False)

        df_editado = st.data_editor(
            df,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Apagar": st.column_config.CheckboxColumn("🗑️", width="small"),
                "Data": st.column_config.TextColumn("📅 Data", disabled=True),
                "Resultado": st.column_config.NumberColumn("💵 PnL", format="$%.2f"),
                "Licao": st.column_config.TextColumn("📝 Lição", width="large"),
                "Noticias": st.column_config.CheckboxColumn("📰", disabled=True, width="small"),
                "Risco": st.column_config.CheckboxColumn("🛡️", disabled=True, width="small"),
            }
        )

        c_del, c_reset = st.columns([3, 1])

        if c_del.button("🗑️ Apagar Linhas Marcadas"):
            df_final = df_editado[df_editado['Apagar'] == False].drop(columns=[
                                                                      'Apagar'])
            df_final.to_csv(arquivo_csv, index=False)
            st.rerun()

        if c_reset.button("🔥 RESET TOTAL"):
            os.remove(arquivo_csv)
            st.warning("Histórico apagado. Começando do zero!")
            st.rerun()


# ==============================================================================
# 5. GESTÃO DE RISCO
# ==============================================================================
elif menu == "🛡️ Gestão de Risco":
    st.header("5. O Guardião do Capital")

    st.error("⚠️ REGRA DE OURO: O prejuízo de hoje não pode tirar você do jogo de amanhã.")

    capital = st.number_input("Tamanho da Conta Atual", 50000)
    drawdown_max = st.number_input(
        "Drawdown Máximo Permitido (Trailing)", 2000)
    perda_diaria_limite = st.number_input(
        "Limite de Perda Diária (Sugerido: 40% do DD)", 300)

    st.markdown("### 🔢 Calculadora de Lote (Regra do 16 - V38)")

    iv_atual = st.number_input("IV Atual (do Indicador MoneyRisk)", 15.0)
    stop_tecnico_pontos = st.number_input(
        "Tamanho do Stop Técnico (Pontos)", 10.0)
    valor_ponto = 50 if capital >= 50000 else 5  # ES vs MES

    custo_stop = stop_tecnico_pontos * valor_ponto
    lotes_permitidos = int(perda_diaria_limite / custo_stop)

    col1, col2 = st.columns(2)
    col1.metric("Custo do Stop (1 Contrato)", f"${custo_stop:.2f}")
    col2.metric("LOTE MÁXIMO PERMITIDO", f"{lotes_permitidos} Contratos")

    if lotes_permitidos < 1:
        st.error("⛔ **STOP CARO DEMAIS!** Não opere ou reduza para Micro Contratos.")
        ##streamlit run dashboard_trader.py
       ## comando para identar o código automaticamente Shift + Alt + F
       ##comando para instalar o indentador de códigos pip install autopep8