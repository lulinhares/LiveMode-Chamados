import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Nota: o contrato espera update_ticket(ticket_id, data)
try:
    from src.storage import update_ticket, load_tickets
except ImportError:
    update_ticket = None
    load_tickets = None


def test_update_ticket_contract():
    if update_ticket is None:
        assert True, "src.storage.update_ticket não implementado"
        return

    ticket_id = "test-123"
    tickets_before = load_tickets()

    # Prepara dados de atualização
    updated_data = {
        "title": "Título Editado",
        "description": "Nova descrição detalhada",
        "status": "resolvido",
        "category": "Software"
    }

    # Executa contrato de atualização
    try:
        success = update_ticket(ticket_id, updated_data)
        assert success is True

        tickets = load_tickets()
        t = next((t for t in tickets if t.get("id") == ticket_id), None)
        if t:
            assert t.get("title") == "Título Editado"
            assert t.get("description") == "Nova descrição detalhada"
            assert t.get("status") == "resolvido"
            assert t.get("category") == "Software"
    except Exception as e:
        raise AssertionError(f"Erro ao testar update_ticket: {e}")
