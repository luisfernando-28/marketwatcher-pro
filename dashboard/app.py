# dashboard/app.py
import os
from datetime import datetime

import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv

# Carrega variáveis de ambiente (opcional, se quiser definir API_URL no .env)
load_dotenv()

# URL base da API FastAPI
DEFAULT_API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")


# ------------- FUNÇÕES DE ACESSO À API ------------- #


@st.cache_data
def fetch_products(api_url: str) -> pd.DataFrame:
    """
    Busca lista de produtos na API e devolve um DataFrame.
    """
    url = f"{api_url}/products"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    if not data:
        return pd.DataFrame()

    df = pd.DataFrame(data)
    # Garantir conversão de datas
    if "created_at" in df.columns:
        df["created_at"] = pd.to_datetime(df["created_at"])
    return df


@st.cache_data
def fetch_product_history(api_url: str, product_id: int) -> pd.DataFrame:
    """
    Busca histórico de preço de um produto na API e devolve um DataFrame.
    """
    url = f"{api_url}/products/{product_id}/history"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    history = data.get("history", [])
    if not history:
        return pd.DataFrame()

    df = pd.DataFrame(history)
    df["scraped_at"] = pd.to_datetime(df["scraped_at"])
    df = df.sort_values("scraped_at")
    return df


# ------------- LAYOUT PRINCIPAL ------------- #


def main():
    st.set_page_config(
        page_title="MarketWatcher Pro - Dashboard",
        layout="wide",
    )

    st.title("📈 MarketWatcher Pro – Dashboard de Monitoramento de Preços")
    st.write(
        """
        Dashboard conectado à API FastAPI do **MarketWatcher Pro**, exibindo
        produtos monitorados e a evolução de preços ao longo do tempo.
        """
    )

    # ----------------- SIDEBAR ----------------- #
    st.sidebar.header("⚙️ Configurações")

    api_url = st.sidebar.text_input(
        "URL da API",
        value=DEFAULT_API_URL,
        help="Normalmente: http://localhost:8000/api/v1",
    )

    if st.sidebar.button("🔄 Recarregar dados"):
        # Limpa o cache das funções
        fetch_products.clear()
        fetch_product_history.clear()

    # ----------------- CARREGAR PRODUTOS ----------------- #
    try:
        products_df = fetch_products(api_url)
    except Exception as e:  # noqa: BLE001
        st.error(
            f"Não foi possível conectar na API em **{api_url}**.\n\n"
            f"Erro: `{e}`\n\n"
            "Verifique se o backend está rodando com `uvicorn app.main:app --reload`."
        )
        st.stop()

    if products_df.empty:
        st.warning("Nenhum produto cadastrado na API. Use o Swagger para criar alguns.")
        st.stop()

    # ----------------- FILTROS DE PRODUTOS ----------------- #
    st.sidebar.subheader("Filtros de produtos")

    product_options = {
        f"{row['id']} - {row['name']}": row["id"]
        for _, row in products_df.iterrows()
    }

    selected_label = st.sidebar.selectbox(
        "Selecione um produto",
        options=list(product_options.keys()),
    )

    selected_product_id = product_options[selected_label]
    selected_product = products_df[products_df["id"] == selected_product_id].iloc[0]

    # ----------------- CARREGAR HISTÓRICO ----------------- #
    history_df = fetch_product_history(api_url, selected_product_id)

    col_header_left, col_header_right = st.columns([2, 1])

    with col_header_left:
        st.subheader("📦 Produto selecionado")
        st.markdown(
            f"""
            **Nome:** {selected_product['name']}  
            **Site:** {selected_product.get('site', '—')}  
            **URL:** [{selected_product['url']}]({selected_product['url']})  
            **Criado em:** {selected_product['created_at']}  
            """
        )

    with col_header_right:
        st.subheader("📊 Resumo rápido")
        if history_df.empty:
            st.info("Ainda não há histórico de preços para este produto.")
        else:
            last_row = history_df.iloc[-1]
            st.metric(
                "Preço atual",
                f"{last_row['price']} {last_row['currency']}",
            )
            st.caption(f"Último scraping: {last_row['scraped_at']}")

    st.markdown("---")

    # ----------------- HISTÓRICO E GRÁFICO ----------------- #
    if history_df.empty:
        st.warning(
            "Nenhum dado de histórico encontrado. "
            "Rode o worker de scraping para gerar dados."
        )
        return

    # Filtros adicionais
    st.sidebar.subheader("Filtros de histórico")

    min_date = history_df["scraped_at"].min().to_pydatetime()
    max_date = history_df["scraped_at"].max().to_pydatetime()

    date_range = st.sidebar.date_input(
        "Período",
        value=(min_date.date(), max_date.date()),
        min_value=min_date.date(),
        max_value=max_date.date(),
    )

    # Garantir tupla (start, end)
    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date = min_date.date()
        end_date = max_date.date()

    # Filtra por intervalo de datas
    mask = (history_df["scraped_at"].dt.date >= start_date) & (
        history_df["scraped_at"].dt.date <= end_date
    )
    filtered_history = history_df[mask]

    st.subheader("📉 Evolução de preço ao longo do tempo")

    chart_df = filtered_history.set_index("scraped_at")[["price"]]
    chart_df.rename(columns={"price": "Preço"}, inplace=True)

    st.line_chart(chart_df)

    # ----------------- TABELA DETALHADA ----------------- #
    st.subheader("📋 Histórico detalhado")
    st.dataframe(
        filtered_history.sort_values("scraped_at", ascending=False),
        use_container_width=True,
    )

    # ----------------- ESTATÍSTICAS ----------------- #
    st.markdown("---")
    st.subheader("📌 Estatísticas do período selecionado")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Preço médio",
        f"{filtered_history['price'].mean():.2f}"
        if not filtered_history.empty
        else "—",
    )
    col2.metric(
        "Preço mínimo",
        f"{filtered_history['price'].min():.2f}"
        if not filtered_history.empty
        else "—",
    )
    col3.metric(
        "Preço máximo",
        f"{filtered_history['price'].max():.2f}"
        if not filtered_history.empty
        else "—",
    )

    st.caption(
        "Backend: FastAPI + PostgreSQL · Dashboard: Streamlit · Monitoramento de preços com histórico."
    )


if __name__ == "__main__":
    main()