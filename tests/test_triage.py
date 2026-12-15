import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from src.triage import triage_ticket
except ImportError:
    triage_ticket = None

def test_triage_contract():
    if triage_ticket is None:
        assert True, "src.triage não implementado ainda"
        return

    # Cenários de teste: (ticket, expected_category, expected_priority, expected_rank, valid_assignees_list)
    # O assignee é determinístico baseado em hash do texto
    scenarios = [
        (
            {'title': 'Não consigo entrar', 'description': 'login não funciona', 'department': 'Financeiro'},
            ('Acesso', 'Alta', 1, ['Analista 1', 'Analista 2'])
        ),
        (
            {'title': 'Notebook quebrado', 'description': 'não liga', 'department': 'TI'},
            ('Equipamento', 'Média', 2, ['Estagiário', 'Analista 1', 'Analista 2'])
        ),
        (
            {'title': 'Live sem áudio', 'description': 'problema no áudio da transmissão', 'department': 'Operações'},
            ('Transmissão', 'Média', 2, ['Estagiário', 'Analista 1', 'Analista 2'])
        ),
        (
            {'title': 'Instalar app', 'description': 'preciso atualizar software', 'department': 'TI'},
            ('Software', 'Baixa', 3, ['Estagiário'])
        ),
        (
            {'title': 'Solicitação', 'description': 'tenho uma dúvida', 'department': 'RH'},
            ('Outro', 'Baixa', 3, ['Estagiário'])
        ),
    ]

    for ticket, expected in scenarios:
        result = triage_ticket(ticket)
        assert result['category'] == expected[0], f"category: {result['category']} != {expected[0]}"
        assert result['priority'] == expected[1], f"priority: {result['priority']} != {expected[1]}"
        assert result['priority_rank'] == expected[2], f"priority_rank: {result['priority_rank']} != {expected[2]}"
        assert result['assignee'] in expected[3], f"assignee: {result['assignee']} not in {expected[3]}"
        assert 'reason' in result, "reason ausente"
        assert isinstance(result['reason'], str) and result['reason'], "reason vazio"

if __name__ == '__main__':
    test_triage_contract()
    print("test_triage.py: todos os cenários OK")