import streamlit as st

st.set_page_config(page_title="Python Automotive Group", page_icon="🐍", layout="wide")

st.title("🐍 Python Automotive Group")
st.markdown(
    "Grupo automotivo fictício com quatro negócios. Cada página parte de uma pergunta de negócio, "
    "mostra os indicadores e termina em uma recomendação."
)

PAGINAS = [
    ("pages/1_Python_Cars.py", "🚗 Seminovos", "Quanto o estoque parado custa em margem?"),
    ("pages/2_Python_Parts.py", "📦 Acessórios", "Quais produtos e canais geram lucro, não só receita?"),
    ("pages/3_Python_Car_Repair_Shop.py", "🧑‍🔧 Oficina", "Quanto se perde com faltas e horários vazios?"),
    ("pages/4_Python_Rent_a_Car.py", "🔑 Locadora", "Qual categoria usa melhor a frota?"),
]
for caminho, nome, pergunta in PAGINAS:
    st.page_link(caminho, label=f"**{nome}**: {pergunta}")

st.markdown("---")
st.markdown("Criado por **Fabio B. Oliveira** | [LinkedIn](https://www.linkedin.com/in/fbarbosaoliveira/)")
st.caption("Dados fictícios gerados no próprio código, com semente fixa.")
