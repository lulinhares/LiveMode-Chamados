"""
LiveMode Chamados - interface web (Streamlit).

Duas visões:
1. Abrir Chamado — para colaboradores, sem necessidade de login.
2. Painel Técnico — exige login simples (admin/admin) guardado na sessão.
   O técnico escolhe quais seções aparecem (lista, dashboard, exportar)
   e elas são exibidas uma abaixo da outra, em uma única página.

Nenhuma integração com o Notion é chamada aqui.
Para executar (na pasta do projeto, com Streamlit instalado):
    streamlit run app.py
"""

import html
import uuid
from datetime import datetime
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------------------
# Configuração da página e visual (CSS)
# ---------------------------------------------------------------------------
# Paleta usada no CSS e nos badges de prioridade:
# primária #2563eb | sucesso #16a34a | aviso #f59e0b | perigo #dc2626
st.set_page_config(
    page_title="LiveMode Chamados",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        /* Fundo claro e tipografia */
        .stApp {
            background-color: #f8fafc;
            color: #0f172a;
            font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
        }
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1100px;
        }
        h1, h2, h3 { color: #0f172a; }

        /* Barra lateral branca, separada por uma linha fina */
        [data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e5e7eb;
        }

        /* Cards (containers com borda): sombra sutil e cantos arredondados */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06),
                        0 4px 12px rgba(15, 23, 42, 0.04);
            padding: 0.75rem 1rem;
            margin-bottom: 0.75rem;
        }

        /* Banner do topo das páginas */
        .hero {
            background: linear-gradient(135deg, #2563eb, #1e40af);
            color: #ffffff;
            border-radius: 12px;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.25);
            padding: 1.4rem 1.75rem;
            margin-bottom: 1.5rem;
        }
        .hero h1 { color: #ffffff; margin: 0 0 0.25rem 0; font-size: 1.9rem; }
        .hero p { color: #dbeafe; margin: 0; font-size: 1rem; }

        /* Botões primários (enviar, entrar, baixar) */
        .stButton > button,
        .stFormSubmitButton > button,
        .stDownloadButton > button {
            background-color: #2563eb;
            color: #ffffff;
            border: none;
            border-radius: 10px;
            padding: 0.5rem 1.1rem;
            font-weight: 600;
        }
        .stButton > button:hover,
        .stFormSubmitButton > button:hover,
        .stDownloadButton > button:hover {
            background-color: #1d4ed8;
            color: #ffffff;
        }

        /* Campos do formulário com cantos arredondados */
        .stTextInput input, .stTextArea textarea, .stSelectbox select {
            border-radius: 10px;
        }

        /* Alertas combinando com os cards */
        [data-testid="stAlert"] { border-radius: 12px; }

        /* Gráficos do dashboard com altura máxima controlada */
        [data-testid="stChart"] { max-height: 350px; }
        .stChart { max-height: 350px; }

        /* Remove placeholder "Press enter to submit form" do botão de submit em formulários */
        .stFormSubmitButton > button::placeholder {
            color: transparent;
        }
        .stFormSubmitButton > button:-webkit-autofill::placeholder {
            color: transparent;
        }
        /* Esconde o texto padrão do navegador no botão de submit */
        .stFormSubmitButton > button::-webkit-input-placeholder {
            color: transparent !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Importa os módulos das outras partes do projeto, conforme o contrato combinado.
# Se eles ainda não existirem, a tela mostra um aviso simples (sem stacktrace)
# e a execução é interrompida com `st.stop()`.
try:
    from src.storage import add_ticket, load_tickets, update_ticket, update_ticket_status, delete_ticket
    from src.triage import triage_ticket
    from src.config import (
        get_departments,
        get_categories,
        get_priorities,
        get_assignees,
    )
except ImportError:
    st.title("🎫 LiveMode Chamados")
    st.error(
        "Módulos do projeto ainda não disponíveis (`src/triage.py` e/ou "
        "`src/storage.py`). Avise o orquestrador para liberar a abertura de chamados."
    )
    st.stop()


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------
SECAO_LISTA = "📋 Chamados"
SECAO_DASHBOARD = "📊 Dashboard"
SECOES_FIXAS = [SECAO_LISTA, SECAO_DASHBOARD]

# Login demo para o Painel Técnico
USUARIO_ADMIN = "admin"
SENHA_ADMIN = "admin"

# Cores do selo (badge) de cada prioridade: fundo claro + texto escuro.
CORES_PRIORIDADE = {
    1: ("#fee2e2", "#991b1b"),  # Alta  -> perigo (#dc2626)
    2: ("#fef3c7", "#92400e"),  # Média -> aviso (#f59e0b)
    3: ("#dcfce7", "#166534"),  # Baixa -> sucesso (#16a34a)
}
COR_PADRAO = ("#e5e7eb", "#374151")
NOME_PRIORIDADE = {1: "Alta", 2: "Média", 3: "Baixa"}


# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------
def texto(valor, padrao="—"):
    """Devolve o valor como texto escapado (seguro para HTML) ou o padrão."""
    if valor is None or str(valor).strip() == "":
        return padrao
    return html.escape(str(valor))


def ordenar_chamados(chamados):
    """Ordena por prioridade (menor rank = mais urgente) e depois por data."""
    def chave(c):
        rank = c.get("priority_rank")
        if not isinstance(rank, (int, float)):
            rank = 999
        return (rank, str(c.get("created_at") or ""))
    return sorted(chamados, key=chave)


def gerar_csv(chamados):
    """Retorna bytes de CSV com os chamados."""
    df = pd.DataFrame(chamados)
    return df.to_csv(index=False).encode("utf-8")


def gerar_excel(chamados):
    """Retorna bytes de Excel (xlsx) com os chamados."""
    df = pd.DataFrame(chamados)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Chamados")
    return buffer.getvalue()


def badge_prioridade(chamado):
    """Monta o selo colorido da prioridade para usar no card do chamado."""
    rank = chamado.get("priority_rank")
    fundo, cor = CORES_PRIORIDADE.get(rank, COR_PADRAO)
    nome = chamado.get("priority") or NOME_PRIORIDADE.get(rank, "Sem prioridade")
    return (
        f'<span style="background-color:{fundo};color:{cor};'
        f'padding:6px 12px;border-radius:999px;font-weight:700;'
        f'font-size:13px;white-space:nowrap;">{html.escape(str(nome))}</span>'
    )


# ---------------------------------------------------------------------------
# Seções do painel técnico
# ---------------------------------------------------------------------------
@st.dialog("✏️ Editar chamado")
def dialog_editar_chamado(chamado):
    """
    Popup de edição completa do chamado.
    Permite alterar todos os campos principais.
    """
    ticket_id = chamado.get("id")
    if not ticket_id:
        st.error("Chamado sem ID válido.")
        return

    # Formulário de edição
    novo_requester = st.text_input("Colaborador", value=chamado.get("requester", ""), key=f"edit_requester_{ticket_id}")
    novo_title = st.text_input("Título", value=chamado.get("title", ""), key=f"edit_title_{ticket_id}")
    novo_description = st.text_area("Descrição", value=chamado.get("description", ""), key=f"edit_desc_{ticket_id}")

    col_dept, col_cat = st.columns(2)
    with col_dept:
        novo_department = st.selectbox(
            "Departamento",
            ["TI", "RH", "Financeiro", "Operações"],
            index=["TI", "RH", "Financeiro", "Operações"].index(chamado.get("department", "TI")) if chamado.get("department") in ["TI", "RH", "Financeiro", "Operações"] else 0,
            key=f"edit_dept_{ticket_id}"
        )
    with col_cat:
        categorias = ["Acesso", "Equipamento", "Transmissão", "Software", "Outro"]
        novo_category = st.selectbox(
            "Categoria",
            categorias,
            index=categorias.index(chamado.get("category")) if chamado.get("category") in categorias else categorias.index("Outro"),
            key=f"edit_cat_{ticket_id}"
        )

    col_prio, col_status = st.columns(2)
    with col_prio:
        prioridades = ["Alta", "Média", "Baixa"]
        ranks_map = {"Alta": 1, "Média": 2, "Baixa": 3}
        atual_prio = chamado.get("priority") or NOME_PRIORIDADE.get(chamado.get("priority_rank"), "Baixa")
        novo_priority = st.selectbox(
            "Prioridade",
            prioridades,
            index=prioridades.index(atual_prio) if atual_prio in prioridades else 2,
            key=f"edit_prio_{ticket_id}"
        )
    with col_status:
        status_options = ["aberto", "pendente", "resolvido"]
        atual_status = chamado.get("status", "aberto")
        novo_status = st.selectbox(
            "Status",
            status_options,
            index=status_options.index(atual_status) if atual_status in status_options else 0,
            key=f"edit_status_{ticket_id}"
        )

    novo_assignee = st.text_input("Responsável", value=chamado.get("assignee", ""), key=f"edit_assignee_{ticket_id}")

    col_cancel, col_save = st.columns(2)
    with col_cancel:
        if st.button("Cancelar", use_container_width=True):
            st.rerun()
    with col_save:
        if st.button("💾 Salvar", type="primary", use_container_width=True):
            # Monta dict com os campos editados
            campos = {
                "requester": novo_requester.strip(),
                "title": novo_title.strip(),
                "description": novo_description.strip(),
                "department": novo_department,
                "category": novo_category,
                "priority": novo_priority,
                "priority_rank": ranks_map.get(novo_priority, 3),
                "assignee": novo_assignee.strip(),
                "status": novo_status,
            }

            # Validação básica
            if not campos["requester"] or not campos["title"] or not campos["description"]:
                st.error("Preencha colaborador, título e descrição.")
                return

            try:
                update_ticket(ticket_id, campos)
                st.success("Chamado atualizado")
                st.rerun()
            except Exception as e:
                st.error(f"Falha ao atualizar chamado: {e}")


def mostrar_lista(chamados):
    """Lista os chamados em tabela editável (st.data_editor)."""
    if not chamados:
        with st.container(border=True):
            st.info("Nenhum chamado registrado.")
        return

    df = pd.DataFrame(chamados)

    # Colunas para exibição e edição (inclui id para controle de deleção)
    colunas_ordem = [
        "id", "title", "requester", "department", "category",
        "priority", "assignee", "status", "created_at"
    ]
    # Filtra apenas colunas que existem no dataframe
    cols = [c for c in colunas_ordem if c in df.columns]
    df_edit = df[cols].copy()

    # Renomeia para exibição amigável (id permanece oculto)
    rename_map = {
        "id": "ID",
        "title": "Título",
        "requester": "Colaborador",
        "department": "Departamento",
        "category": "Categoria",
        "priority": "Prioridade",
        "assignee": "Responsável",
        "status": "Status",
        "created_at": "Data",
    }
    df_edit = df_edit.rename(columns=rename_map)

    # Configuração de colunas editáveis (opções dinâmicas do config)
    dept_options = get_departments()
    cat_options = get_categories()
    prio_options = [p["nome"] for p in get_priorities()]

    column_config = {
        "Título": st.column_config.TextColumn("Título", required=True, width="medium"),
        "Colaborador": st.column_config.TextColumn("Colaborador", required=True, width="medium"),
        "Departamento": st.column_config.SelectboxColumn(
            "Departamento",
            options=dept_options,
            required=True,
            width="small",
        ),
        "Categoria": st.column_config.SelectboxColumn(
            "Categoria",
            options=cat_options,
            required=True,
            width="small",
        ),
        "Prioridade": st.column_config.SelectboxColumn(
            "Prioridade",
            options=prio_options,
            required=True,
            width="small",
        ),
        "Responsável": st.column_config.SelectboxColumn(
            "Responsável",
            options=get_assignees(),
            width="medium",
        ),
        "Status": st.column_config.SelectboxColumn(
            "Status",
            options=["aberto", "pendente", "resolvido"],
            required=True,
            width="small",
        ),
        "Data": st.column_config.DatetimeColumn("Data", format="DD/MM/YYYY HH:mm", disabled=True, width="medium"),
    }

    # Editor interativo
    edited_df = st.data_editor(
        df_edit,
        column_config=column_config,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        key="editor_chamados",
    )

    # Detecta mudanças e persiste
    if not edited_df.equals(df_edit):
        # Mapeia nomes de volta para chaves originais
        reverse_map = {v: k for k, v in rename_map.items()}
        df_to_save = edited_df.rename(columns=reverse_map)

        # IDs originais
        ids_originais = set(df["id"].dropna().tolist())
        # IDs no editor após edição (a coluna virou "ID" maiúsculo após rename)
        ids_editados = set(df_to_save["id"].dropna().tolist()) if "id" in df_to_save.columns else set(df_to_save["ID"].dropna().tolist())
        # IDs removidos = estavam no original mas não no editado
        ids_removidos = ids_originais - ids_editados

        # Remove tickets deletados
        for ticket_id in ids_removidos:
            try:
                delete_ticket(ticket_id)
            except Exception as e:
                st.error(f"Erro ao remover chamado {ticket_id}: {e}")

        # Atualiza cada linha alterada/mantida
        for idx, row in df_to_save.iterrows():
            original_id = df.iloc[idx].get("id")
            if original_id and original_id not in ids_removidos:
                campos = row.to_dict()
                try:
                    update_ticket(original_id, campos)
                except Exception as e:
                    st.error(f"Erro ao atualizar chamado {original_id}: {e}")
        st.success("Alterações salvas")
        st.rerun()


def mostrar_dashboard(chamados):
    """Exibe métricas com delta e gráficos dentro de cards."""
    if not chamados:
        with st.container(border=True):
            st.info("Nenhum dado para o dashboard.")
        return

    df = pd.DataFrame(chamados)
    total = len(df)

    if "status" in df.columns:
        serie_status = df["status"]
    else:
        serie_status = pd.Series(["aberto"] * total, index=df.index)
    abertos = int((serie_status == "aberto").sum())
    altas = int((df["priority_rank"] == 1).sum()) if "priority_rank" in df.columns else 0
    medias = int((df["priority_rank"] == 2).sum()) if "priority_rank" in df.columns else 0

    def percentual(qtd):
        return f"{round(qtd / total * 100)}% do total" if total else "0% do total"

    # Métricas principais, com um delta (comparação) embaixo de cada número.
    with st.container(border=True):
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total de chamados", total, delta=f"{abertos} aberto(s)", delta_color="off")
        col2.metric("Abertos", abertos, delta=percentual(abertos), delta_color="off")
        col3.metric("Prioridade Alta", altas, delta=percentual(altas), delta_color="off")
        col4.metric("Prioridade Média", medias, delta=percentual(medias), delta_color="off")

    # Grid 2x2 para os 4 gráficos (pizza para cat/prio/dept, linha para dias)
    chart_col1, chart_col2 = st.columns(2)

    # Gráfico 1: chamados por categoria — PIZZA
    with chart_col1:
        if "category" in df.columns:
            with st.container(border=True):
                st.subheader("Por categoria")
                contagem = df["category"].fillna("Não informada").value_counts().reset_index()
                contagem.columns = ["Categoria", "Quantidade"]
                fig = px.pie(
                    contagem, values="Quantidade", names="Categoria",
                    hole=0.4, color_discrete_sequence=px.colors.qualitative.Set2
                )
                fig.update_traces(textinfo="value", hovertemplate="%{label}: %{value}<extra></extra>")
                fig.update_layout(height=300, margin=dict(t=20, b=20, l=20, r=20), showlegend=True)
                st.plotly_chart(fig, use_container_width=True)

    # Gráfico 2: chamados por prioridade — PIZZA
    with chart_col2:
        if "priority" in df.columns:
            serie_prioridade = df["priority"]
        elif "priority_rank" in df.columns:
            serie_prioridade = df["priority_rank"].map(NOME_PRIORIDADE)
        else:
            serie_prioridade = None
        if serie_prioridade is not None:
            with st.container(border=True):
                st.subheader("Por prioridade")
                contagem = (
                    serie_prioridade.value_counts()
                    .reindex(["Alta", "Média", "Baixa"], fill_value=0)
                    .reset_index()
                )
                contagem.columns = ["Prioridade", "Quantidade"]
                cores_prio = {"Alta": "#dc2626", "Média": "#f59e0b", "Baixa": "#16a34a"}
                fig = px.pie(
                    contagem, values="Quantidade", names="Prioridade",
                    hole=0.4, color="Prioridade",
                    color_discrete_map=cores_prio
                )
                fig.update_traces(textinfo="value", hovertemplate="%{label}: %{value}<extra></extra>")
                fig.update_layout(height=300, margin=dict(t=20, b=20, l=20, r=20), showlegend=True)
                st.plotly_chart(fig, use_container_width=True)

    chart_col3, chart_col4 = st.columns(2)

    # Gráfico 3: chamados por departamento — PIZZA
    with chart_col3:
        if "department" in df.columns:
            with st.container(border=True):
                st.subheader("Por departamento")
                contagem = df["department"].fillna("Não informado").value_counts().reset_index()
                contagem.columns = ["Departamento", "Quantidade"]
                fig = px.pie(
                    contagem, values="Quantidade", names="Departamento",
                    hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig.update_traces(textinfo="value", hovertemplate="%{label}: %{value}<extra></extra>")
                fig.update_layout(height=300, margin=dict(t=20, b=20, l=20, r=20), showlegend=True)
                st.plotly_chart(fig, use_container_width=True)

    # Gráfico 4: evolução dos chamados por dia — BARRAS
    with chart_col4:
        if "created_at" in df.columns:
            dias = pd.to_datetime(df["created_at"], errors="coerce").dt.date
            if dias.notna().any():
                with st.container(border=True):
                    st.subheader("Por dia")
                    por_dia = dias.value_counts(dropna=True).sort_index().reset_index()
                    por_dia.columns = ["Dia", "Quantidade"]
                    # Ordena por data
                    por_dia = por_dia.sort_values("Dia")
                    # Converte para string para categoria ordenada no eixo X
                    por_dia["Dia_str"] = por_dia["Dia"].astype(str)
                    fig = px.bar(
                        por_dia, x="Dia_str", y="Quantidade",
                        text_auto=False,
                        category_orders={"Dia_str": por_dia["Dia_str"].tolist()}
                    )
                    fig.update_layout(
                        height=300, margin=dict(t=20, b=20, l=20, r=20),
                        xaxis_title="", yaxis_title="Quantidade",
                        xaxis=dict(showgrid=False, tickangle=0),
                        yaxis=dict(showgrid=True, gridcolor="#e5e7eb"),
                        plot_bgcolor="rgba(0,0,0,0)",
                    )
                    fig.update_traces(marker_color="#2563eb", marker_line_width=0)
                    st.plotly_chart(fig, use_container_width=True)




# ---------------------------------------------------------------------------
# Barra lateral: navegação + login para painel técnico
# ---------------------------------------------------------------------------
def barra_lateral():
    """
    Monta a sidebar com navegação entre Abrir Chamado e Painel Técnico.
    Painel técnico exige login simples (admin/admin).
    Retorna a página atual e, se for painel, as seções escolhidas.
    """
    # Inicializa estado de autenticação e página
    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False
    if "pagina_atual" not in st.session_state:
        st.session_state.pagina_atual = "abrir"

    st.sidebar.title("🎫 LiveMode Chamados")
    st.sidebar.caption("Sistema de triagem e acompanhamento")

    # SEMPRE mostra as duas opções de navegação
    opcoes = ["📝 Abrir chamado", "🔧 Painel técnico"]
    opcao = st.sidebar.radio(
        "Navegação",
        opcoes,
        index=0 if st.session_state.pagina_atual == "abrir" else 1,
        key="nav_radio",
    )

    # Se clicou em Abrir chamado
    if opcao == "📝 Abrir chamado":
        st.session_state.pagina_atual = "abrir"
        return "abrir", []

    # Se clicou em Painel técnico
    st.session_state.pagina_atual = "painel"

    # Se não autenticado, mostra login e retorna para abrir
    if not st.session_state.autenticado:
        st.sidebar.header("🔐 Acesso ao Painel Técnico")
        st.sidebar.caption("Login demo: admin / admin")

        with st.sidebar.form("form_login_painel"):
            usuario = st.text_input("Usuário", label_visibility="collapsed", placeholder="Usuário")
            senha = st.text_input("Senha", type="password", label_visibility="collapsed", placeholder="Senha")
            entrar = st.form_submit_button("Entrar", type="primary", use_container_width=True)

        if entrar:
            if usuario.strip() == USUARIO_ADMIN and senha == SENHA_ADMIN:
                st.session_state.autenticado = True
                st.rerun()
            else:
                st.sidebar.error("Usuário ou senha inválidos.")
        return "abrir", []  # não logado -> volta para abrir

    # Autenticado: mostra apenas logout. As seções do painel são fixas.
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.autenticado = False
        st.session_state.pagina_atual = "abrir"
        st.rerun()

    return "painel", SECOES_FIXAS


# ---------------------------------------------------------------------------
# Páginas
# ---------------------------------------------------------------------------
def pagina_abrir_chamado():
    """Página pública: formulário simples para o colaborador."""
    st.markdown(
        """
        <div class="hero">
            <h1>🎫 LiveMode Chamados</h1>
            <p>Abra um chamado em poucos segundos — nossa equipe cuida do resto.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.header("Abrir chamado")

    with st.container(border=True):
        with st.form("form_abertura"):
            colaborador = st.text_input("Seu nome (colaborador)", placeholder="Ex.: Ana Silva")
            titulo = st.text_input("Título", placeholder="Resumo curto do problema")
            descricao = st.text_area("Descrição", placeholder="Detalhes do que está acontecendo...")
            departamento = st.selectbox(
                "Departamento",
                get_departments(),
            )
            enviado = st.form_submit_button("Abrir chamado", type="primary")

    if enviado:
        titulo_limpo = titulo.strip()
        descricao_limpa = descricao.strip()
        colaborador_limpo = colaborador.strip()

        if not titulo_limpo or not descricao_limpa or not departamento or not colaborador_limpo:
            st.warning("Preencha todos os campos: nome, título, descrição e departamento.")
        else:
            # A triagem recebe exatamente o contrato combinado:
            # um dict apenas com title, description e department.
            entrada_triagem = {
                "title": titulo_limpo,
                "description": descricao_limpa,
                "department": departamento,
            }

            try:
                resultado_triagem = triage_ticket(entrada_triagem)
            except Exception:
                # Mensagem simples, sem mostrar detalhes técnicos (stacktrace).
                st.error("Não foi possível classificar o chamado. Nada foi salvo; tente novamente.")
            else:
                # Monta o chamado completo: id/data novos, status inicial,
                # dados do formulário e resultado da triagem do contrato.
                chamado = {
                    "id": str(uuid.uuid4()),
                    "title": titulo_limpo,
                    "description": descricao_limpa,
                    "department": departamento,
                    "requester": colaborador_limpo,
                    "status": "aberto",
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "category": resultado_triagem.get("category"),
                    "priority": resultado_triagem.get("priority"),
                    "priority_rank": resultado_triagem.get("priority_rank"),
                    "assignee": resultado_triagem.get("assignee"),
                    "reason": resultado_triagem.get("reason"),
                }

                try:
                    add_ticket(chamado)
                except Exception:
                    st.error("Não foi possível salvar o chamado. Tente novamente.")
                else:
                    st.success("✅ Chamado aberto e salvo com sucesso!")
                    st.info(
                        f"Classificação: **{chamado['category']}** — "
                        f"Prioridade **{chamado['priority']}** — "
                        f"Responsável sugerido: **{chamado['assignee']}**"
                    )


def pagina_painel_tecnico(chamados_ordenados):
    """Página do técnico: Chamados e Dashboard fixos, um abaixo do outro."""
    try:
        chamados = load_tickets() or []
    except Exception:
        st.error("Não foi possível carregar os chamados.")
        chamados = []

    chamados_ordenados = ordenar_chamados(chamados)

    # Hero com título e botão de compartilhamento (⋮) no canto direito
    st.markdown(
        """
        <div class="hero" style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
            <div>
                <h1 style="margin: 0 0 0.25rem 0;">🔧 Painel Técnico</h1>
                <p style="margin: 0;">Chamados e indicadores em um só lugar.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Seções fixas, sempre nesta ordem
    st.header(SECAO_LISTA)
    mostrar_lista(chamados_ordenados)

    st.header(SECAO_DASHBOARD)
    mostrar_dashboard(chamados_ordenados)


# ---------------------------------------------------------------------------
# Fluxo principal: navegação entre Abrir Chamado e Painel Técnico
# ---------------------------------------------------------------------------
pagina, secoes_escolhidas = barra_lateral()

if pagina == "abrir":
    pagina_abrir_chamado()
else:
    pagina_painel_tecnico([])
