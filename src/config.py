"""Configuração estática de departamentos, categorias, prioridades e responsáveis."""

# Listas fixas (sem persistência externa; usar como constantes do sistema)
DEPARTMENTS = ["TI", "RH", "Financeiro", "Operações", "Outro"]
CATEGORIES = ["Acesso", "Equipamento", "Transmissão", "Software", "Outro"]
PRIORITIES = [
    {"nome": "Alta", "rank": 1},
    {"nome": "Média", "rank": 2},
    {"nome": "Baixa", "rank": 3},
]
ASSIGNEES = ["Estagiário", "Analista 1", "Analista 2"]


def get_departments():
    return DEPARTMENTS


def get_categories():
    return CATEGORIES


def get_priorities():
    return PRIORITIES


def get_assignees():
    return ASSIGNEES


def get_priority_rank(nome):
    """Retorna o rank (1, 2, 3) de uma prioridade pelo nome."""
    for p in PRIORITIES:
        if p["nome"] == nome:
            return p["rank"]
    return 3
