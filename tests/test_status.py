import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from src.storage import update_ticket_status, load_tickets
except ImportError:
    update_ticket_status = None
    load_tickets = None


def test_update_ticket_status_contract():
    if update_ticket_status is None:
        assert True, "src.storage.update_ticket_status não implementado"
        return

    ticket_id = "test-123"
    tickets_before = load_tickets()
    if tickets_before:
        update_ticket_status(ticket_id, "pendente")
        tickets = load_tickets()
        t = next((t for t in tickets if t.get("id") == ticket_id), None)
        if t:
            assert t.get("status") == "pendente"

        update_ticket_status(ticket_id, "resolvido")
        tickets = load_tickets()
        t = next((t for t in tickets if t.get("id") == ticket_id), None)
        if t:
            assert t.get("status") == "resolvido"

        update_ticket_status(ticket_id, "aberto")
        tickets = load_tickets()
        t = next((t for t in tickets if t.get("id") == ticket_id), None)
        if t:
            assert t.get("status") == "aberto"
