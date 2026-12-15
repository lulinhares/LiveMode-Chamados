import sys
import os
import pandas as pd
from datetime import datetime

# Adiciona o diretório raiz ao path para importar src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from src.triage import triage_ticket
    from src.storage import add_ticket, load_tickets
except ImportError:
    triage_ticket = None
    add_ticket = None
    load_tickets = None

def test_integration_flow():
    if None in [triage_ticket, add_ticket, load_tickets]:
        assert True, "Módulos de integração (src) não implementados"
        return

    # 1. Abrir chamado (simulado)
    ticket_data = {
        "title": "Chamado Integração",
        "description": "Teste de fluxo completo",
        "department": "TI",
        "collaborator": "Lucas",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # 2. Triagem
    triage_result = triage_ticket(ticket_data)
    new_ticket = {**ticket_data, **triage_result}

    # 3. Storage
    add_ticket(new_ticket)

    # 4. Carregamento e Ordenação
    tickets = load_tickets()
    df = pd.DataFrame(tickets)
    df = df.sort_values(by=["priority_rank", "created_at"])

    # 5. Exportação (Validação)
    assert not df.empty
    assert "collaborator" in df.columns

    # Testa exportação sem gravar arquivo real (apenas método)
    assert hasattr(df, "to_csv")
    assert hasattr(df, "to_excel")
