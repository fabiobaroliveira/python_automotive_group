# Python Automotive Group

Dashboards em Streamlit para um grupo automotivo **fictício** com quatro negócios. Cada página parte de uma pergunta, mostra os indicadores e termina em uma recomendação.

**Acesse:** https://pythonautomotivegroup.streamlit.app/

| Página | Pergunta de negócio | Indicadores |
|---|---|---|
| Seminovos | Quanto o estoque parado custa em margem? | Margem bruta, dias em estoque, atraso, cancelamento |
| Acessórios | Quais produtos e canais geram lucro, não só receita? | Lucro e margem por produto e canal |
| Oficina | Quanto se perde com faltas e horários vazios? | Ocupação da agenda, não comparecimento, receita perdida |
| Locadora | Qual categoria usa melhor a frota? | Ocupação, diária média, receita por veículo-dia |

![Página de seminovos](imagens/seminovos.png)

![Página da locadora](imagens/locadora.png)

## Decisões do projeto

- **Dados gerados no código** (`dados.py`) com semente fixa: sem CSVs e com resultados reproduzíveis. Na oficina, a agenda é montada em relação à data de hoje.
- **Regras de negócio explícitas:** cada página lista premissas e limitações.
- **Código compartilhado** em `utils.py` para filtros, formatação e gráficos.
- **Testes** conferem o cálculo de lucro, a reprodutibilidade e a ausência de horários ou locações sobrepostos.

## Limitações

Os dados são sintéticos. As relações que aparecem nos gráficos, como a margem cair com o estoque parado, foram programadas no gerador. O projeto demonstra o método de análise, não conclusões sobre o mercado.

## Como executar

```bash
pip install -r requirements.txt
streamlit run app.py
```

Para os testes:

```bash
pip install pytest
python -m pytest
```

## Estrutura

```
app.py          página inicial
dados.py        geração dos dados
utils.py        componentes compartilhados
pages/          um arquivo por dashboard
tests/          testes das regras dos dados
```

## Autor

Fabio B. Oliveira | [LinkedIn](https://www.linkedin.com/in/fbarbosaoliveira/)
