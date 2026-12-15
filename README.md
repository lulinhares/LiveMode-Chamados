# LiveMode Chamados

> **Protótipo de sistema de triagem e gestão de chamados internos** — desenvolvido como case técnico para processo seletivo na LiveMode.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68+-red.svg)
![Plotly](https://img.shields.io/badge/Plotly-5.0+-orange.svg)
![Tests](https://img.shields.io/badge/Tests-6%20suites-green.svg)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)

---

## 📸 Demo

> **Login demo:** `admin` / `admin`

### Fluxo principal

| Visão Colaborador | Visão Técnica |
|---|---|
| Formulário simples para abrir chamado | Dashboard com métricas e gráficos |
| Triagem automática (categoria + prioridade) | Tabela editável inline (status, prioridade, responsável) |
| Validação de campos | Deleção de chamados |
| Feedback visual da classificação | Exportação CSV/Excel |

> 💡 **Dica:** Grave uma rápida demonstração (30-60s) mostrando: abrir chamado → login técnico → editar tabela → dashboard → exportar. Inclua o GIF/MP4 aqui no README.

---

## 🚀 Como rodar localmente

### Pré-requisitos
- **Python 3.10+**
- `git` (para clonar)

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/LiveMode-Chamados.git
cd LiveMode-Chamados

# 2. Crie e ative o ambiente virtual
python3 -m venv .venv
source .venv/bin/activate      # Linux / macOS
# .venv\Scripts\activate       # Windows (PowerShell)

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute a aplicação
streamlit run app.py
```


### Credenciais de demonstração
| Perfil | Usuário | Senha |
|---|---|---|
| **Técnico (Painel)** | `admin` | `admin` |
| **Colaborador** | — | (não precisa de login) |

---

## 🏗️ Arquitetura do Projeto

```
LiveMode-Chamados/
├── app.py                 # Aplicação principal (Streamlit)
├── requirements.txt       # Dependências
├── .gitignore             # Ignora venv, __pycache__, dados locais
├── README.md              # Este arquivo
├── data/
│   ├── tickets.json       # Persistência local (criado automaticamente)
│   └── config.json        # (se houver configurações salvas)
├── src/
│   ├── triage.py          # Motor de triagem (palavras-chave → categoria/prioridade/responsável)
│   ├── storage.py         # Camada de persistência (JSON + CRUD)
│   ├── config.py          # Listas estáticas (departamentos, categorias, prioridades, responsáveis)
│   └── notion_client.py   # Placeholder para integração futura com Notion
└── tests/
    ├── test_triage.py       # 5 cenários de triagem
    ├── test_storage.py      # CRUD + delete
    ├── test_integration.py  # Fluxo completo
    ├── test_status.py       # update_ticket_status
    ├── test_update_ticket.py # update_ticket
    └── test_config.py       # Getters de configuração
```

### Fluxo de dados

```
Colaborador preenche formulário
        ↓
Motor de triagem (src/triage.py)
  • Palavras-chave → Categoria
  • Categoria → Prioridade (Alta/Média/Baixa)
  • Prioridade → Responsável (Alta→Analista 1/2, Média→revezam 3, Baixa→Estagiário)
        ↓
Persistência local (src/storage.py → data/tickets.json)
        ↓
Painel Técnico
  • Tabela editável (st.data_editor)
  • Dashboard (Plotly: pizza + barras)
  • Exportação CSV/Excel
```

---

## ✨ Funcionalidades Implementadas

### 🎯 Para Colaboradores
- [x] Formulário intuitivo (nome, título, descrição, departamento)
- [x] Validação de campos obrigatórios
- [x] Triagem automática instantânea
- [x] Feedback visual da classificação (categoria, prioridade, responsável sugerido)

### 🔧 Para Técnicos (Painel com login)
- [x] **Autenticação simples** (admin/admin)
- [x] **Lista de chamados** — tabela editável inline:
  - Status (aberto/pendente/resolvido)
  - Prioridade (Alta/Média/Baixa)
  - Responsável (Estagiário, Analista 1, Analista 2)
  - Departamento, Categoria
  - **Deleção de linhas** com persistência
- [x] **Dashboard interativo** (Plotly):
  - Métricas: Total, Abertos, Alta, Média
  - Gráficos de pizza: Categoria, Prioridade, Departamento
  - Gráfico de barras: Evolução por dia (apenas datas)
- [x] **Exportação** para CSV e Excel (.xlsx)
- [x] **Responsável automático por prioridade**:
  - **Alta** → Analista 1 ou 2 (revezam)
  - **Média** → Revezamento entre Estagiário, Analista 1, Analista 2
  - **Baixa** → Estagiário

### ⚙️ Configuração
- [x] Listas estáticas centralizadas em `src/config.py`:
  - Departamentos (TI, RH, Financeiro, Operações, Outro)
  - Categorias (Acesso, Equipamento, Transmissão, Software, Outro)
  - Prioridades (Alta=1, Média=2, Baixa=3)
  - Responsáveis (Estagiário, Analista 1, Analista 2)

### 🔌 Integrações (Placeholders)
- [x] `src/notion_client.py` — cliente para API oficial do Notion (requer `NOTION_TOKEN` e `NOTION_DATABASE_ID`)

---

## 🧪 Testes

```bash
# Rodar todos os testes
python -m pytest tests/ -v

# Ou individualmente
python tests/test_triage.py
python tests/test_storage.py
python tests/test_integration.py
python tests/test_status.py
python tests/test_update_ticket.py
python tests/test_config.py
```

**Cobertura:** 6 suítes de teste → **100% passando** ✅

---

## 🔮 Próximos Passos (Roadmap)

> *Não implementados nesta versão por escopo/tempo, mas planejados para evolução do produto.*

### 🎯 Curto Prazo (Qualidade & Usabilidade)
- [ ] **Matriz Urgência × Impacto** na triagem (substituir regra fixa por categoria)
  - Urgência: palavras-chave ("agora", "parou", "crítico", "fora do ar")
  - Impacto: palavras-chave ("todos", "sistema todo", "empresa toda")
  - Combinação define prioridade final
- [ ] **Critérios visíveis** no painel: mostrar urgência/impacto detectados
- [ ] **Ajuste manual** de urgência/impacto pelo técnico

### 🤖 Médio Prazo (Inteligência & Automação)
- [ ] **Integração com IA** para sugestão de solução
  - Opção A: Script externo agendado (cron/GitHub Actions) lê CSV → LLM → salva sugestão
  - Opção B: Webhook (n8n/Make/Zapier) → IA → callback
  - Opção C: Botão "🤖 Sugerir solução" no painel → chamada direta à API
- [ ] **Classificação semântica** (embeddings) além de palavras-chave
- [ ] **Detecção de duplicatas** (chamados similares já abertos)

### 🚀 Longo Prazo (Produção & Escala)
- [ ] **Migração JSON → SQLite** (concorrência, ACID, zero config)
- [ ] **Containerização** (Docker + docker-compose)
- [ ] **Autenticação real** (SSO: Google Workspace, Azure AD, LDAP / bcrypt local)
- [ ] **Notificações** (e-mail, Slack, Teams via webhook)
- [ ] **SLA & Relatórios** (campos `sla_deadline`, `resolved_at`, dashboard de SLA)
- [ ] **Backup automatizado** (cron diário + rotação)
- [ ] **Deploy** (Docker + nginx reverse proxy + systemd service / cloud)
- [ ] **Testes de carga** e **CI/CD** (GitHub Actions)

---

## 🛠️ Stack Tecnológica

| Camada | Tecnologia |
|---|---|
| **Frontend/Backend** | Streamlit 1.68+ |
| **Data/Visualization** | Pandas 3.1+, Plotly 5.2+ |
| **Persistência** | JSON local (arquivo) |
| **Exportação** | openpyxl (Excel), CSV nativo |
| **Testes** | Python stdlib (sem pytest) |
| **Ambiente** | Python 3.10+, venv |

---

## 📝 Licença

Este projeto é um **case técnico** para fins de avaliação. Código aberto para fins educacionais e de portfólio.

---

## 👨‍💻 Autor

Desenvolvido como case técnico para processo seletivo na **LiveMode**.

---

> **Dica para recrutadores:** O código está organizado em camadas (UI → Triagem → Storage → Config), com testes automatizados e separação de responsabilidades. Fácil de estender, testar e manter.