"""
Módulo de armazenamento local para chamados do LiveMode Chamados.
Usa arquivo JSON local em pasta de dados dentro do projeto.
"""

import json
import os
from pathlib import Path

# Caminho padrão para o arquivo JSON (dentro do diretório do projeto)
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "tickets.json"


def _ensure_data_dir():
    """Garante que o diretório de dados existe."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _load_tickets_internal():
    """Carrega tickets do arquivo JSON. Retorna lista vazia se arquivo não existe.
    Em caso de JSON inválido retorna lista vazia sem modificar o arquivo."""
    if not DATA_FILE.exists():
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, IOError, OSError):
        # JSON inválido ou erro de leitura: retorna vazio sem apagar/reescrever
        return []


def _save_tickets_internal(tickets):
    """Salva a lista de tickets no arquivo JSON."""
    _ensure_data_dir()
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(tickets, f, ensure_ascii=False, indent=2)


def add_ticket(ticket):
    """
    Adiciona um novo ticket e persiste em JSON local.

    Args:
        ticket (dict): Dicionário do ticket a ser adicionado

    Returns:
        dict: O ticket adicionado (com os dados persistence)

    Raises:
        ValueError: Se ticket não for um dicionário válido
    """
    if not isinstance(ticket, dict):
        raise ValueError("O ticket deve ser um dicionário")

    tickets = _load_tickets_internal()
    tickets.append(ticket)
    _save_tickets_internal(tickets)
    return ticket


def load_tickets():
    """
    Carrega todos os tickets armazenados.

    Returns:
        list: Lista de tickets. Retorna lista vazia se o arquivo não existe
        ou se o JSON está inválido (sem apagar/reescrever automaticamente).
    """
    return _load_tickets_internal()


def update_ticket_status(ticket_id, novo_status):
    """
    Atualiza o status de um ticket existente pelo id.

    Args:
        ticket_id (str): ID do ticket a atualizar
        novo_status (str): Novo status ("aberto", "pendente" ou "resolvido")

    Returns:
        bool: True se atualizado com sucesso, False caso contrário
    """
    if not isinstance(ticket_id, str) or not isinstance(novo_status, str):
        return False

    tickets = _load_tickets_internal()
    for ticket in tickets:
        if ticket.get("id") == ticket_id:
            ticket["status"] = novo_status
            _save_tickets_internal(tickets)
            return True

    return False


def update_ticket(ticket_id, campos_dict):
    """
    Atualiza campos de um ticket existente e persiste a altera��o.

    Args:
        ticket_id: Identificador do ticket.
        campos_dict (dict): Campos e valores a atualizar.

    Returns:
        dict: Ticket atualizado.

    Raises:
        ValueError: Se o ticket n�o for encontrado ou campos_dict n�o for dict.
    """
    if not isinstance(campos_dict, dict):
        raise ValueError("campos_dict deve ser um dicion�rio")

    tickets = _load_tickets_internal()
    for ticket in tickets:
        if ticket.get("id") == ticket_id:
            ticket.update(campos_dict)
            _save_tickets_internal(tickets)
            return ticket

    raise ValueError(f"Ticket com id '{ticket_id}' n�o encontrado")


def delete_ticket(ticket_id):
    """
    Remove um ticket pelo ID e persiste a alteração.

    Args:
        ticket_id: Identificador do ticket a deletar.

    Returns:
        bool: True se deletado com sucesso, False se o ID não foi encontrado.
    """
    tickets = _load_tickets_internal()
    original_len = len(tickets)
    tickets = [t for t in tickets if t.get("id") != ticket_id]

    if len(tickets) < original_len:
        _save_tickets_internal(tickets)
        return True
    return False
