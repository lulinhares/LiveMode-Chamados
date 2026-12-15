"""
Módulo de integração opcional com a API oficial do Notion.
Usa o SDK oficial `notion-client` quando disponível.
Sem chamadas de rede durante importação ou testes unitários.

Limitações:
- Requer o pacote `notion-client` instalado (pip install notion-client)
- Requer credenciais via variáveis de ambiente: NOTION_TOKEN e NOTION_DATABASE_ID
- Sem rede ou credenciais, a integração não pode ser validada
- Nunca armazene tokens no código-fonte
"""

import os


def create_notion_page(ticket, debug=False):
    """
    Cria uma página no Notion a partir de um ticket.

    Esta função exige credenciais configuradas e só deve ser chamada
    quando a integração real for desejada.

    Args:
        ticket (dict): Dicionário com dados do ticket
        debug (bool): Se True, imprime informações de depuração

    Returns:
        dict: Resposta da API do Notion se sucesso

    Raises:
        RuntimeError: Se NOTION_TOKEN ou NOTION_DATABASE_ID não estiverem configurados
        ImportError: Se o pacote `notion-client` não estiver instalado
    """
    # Verifica credenciais primeiro (sem importar o SDK)
    token = os.environ.get('NOTION_TOKEN')
    database_id = os.environ.get('NOTION_DATABASE_ID')

    if not token:
        raise RuntimeError(
            "NOTION_TOKEN não configurado. "
            "Defina a variável de ambiente NOTION_TOKEN com o token de integração do Notion."
        )

    if not database_id:
        raise RuntimeError(
            "NOTION_DATABASE_ID não configurado. "
            "Defina a variável de ambiente NOTION_DATABASE_ID com o ID da base de dados do Notion."
        )

    # Importa o SDK apenas quando necessário (lazy import)
    try:
        from notion_client import Client
    except ImportError as e:
        raise ImportError(
            "O pacote `notion-client` não está instalado. "
            "Instale com: pip install notion-client"
        ) from e

    # Cria cliente e tenta criar página
    # ATENÇÃO: Esta função faz chamada de rede real quando executada
    client = Client(auth=token)

    if debug:
        print(f"[DEBUG] Criando página no Notion na base {database_id}")
        print(f"[DEBUG] Ticket: {ticket}")

    # Estrutura base da página
    # Nota: Os nomes de propriedades devem corresponder ao schema da base no Notion
    page_data = {
        "parent": {"type": "database_id", "database_id": database_id},
        "properties": {
            "Título": {
                "title": [
                    {
                        "type": "text",
                        "text": {"content": ticket.get('title', 'Sem título')}
                    }
                ]
            }
        }
    }

    # Adiciona campos opcionais se presentes no ticket
    if 'category' in ticket:
        page_data["properties"]["Categoria"] = {
            "select": {"name": ticket['category']}
        }

    if 'priority' in ticket:
        page_data["properties"]["Prioridade"] = {
            "select": {"name": ticket['priority']}
        }

    if 'description' in ticket:
        page_data["properties"]["Descrição"] = {
            "rich_text": [
                {
                    "type": "text",
                    "text": {"content": ticket['description'][:2000]}  # Limite do Notion
                }
            ]
        }

    result = client.pages.create(**page_data)

    if debug:
        print(f"[DEBUG] Página criada: {result.get('id', 'N/A')}")

    return result


def check_credentials():
    """
    Verifica se as credenciais do Notion estão configuradas.

    Returns:
        bool: True se NOTION_TOKEN e NOTION_DATABASE_ID estão definidos
    """
    token = os.environ.get('NOTION_TOKEN')
    database_id = os.environ.get('NOTION_DATABASE_ID')
    return bool(token and database_id)
