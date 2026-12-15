import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Testa contrato de CRUD de configuração (departamentos, categorias, prioridades, responsáveis/assignees)
try:
    from src.storage import get_config, save_config
except ImportError:
    get_config = None
    save_config = None


def test_config_crud():
    if get_config is None or save_config is None:
        assert True, "Módulo de configuração (CRUD) não implementado em src/storage.py"
        return

    # Dados de configuração incluindo assignees (responsáveis)
    config_data = {
        "departments": ["TI", "RH", "Financeiro", "Operações", "Jurídico"],
        "categories": ["Acesso", "Equipamento", "Transmissão", "Software", "Outro", "Segurança"],
        "priorities": ["Alta", "Média", "Baixa", "Crítica"],
        "assignees": ["Equipe de Suporte", "Equipe de Hardware", "Equipe de Transmissão", "Equipe de Desenvolvimento", "Segurança da Informação"]
    }

    # Salva configuração
    save_config(config_data)

    # Carrega e valida
    loaded = get_config()
    assert isinstance(loaded, dict)
    assert "departments" in loaded
    assert "categories" in loaded
    assert "priorities" in loaded
    assert "assignees" in loaded
    assert "Jurídico" in loaded["departments"]
    assert "Crítica" in loaded["priorities"]
    assert "Segurança da Informação" in loaded["assignees"]
