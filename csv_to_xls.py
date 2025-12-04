import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from datetime import datetime

# -------------------------------
# 🎨 Configuração e Estilo
# -------------------------------
st.set_page_config(page_title="📊 Dashboard de Relatórios PRO", layout="wide")
st.markdown("""
<style>
h1 {color: #4b0082; text-align: center;}
h2 {color: #6c757d;}
div.stButton > button:first-child {background-color: #4b0082; color: white; border-radius:10px;}
</style>
""", unsafe_allow_html=True)
st.markdown("<h1>📊 Dashboard de Relatórios PRO</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#6c757d'>Envie suas planilhas, explore os dados, visualize KPIs e exporte relatórios</p>", unsafe_allow_html=True)

# -------------------------------
# 📁 Upload de Planilhas
# -------------------------------
uploaded_file = st.file_uploader("📤 Envie um arquivo CSV ou Excel", type=["csv", "xlsx"])
if uploaded_file:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        st.success("✅ Arquivo carregado com sucesso!")
    except Exception as e:
        st.error(f"Erro ao carregar arquivo: {e}")
        st.stop()

    # -------------------------------
    # 🔍 Filtros Interativos
    # -------------------------------
    st.subheader("📄 Visualização e Filtros")
    colunas = df.columns.tolist()
    colunas_selecionadas = st.multiselect("Escolha colunas para visualizar", colunas, default=colunas)
    df_filtrado = df[colunas_selecionadas]

    filtro_texto = st.text_input("🔍 Buscar global")
    if filtro_texto:
        df_filtrado = df_filtrado[df_filtrado.apply(lambda row: row.astype(str).str.contains(filtro_texto, case=False, na=False).any(), axis=1)]

    st.dataframe(df_filtrado, use_container_width=True)

    # -------------------------------
    # 📊 KPIs Coloridos
    # -------------------------------
    st.subheader("📈 KPIs")
    numeric_df = df_filtrado.select_dtypes(include="number")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Linhas", len(df_filtrado), delta=f"{len(df) - len(df_filtrado)} filtradas" if len(df) != len(df_filtrado) else "")
    col2.metric("Colunas", len(df_filtrado.columns))
    col3.metric("Soma total", numeric_df.sum().sum() if not numeric_df.empty else 0)
    col4.metric("Média geral", round(numeric_df.mean().mean(),2) if not numeric_df.empty else 0)
    col5.metric("Máximo geral", numeric_df.max().max() if not numeric_df.empty else 0)

    # Mini gráfico rápido para primeira coluna numérica
    if not numeric_df.empty:
        st.subheader("📉 Mini Gráfico")
        st.bar_chart(numeric_df.iloc[:,0])

    # -------------------------------
    # 📊 Gráficos Interativos
    # -------------------------------
    st.subheader("📊 Criação de Gráficos Interativos")
    if not df_filtrado.empty:
        x_axis = st.selectbox("Eixo X", df_filtrado.columns)
        y_axis = st.selectbox("Eixo Y", df_filtrado.columns)
        tipo_grafico = st.radio("Tipo de gráfico", ["Barras", "Linha", "Dispersão", "Pizza"])
        fig = None
        if st.button("Gerar Gráfico"):
            if tipo_grafico == "Barras":
                fig = px.bar(df_filtrado, x=x_axis, y=y_axis, color=y_axis, title=f"{y_axis} por {x_axis}")
            elif tipo_grafico == "Linha":
                fig = px.line(df_filtrado, x=x_axis, y=y_axis, title=f"{y_axis} por {x_axis}")
            elif tipo_grafico == "Dispersão":
                fig = px.scatter(df_filtrado, x=x_axis, y=y_axis, color=y_axis, title=f"{y_axis} por {x_axis}")
            elif tipo_grafico == "Pizza":
                fig = px.pie(df_filtrado, names=x_axis, values=y_axis, title=f"Distribuição: {y_axis} por {x_axis}")
            st.plotly_chart(fig, use_container_width=True)

    # -------------------------------
    # 💾 Exportação Avançada
    # -------------------------------
    st.subheader("💾 Exportar Dados e Relatórios")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"relatorio_PRO_{timestamp}"

    col1, col2, col3, col4, col5 = st.columns(5)

    # CSV
    with col1:
        csv_data = df_filtrado.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ CSV", csv_data, f"{base_name}.csv", "text/csv")

    # Excel
    with col2:
        excel_buffer = BytesIO()
        df_filtrado.to_excel(excel_buffer, index=False)
        st.download_button("⬇️ Excel", excel_buffer.getvalue(), f"{base_name}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    # HTML
    with col3:
        html_buffer = BytesIO()
        html_buffer.write(df_filtrado.to_html(index=False).encode("utf-8"))
        st.download_button("⬇️ HTML", html_buffer.getvalue(), f"{base_name}.html", "text/html")

    # PNG do gráfico
    with col4:
        if 'fig' in locals() and fig:
            img_buffer = BytesIO()
            fig.write_image(img_buffer, format="png")  # plotly + kaleido
            st.download_button("⬇️ Gráfico PNG", img_buffer.getvalue(), f"{base_name}.png", "image/png")
        else:
            st.info("⚠️ Gere um gráfico primeiro para exportar imagem")

    # PDF completo (tabela + gráfico opcional)
    with col5:
        pdf_buffer = BytesIO()
        pdf = SimpleDocTemplate(pdf_buffer, pagesize=landscape(letter))
        table_data = [df_filtrado.columns.tolist()] + df_filtrado.values.tolist()
        table = Table(table_data, repeatRows=1)
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#4b0082")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
        ])
        table.setStyle(style)
        pdf.build([table])
        st.download_button("⬇️ PDF PRO", pdf_buffer.getvalue(), f"{base_name}.pdf", "application/pdf")

else:
    st.info("👆 Envie uma planilha para começar a análise")
