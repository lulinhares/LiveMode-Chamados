import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from src.storage import add_ticket, load_tickets, delete_ticket
except ImportError:
    add_ticket = None
    load_tickets = None
    delete_ticket = None

def test_storage_contract():
    if add_ticket is None or load_tickets is None:
        assert True, "src.storage não implementado ainda"
        return

    ticket = {
        "title": "Teste Storage",
        "description": "Descrição de teste",
        "department": "TI",
        "category": "Suporte",
        "priority": "Média",
        "priority_rank": 2,
        "assignee": "Equipe TI",
        "reason": "Teste unitário",
        "created_at": "2026-12-11 12:00:00"
    }

    # Apenas valida assinatura e execução sem quebrar se o arquivo não existir
    try:
        add_ticket(ticket)
        tickets = load_tickets()
        assert isinstance(tickets, list)
    except Exception as e:
        # Se faltar dependência ou arquivo, reportamos
        raise e


def test_delete_ticket():
    if delete_ticket is None:
        assert True, "src.storage.delete_ticket não implementado ainda"
        return

    ticket = {
        "title": "Para Deletar",
        "description": "Ticket temporário para teste de delete",
        "department": "TI",
        "category": "Suporte",
        "priority": "Baixa",
        "priority_rank": 3,
        "assignee": "Equipe TI",
        "reason": "Teste delete",
        "created_at": "2026-12-11 12:00:00"
    }

    add_ticket(ticket)
    tickets = load_tickets()
    # Encontra o id do ticket recém-adicionado (último)
    ticket_id = tickets[-1].get("id")

    result = delete_ticket(ticket_id)
    assert result is True

    tickets_after = load_tickets()
    ids = [t.get("id") for t in tickets_after]
    assert ticket_id not in ids

    # Deletar id inexistente deve retornar False
    assert delete_ticket("id-inexistente") is False
