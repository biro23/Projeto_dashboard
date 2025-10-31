import pandas as pd
import plotly.express as px 
import streamlit as st

# Layout da página
st.set_page_config(page_title="Painel de Consulta Médica", layout="wide")

# Leitura do arquivo CSV
df = pd.read_csv('consultas.csv', parse_dates=['dataconsulta'])

# --- Combos de seleção ---
# Datas únicas formatadas
datas_unicas = sorted(df['dataconsulta'].dt.strftime("%d-%m-%Y").unique())
opcao_data = st.sidebar.selectbox("Selecione a data:", options=['Todas'] + datas_unicas)

# Unidades únicas
unidades = sorted(df['unidade'].unique())
opcao_unidade = st.sidebar.selectbox("Selecione uma unidade:", options=['Todas'] + unidades)

# --- Aplicar filtros ---
df_filtrado = df.copy()

if opcao_data != "Todas":
    df_filtrado = df_filtrado[df_filtrado["dataconsulta"].dt.strftime("%d-%m-%Y") == opcao_data]

if opcao_unidade != "Todas":
    df_filtrado = df_filtrado[df_filtrado["unidade"] == opcao_unidade]

# --- Título principal ---
st.title("📊 Painel de Consultas Médicas")   

# Dividir a tela em 3 colunas
col1, col2, col3 = st.columns(3)

# ============================================================
# Gráfico 1 - Número de Consultas por Unidade
# ============================================================
consultas_unidade = df_filtrado.groupby("unidade").size().reset_index(name="Total")

fig1 = px.bar(
   consultas_unidade,
   x="unidade",
   y="Total",
   color="unidade",
   title=f"Número de Consultas por Unidade ({opcao_data})",
   text="Total"
)

fig1.update_layout(xaxis_title="Unidade", yaxis_title="Total de Consultas")
col1.plotly_chart(fig1, use_container_width=True)

# ============================================================
# Gráfico 2 - Consultas por Especialidade (Gráfico de Pizza)
# ============================================================
consultas_tipo = df_filtrado.groupby("tipoconsulta").size().reset_index(name="Total")

fig2 = px.pie(
    consultas_tipo,
    names="tipoconsulta",
    values="Total",
    color="tipoconsulta",
    title="Consultas por Especialidade"
)

fig2.update_traces(textposition='inside', textinfo='percent+label')
col2.plotly_chart(fig2, use_container_width=True)

# ============================================================
# Gráfico 3 - Faturamento Total por Unidade
# ============================================================
# ⚠️ Importante: o DataFrame precisa ter uma coluna de faturamento, ex: 'faturamento' ou 'valor'.
# Se o nome for outro, altere abaixo.
if "faturamento" in df_filtrado.columns:
    faturamento_unidade = df_filtrado.groupby("unidade")["faturamento"].sum().reset_index()

    fig3 = px.bar(
        faturamento_unidade,
        x="unidade",
        y="faturamento",
        color="unidade",
        title="Faturamento Total por Unidade",
        text="faturamento"
    )

    fig3.update_layout(
        xaxis_title="Unidade",
        yaxis_title="Faturamento Total (R$)",
        yaxis_tickprefix="R$ ",
        yaxis_tickformat=",.2f"
    )
    col3.plotly_chart(fig3, use_container_width=True)
else:
    col3.warning("⚠️ A coluna 'faturamento' não foi encontrada no arquivo CSV.")

# ============================================================
# Tabela com os registros filtrados
# ============================================================
st.subheader(f"📋 Registros da Unidade: {opcao_unidade}")
st.dataframe(df_filtrado, use_container_width=True)
