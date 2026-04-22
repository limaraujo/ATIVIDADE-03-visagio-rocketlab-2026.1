from __future__ import annotations

import json
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from app.cli import build_pipeline
from app.enhancements import build_enhanced_payload


@st.cache_resource
def get_pipeline():
    return build_pipeline()


def _resolve_chart_kind(user_choice: str, chart: dict[str, Any] | None) -> str:
    if user_choice == "Automático" and chart:
        return str(chart.get("chart_type", "bar"))
    mapping = {
        "barras": "bar",
        "linha": "line",
        "dispersão": "scatter",
        "pizza": "pie",
    }
    return mapping.get(user_choice, "bar")


def _render_chart(
    df: pd.DataFrame,
    chart: dict[str, Any] | None,
    user_choice: str,
) -> None:
    if df.empty or chart is None:
        st.info("Sem dados ou colunas insuficientes para gráfico.")
        return
    x, y = chart.get("x"), chart.get("y")
    if not x or not y or x not in df.columns or y not in df.columns:
        st.warning("Não foi possível mapear eixos do gráfico. Ajuste os eixos manualmente.")
        return

    title = chart.get("title", "Visualização")
    kind = _resolve_chart_kind(user_choice, chart)

    try:
        if kind == "line":
            fig = px.line(df, x=x, y=y, title=title, markers=True)
        elif kind == "scatter":
            fig = px.scatter(df, x=x, y=y, title=title)
        elif kind == "pie":
            fig = px.pie(df, names=x, values=y, title=title)
        else:
            fig = px.bar(df, x=x, y=y, title=title)
        st.plotly_chart(fig, width="stretch")
    except Exception as exc:
        st.warning(f"Não foi possível desenhar o gráfico: {exc}")


