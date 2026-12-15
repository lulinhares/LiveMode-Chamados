"""Triagem determinística por palavras-chave."""

import re

try:
    from src.config import get_categories, get_priorities, get_priority_rank, get_assignees
except ImportError:
    from config import get_categories, get_priorities, get_priority_rank, get_assignees

# Palavras-chave mantidas aqui; as categorias válidas vêm da configuração.
KEYWORDS = {
    "Acesso": ["login", "acesso", "senha", "perfil", "usuário", "autenticar", "cadastrar"],
    "Equipamento": ["dispositivo", "hardware", "máquina", "impressora", "notebook", "tablet", "celular", "equipamento"],
    "Transmissão": ["stream", "transmissão", "vídeo", "áudio", "live", "streaming", "chat"],
    "Software": ["bug", "erro", "crash", "atualizar", "instalar", "configurar", "software", "aplicativo", "programa"],
    "Outro": ["preciso", "ajuda", "dúvida", "solicitar", "outro"],
}

_PRIORITY_BY_CATEGORY = {
    "Acesso": "Alta",
    "Equipamento": "Média",
    "Transmissão": "Média",
    "Software": "Baixa",
    "Outro": "Baixa",
}


def triage_ticket(ticket):
    """Classifica um ticket usando somente título e descrição."""
    text = f"{ticket.get('title', '')} {ticket.get('description', '')}".lower()
    configured = set(get_categories())
    valid_categories = [name for name in KEYWORDS if name in configured]
    best_category = "Outro" if "Outro" in configured else (valid_categories[0] if valid_categories else "Outro")
    best_score = 0

    for category in valid_categories:
        score = sum(
            1 for keyword in KEYWORDS[category]
            if re.search(rf"\b{re.escape(keyword)}\b", text)
        )
        if score > best_score:
            best_category, best_score = category, score

    priority = _PRIORITY_BY_CATEGORY.get(best_category, "Baixa")

    # Responsável baseado na prioridade (não mais na categoria)
    # Alta → Analista 2 ou Analista 1 (revezam)
    # Média → reveza entre os 3
    # Baixa → Estagiário
    assignees = get_assignees()
    estagiario = "Estagiário" if "Estagiário" in assignees else assignees[0]
    analista1 = "Analista 1" if "Analista 1" in assignees else (assignees[1] if len(assignees) > 1 else assignees[0])
    analista2 = "Analista 2" if "Analista 2" in assignees else (assignees[2] if len(assignees) > 2 else assignees[0])

    # Alterna entre Analista 1 e 2 para Alta (usa hash do texto para determinismo)
    if priority == "Alta":
        assignee = analista2 if (hash(text) % 2 == 0) else analista1
    elif priority == "Média":
        # Revezamento entre os 3
        idx = hash(text) % 3
        assignee = [estagiario, analista1, analista2][idx]
    else:  # Baixa
        assignee = estagiario

    return {
        "category": best_category,
        "priority": priority,
        "priority_rank": get_priority_rank(priority),
        "assignee": assignee,
        "reason": f"Categoria determinada por palavras-chave: '{best_category}' (score: {best_score})",
    }