def main() -> None:
    st.set_page_config(
        page_title="Text-to-SQL E-commerce",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("Agente Text-to-SQL — E-commerce")
    st.caption(
        "Perguntas em português → SQL segura → resultados, gráficos e exportação."
    )

    if "query_history" not in st.session_state:
        st.session_state.query_history = []
    if "last_payload" not in st.session_state:
        st.session_state.last_payload = None

    with st.sidebar:
        st.header("Ajuda")
        st.markdown(
            """
            **Como usar**
            1. Digite a pergunta e clique em **Consultar**.
            2. Veja interpretação, SQL e tabela.
            3. Ajuste tipo de gráfico ou eixos se precisar.

            **Rodar no terminal (WSL/Linux)**  
            `python -m streamlit run streamlit_app.py`
            """
        )
        st.divider()
        st.subheader("Exemplos (clique para copiar)")
        examples = [
            "Ticket médio por estado",
            "Receita total por categoria de produto",
            "Top 10 produtos mais vendidos",
            "Quantidade de pedidos por status",
            "Média de avaliação dos pedidos",
        ]
        for ex in examples:
            st.code(ex, language=None)
        st.divider()
        if st.button("Limpar histórico desta sessão"):
            st.session_state.query_history = []
            st.session_state.last_payload = None
            st.rerun()

    pipeline = get_pipeline()

    question = st.text_area(
        "Pergunta em linguagem natural",
        height=100,
        placeholder="Ex: Receita total por categoria de produto",
        key="question_input",
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        anonymize = st.checkbox("Anonimizar saída", value=False)
    with c2:
        show_sql = st.checkbox("Mostrar SQL", value=True)
    with c3:
        page_limit = st.number_input("Linhas por página", 10, 500, 50, 10)
    with c4:
        page_offset = st.number_input("Offset (paginação)", 0, 10_000, 0, 10)

    run = st.button("Consultar", type="primary")

    if run and question.strip():
        with st.spinner("Gerando SQL e executando no SQLite..."):
            try:
                answer = pipeline.ask(question.strip())
                payload = build_enhanced_payload(
                    answer,
                    anonymize=anonymize,
                    page_limit=int(page_limit),
                    page_offset=int(page_offset),
                )
                st.session_state.last_payload = payload
                st.session_state.query_history.insert(
                    0,
                    {
                        "question": question.strip(),
                        "sql": payload.get("sql", ""),
                        "rows": payload["result"]["row_count"],
                    },
                )
                st.session_state.query_history = st.session_state.query_history[:20]
            except Exception as exc:
                st.error(f"Erro na consulta: {exc}")
                st.session_state.last_payload = None

    payload = st.session_state.last_payload
    if payload:
        st.success("Consulta concluída.")

        tab_res, tab_sql, tab_meta, tab_hist = st.tabs(
            ["Resultado", "SQL & candidatos", "Metadados", "Histórico"]
        )

        with tab_res:
            st.subheader("Interpretação")
            st.write(payload.get("interpretation", ""))
            if payload.get("assumptions"):
                with st.expander("Premissas / assumptions"):
                    for a in payload["assumptions"]:
                        st.markdown(f"- {a}")

            df = pd.DataFrame(payload["result"]["rows"])
            st.subheader("Tabela")
            st.dataframe(df, width="stretch", height=400)

            col_dl1, col_dl2 = st.columns(2)
            with col_dl1:
                csv_bytes = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "Baixar CSV",
                    data=csv_bytes,
                    file_name="resultado.csv",
                    mime="text/csv",
                )
            with col_dl2:
                st.download_button(
                    "Baixar JSON (resposta completa)",
                    data=json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"),
                    file_name="resposta.json",
                    mime="application/json",
                )

            st.subheader("Gráfico")
            chart = payload.get("chart")
            cols_df = list(df.columns)
            chart_mode = st.radio(
                "Tipo de gráfico",
                ["Automático", "barras", "linha", "dispersão", "pizza"],
                horizontal=True,
            )

            if len(cols_df) >= 2:
                default_x = chart["x"] if chart and chart.get("x") in cols_df else cols_df[0]
                default_y = chart["y"] if chart and chart.get("y") in cols_df else cols_df[1]
                cx, cy = st.columns(2)
                with cx:
                    x_col = st.selectbox("Eixo X", cols_df, index=cols_df.index(default_x))
                y_options = [c for c in cols_df if c != x_col] or cols_df
                default_y_safe = default_y if default_y in y_options else y_options[0]
                with cy:
                    y_col = st.selectbox(
                        "Eixo Y",
                        y_options,
                        index=y_options.index(default_y_safe),
                    )
                manual_chart = {
                    "chart_type": chart.get("chart_type", "bar") if chart else "bar",
                    "x": x_col,
                    "y": y_col,
                    "title": chart.get("title", "Visualização") if chart else "Visualização",
                }
                _render_chart(df, manual_chart, chart_mode)
            else:
                st.info("Menos de 2 colunas — gráfico não aplicável.")

        with tab_sql:
            if show_sql:
                st.code(payload.get("sql", ""), language="sql")
            else:
                st.info('Ative "Mostrar SQL" acima para ver a query aqui.')
            cands = payload.get("candidate_sqls") or []
            if cands:
                st.subheader("SQLs candidatas (ensemble)")
                for i, sql in enumerate(cands, start=1):
                    with st.expander(f"Candidato {i}"):
                        st.code(sql, language="sql")

        with tab_meta:
            st.json(
                {
                    "explanation": payload.get("explanation"),
                    "selected_tables": payload.get("selected_tables"),
                    "attempts": payload.get("attempts"),
                    "truncated": payload["result"].get("truncated"),
                    "columns": payload["result"].get("columns"),
                    "row_count_exibido": payload["result"].get("row_count"),
                    "chart_sugerido": payload.get("chart"),
                }
            )

        with tab_hist:
            if not st.session_state.query_history:
                st.caption("Nenhuma consulta ainda nesta sessão.")
            else:
                hist_df = pd.DataFrame(st.session_state.query_history)
                st.dataframe(hist_df, width="stretch")


if __name__ == "__main__":
    main()
