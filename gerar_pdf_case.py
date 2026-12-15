#!/usr/bin/env python3
"""
Script para gerar PDF do case LiveMode - 11 slides (paisagem 16:9)
Foco: protótipo real com regras determinísticas, saída estruturada pronta para IA
"""

from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image
import os

# Configurações - PAISAGEM 16:9
LARGURA, ALTURA = landscape(A4)  # 29.7cm x 21cm
COR_PRINCIPAL = colors.HexColor('#1E40AF')  # Azul principal
COR_SECUNDARIA = colors.HexColor('#3B82F6')  # Azul claro
COR_DESTAQUE = colors.HexColor('#F59E0B')  # Laranja/Amarelo
COR_TEXTO = colors.HexColor('#1F2937')  # Cinza escuro
COR_SUCESSO = colors.HexColor('#16A34A')  # Verde
COR_AVISO = colors.HexColor('#F59E0B')  # Amarelo
COR_ERRO = colors.HexColor('#DC2626')  # Vermelho

SCREENSHOTS_DIR = "screenshots"
OUTPUT_PDF = "Case_LiveMode_Triagem_IA.pdf"

# Dimensões úteis
MARGEM = 1.5 * cm
LARGURA_UTIL = LARGURA - 2 * MARGEM
CENTRO_X = LARGURA / 2


def add_header(c, titulo, slide_num, total=11):
    """Cabeçalho com título e número do slide"""
    c.setFillColor(COR_PRINCIPAL)
    c.rect(0, ALTURA - 1.8*cm, LARGURA, 1.8*cm, fill=True, stroke=False)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(MARGEM, ALTURA - 1.3*cm, titulo)

    c.setFont("Helvetica", 10)
    c.drawRightString(LARGURA - MARGEM, ALTURA - 1.3*cm, f"Slide {slide_num}/{total}")


def add_footer(c):
    """Rodapé simples"""
    c.setFillColor(colors.grey)
    c.setFont("Helvetica", 7)
    c.drawCentredString(CENTRO_X, 0.7*cm, "Case LiveMode | Triagem de Chamados | Dezembro 2026")


def add_screenshot(c, filename, x, y, max_width, max_height):
    """Adiciona screenshot mantendo proporção"""
    img_path = os.path.join("screenshots", filename)
    if os.path.exists(img_path):
        try:
            img = Image.open(img_path)
            img_width, img_height = img.size
            aspect = img_height / img_width

            if aspect > max_height/max_width:
                new_height = max_height
                new_width = max_height / aspect
            else:
                new_width = max_width
                new_height = max_width * aspect

            # Centralizar horizontalmente
            center_x = CENTRO_X - new_width/2
            c.drawImage(img_path, center_x, y - new_height, width=new_width, height=new_height, preserveAspectRatio=True, mask='auto')
        except Exception:
            pass


def draw_card(c, x, y, width, height, title, bullets, title_color=COR_PRINCIPAL, bg_color=None):
    """Desenha um card com título e bullets"""
    if bg_color:
        c.setFillColor(bg_color)
        c.rect(x, y - height, width, height, fill=True, stroke=False)
        text_color = colors.white
    else:
        c.setStrokeColor(colors.HexColor('#E5E7EB'))
        c.setLineWidth(1)
        c.rect(x, y - height, width, height, fill=False, stroke=True)
        text_color = colors.HexColor('#1F2937')

    c.setFillColor(title_color)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x + 0.5*cm, y - 0.6*cm, title)

    c.setFillColor(text_color if bg_color else colors.HexColor('#374151'))
    c.setFont("Helvetica", 9)
    y_pos = y - 1.2*cm
    for bullet in bullets:
        c.drawString(x + 0.5*cm, y_pos, f"• {bullet}")
        y_pos -= 0.5*cm


# ===================== SLIDES =====================

def slide_1_capa(c):
    """Slide 1: Capa"""
    c.setFillColor(colors.HexColor('#1E40AF'))
    c.rect(0, 0, LARGURA, ALTURA, fill=True, stroke=False)

    # Título principal
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(LARGURA/2, ALTURA - 7*cm, "Triagem de Chamados")

    # Subtítulo
    c.setFont("Helvetica", 24)
    c.drawCentredString(LARGURA/2, ALTURA - 9.5*cm, "Automação com Regras Determinísticas")

    # Descrição
    c.setFont("Helvetica", 16)
    c.drawCentredString(LARGURA/2, ALTURA - 12*cm, "Protótipo funcional para triagem e gestão de chamados internos")
    c.drawCentredString(LARGURA/2, ALTURA - 13.5*cm, "Case técnico — LiveMode")

    # Rodapé
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(LARGURA/2, 4*cm, "Lucas — Candidato LiveMode")
    c.setFont("Helvetica", 12)
    c.drawCentredString(LARGURA/2, 2.5*cm, "Dezembro 2026")


def slide_2_problema(c):
    add_header(c, "O Problema: Atendimento Manual de Chamados Não Escala", 2)
    add_footer(c)

    y = ALTURA - 3.5*cm
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 16)
    c.drawString(MARGEM, y, "Processo manual de triagem é ineficiente e caro")
    y -= 1.2*cm

    problemas = [
        ("Lento", "5–12 min/chamado só na triagem (ler, interpretar, preencher campos)"),
        ("Inconsistente", "Mesmo problema → prioridades diferentes dependendo de quem atende"),
        ("Não escala", "Mais chamados = mais gente só pra triar, não pra resolver"),
        ("Sem visibilidade", "Fila invisível: impossível saber quantos urgentes estão parados"),
        ("Custo crescente", "Tempo classificando = tempo não gasto resolvendo"),
    ]

    for titulo, desc in problemas:
        c.setFillColor(colors.HexColor('#F59E0B'))
        c.circle(MARGEM + 0.3*cm, y - 0.15*cm, 0.12*cm, fill=True)

        c.setFillColor(colors.HexColor('#1F2937'))
        c.setFont("Helvetica-Bold", 13)
        c.drawString(MARGEM + 0.7*cm, y, titulo)
        y -= 0.6*cm

        c.setFillColor(colors.HexColor('#4B5563'))
        c.setFont("Helvetica", 11)
        c.drawString(MARGEM + 0.7*cm, y, desc)
        y -= 1.1*cm

    # Box de impacto
    c.setFillColor(colors.HexColor('#1E40AF'))
    c.rect(MARGEM, 3.5*cm, LARGURA - 2*MARGEM, 2.2*cm, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(CENTRO_X, 5.2*cm, "Impacto real: equipes sobrecarregadas • SLA comprometido • Custos desnecessários")


def slide_3_solucao(c):
    add_header(c, "A Solução: Automação da Triagem + Dados Prontos para IA", 3)
    add_footer(c)

    y = ALTURA - 3.5*cm
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 16)
    c.drawString(MARGEM, y, "Automação em duas camadas: triagem determinística + saída pronta para IA")
    y -= 1.5*cm

    # Camada 1
    draw_card(c, MARGEM, y, (LARGURA - 2*MARGEM)/2 - 0.3*cm, 8*cm,
        "Camada 1 — Triagem (Determinística)",
        [
            "Formulário estruturado (nome, título, descrição, depto)",
            "Regras de palavras-chave → categoria + prioridade",
            "Responsável sugerido por prioridade (Alta→Analista 1/2, Média→revezam 3, Baixa→Estagiário)",
            "Determinístico: mesma entrada = mesma saída",
            "Instantâneo, auditável, custo marginal zero",
        ], COR_PRINCIPAL, colors.HexColor('#DBEAFE'))

    draw_card(c, MARGEM + (LARGURA - 2*MARGEM)/2 + 0.3*cm, y, (LARGURA - 2*MARGEM)/2 - 0.3*cm, 8*cm,
        "Camada 2 — Execução (Pronta para IA)",
        [
            "Exporta CSV/Excel com tarefas estruturadas",
            "Cada linha = tarefa completa (cat., prioridade, desc., responsável)",
            "Dados prontos para automação com IA na rotina",
            "Ex: estagiário delega 'Instalar Zoom' pro assistente via MCP/plugin",
            "IA executa instalação silenciosa → estagiário valida e fecha",
            "Ganho: tarefas simples delegadas → humano foca no complexo",
        ], COR_SECUNDARIA, colors.HexColor('#DBEAFE'))


def slide_4_mecanica(c):
    add_header(c, "Mecânica da Classificação: Regras Determinísticas (Não IA)", 4)
    add_footer(c)

    y = ALTURA - 3.5*cm
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 16)
    c.drawString(MARGEM, y, "Fluxo: Palavras-chave → Categoria → Prioridade → Responsável")
    y -= 1.5*cm

    # Fluxo visual
    passos = [
        ("1. Entrada", "Título + Descrição\n+ Departamento", COR_PRINCIPAL),
        ("2. Keywords", "Busca padrões no\ntexto (ex: 'login',\n'notebook', 'rede')", COR_SECUNDARIA),
        ("3. Categoria", "Equipamento /\nTransmissão /\nSoftware / Outro", COR_DESTAQUE),
        ("4. Prioridade", "Alta (1) / Média (2)\n/ Baixa (3)\npor categoria", COR_SECUNDARIA),
        ("5. Responsável", "Alta → Analista 1/2\nMédia → revezam 3\nBaixa → Estagiário", COR_PRINCIPAL),
    ]

    box_w = 4.5*cm
    box_h = 4.5*cm
    spacing = 0.4*cm
    start_x = (LARGURA - (len(passos)*box_w + (len(passos)-1)*spacing)) / 2

    x = start_x
    y_box = y - 1*cm
    for titulo, texto, cor in passos:
        c.setFillColor(cor)
        c.rect(x, y_box - 4.5*cm, box_w, box_h, fill=True, stroke=False)

        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(x + box_w/2, y_box - 0.7*cm, titulo)

        c.setFont("Helvetica", 9)
        y_texto = y_box - 1.4*cm
        for linha in texto.split('\n'):
            c.drawCentredString(x + box_w/2, y_texto, linha.strip())
            y_texto -= 0.4*cm

        # Seta
        if x < start_x + (len(passos)-1) * (box_w + spacing):
            c.setStrokeColor(colors.HexColor('#9CA3AF'))
            c.setLineWidth(2)
            arrow_x = x + box_w + 0.05*cm
            arrow_y = y_box - box_h/2
            c.line(arrow_x, arrow_y, arrow_x + spacing - 0.1*cm, arrow_y)

        x += box_w + spacing

    # Determinístico
    c.setFillColor(colors.HexColor('#1E40AF'))
    c.rect(MARGEM, 4*cm, LARGURA - 2*MARGEM, 2.5*cm, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(CENTRO_X, 5.8*cm, "✓ Determinístico: mesma entrada = mesma saída (reprodutível, auditável)")
    c.setFont("Helvetica", 11)
    c.drawCentredString(CENTRO_X, 5*cm, "Não é IA: regras fixas por palavras-chave. IA planejada para próxima fase (execução).")


def slide_5_demo(c):
    add_header(c, "Demo: Interface do Colaborador", 5)
    add_footer(c)

    y = ALTURA - 3.5*cm
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(MARGEM, y, "Formulário simples — colaborador preenche e sistema classifica na hora")
    y -= 1.2*cm

    # Screenshot
    add_screenshot(c, "formulario.png", MARGEM, y - 0.5*cm, LARGURA - 2*MARGEM, 14*cm)

    # Se não tiver screenshot, texto alternativo
    if not os.path.exists("screenshots/formulario.png"):
        c.setFillColor(colors.HexColor('#E5E7EB'))
        c.rect(MARGEM, 2*cm, LARGURA - 2*MARGEM, 14*cm, fill=True, stroke=False)
        c.setFillColor(colors.HexColor('#6B7280'))
        c.setFont("Helvetica", 12)
        c.drawCentredString(CENTRO_X, 8*cm, "[Screenshot do formulário: Nome, Título, Descrição, Departamento]")
        c.drawCentredString(CENTRO_X, 7.5*cm, "Classificação instantânea: Categoria · Prioridade · Responsável sugerido")


def slide_6_painel(c):
    add_header(c, "Painel Técnico: Tabela Editável + Dashboard + Exportação", 6)
    add_footer(c)

    y = ALTURA - 3.5*cm
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(MARGEM, y, "Visão completa para equipe técnica — tudo em uma tela")
    y -= 1.2*cm

    # Screenshot
    add_screenshot(c, "painel.png", MARGEM, y - 0.5*cm, LARGURA - 2*MARGEM, 14*cm)

    if not os.path.exists("screenshots/painel.png"):
        c.setFillColor(colors.HexColor('#E5E7EB'))
        c.rect(MARGEM, 2*cm, LARGURA - 2*MARGEM, 14*cm, fill=True, stroke=False)
        c.setFillColor(colors.HexColor('#6B7280'))
        c.setFont("Helvetica", 12)
        c.drawCentredString(CENTRO_X, 8*cm, "[Screenshot do painel: Tabela editável | Métricas | Gráficos | Exportar]")


def slide_7_testes(c):
    add_header(c, "Validação: 4 Casos Reais + 6 Suítes Passando", 7)
    add_footer(c)

    y = ALTURA - 3.5*cm
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(MARGEM, y, "Casos reais validando a classificação determinística")
    y -= 1.2*cm

    casos = [
        ("'login não funciona'", "Acesso / Alta / Analista 1"),
        ("'notebook não liga'", "Equipamento / Alta / Analista 2"),
        ("'instalar Zoom'", "Software / Baixa / Estagiário"),
        ("'dúvida sobre acesso'", "Acesso / Alta / Analista 1"),
    ]

    for i, (entrada, saida) in enumerate(casos, 1):
        c.setStrokeColor(colors.HexColor('#3B82F6'))
        c.setLineWidth(1)
        c.rect(MARGEM, y - 1.5*cm, LARGURA - 2*MARGEM, 1.5*cm, fill=False, stroke=True)

        c.setFillColor(colors.HexColor('#1E40AF'))
        c.setFont("Helvetica-Bold", 11)
        c.drawString(MARGEM + 0.5*cm, y - 0.4*cm, f"Caso {i}:")

        c.setFillColor(colors.HexColor('#1F2937'))
        c.setFont("Helvetica", 10)
        c.drawString(MARGEM + 0.5*cm, y - 0.8*cm, f"Input:  {entrada}")
        c.drawString(MARGEM + 0.5*cm, y - 1.2*cm, f"Output: {saida}")

        y -= 1.8*cm

    # Testes
    c.setFillColor(colors.HexColor('#3B82F6'))
    c.rect(MARGEM, 3*cm, LARGURA - 2*MARGEM, 2*cm, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(CENTRO_X, 4.3*cm, "✓ 6 suítes de teste passando (triagem, storage, integração, status, update, config) — 100% passando")


def slide_8_automacao(c):
    add_header(c, "Saída Estruturada = Automação no Dia a Dia do Técnico", 8)
    add_footer(c)

    y = ALTURA - 3.5*cm
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 15)
    c.drawString(MARGEM, y, "O protótipo entrega CSV estruturado → técnico automatiza rotina com IA")
    y -= 1.5*cm

    # Conceito
    c.setFont("Helvetica", 11)
    c.setFillColor(colors.HexColor('#374151'))
    c.drawString(MARGEM, y, "O sistema exporta CSV com tarefas estruturadas (categoria, prioridade, descrição, responsável).")
    y -= 0.7*cm
    c.drawString(MARGEM, y, "Esses dados ficam prontos para automação com IA na rotina do técnico:")
    y -= 1.2*cm

    # Exemplo realista
    draw_card(c, MARGEM, y, LARGURA - 2*MARGEM, 6*cm,
        "Exemplo realista — Rotina do Estagiário",
        [
            "Recebe 2 chamados: 'Notebook não liga' (Hardware/Alta) + 'Instalar Zoom' (Software/Baixa)",
            "Com MCP/plugin na máquina, delega pro assistente: 'Resolve o de instalar Zoom'",
            "IA executa: script instalação silenciosa + validação → estagiário valida e fecha",
            "Ganho: tarefas simples/baixo risco delegadas → humano foca no complexo",
            "O protótipo entrega o dado estruturado; automação com IA é camada seguinte, adotável incrementalmente",
        ], COR_PRINCIPAL, colors.HexColor('#DBEAFE'))


def slide_9_limitações(c):
    add_header(c, "Limitações e Próximos Passos Reais", 9)
    add_footer(c)

    y = ALTURA - 3.5*cm

    # Limitações (esquerda)
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(MARGEM, y, "Limitações atuais")
    y -= 1*cm

    limitacoes = [
        "Keywords fixas não capturam variações/sinônimos",
        "Sem contexto histórico do colaborador ou recorrência",
        "JSON local não escala (concorrência, backup, integridade)",
        "Classificação só por palavras-chave (sem contexto semântico)",
    ]

    for lim in limitacoes:
        c.setFillColor(colors.HexColor('#DC2626'))
        c.circle(MARGEM + 0.3*cm, y - 0.15*cm, 0.1*cm, fill=True)
        c.setFillColor(colors.HexColor('#374151'))
        c.setFont("Helvetica", 10)
        c.drawString(MARGEM + 0.7*cm, y, lim)
        y -= 0.7*cm

    y -= 0.5*cm

    # Próximos passos (direita visual)
    c.setFillColor(colors.HexColor('#1E40AF'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(MARGEM, y, "Próximos passos reais (incrementais)")
    y -= 1*cm

    proximos = [
        ("MCP/plugins locais", "Delegar tarefas simples: instalar software, reset senha, criar usuário"),
        ("SQLite/PostgreSQL + API", "Migração JSON → banco relacional + API REST para integrações"),
        ("Classifier ML + fallback", "Treinar com histórico real; regras determinísticas como fallback"),
        ("Feedback loop", "Correção manual → retreino contínuo do modelo"),
    ]

    for titulo, desc in proximos:
        c.setFillColor(colors.HexColor('#3B82F6'))
        c.circle(MARGEM + 0.3*cm, y - 0.15*cm, 0.1*cm, fill=True)

        c.setFillColor(colors.HexColor('#1F2937'))
        c.setFont("Helvetica-Bold", 10)
        c.drawString(MARGEM + 0.7*cm, y, titulo)
        y -= 0.5*cm

        c.setFillColor(colors.HexColor('#6B7280'))
        c.setFont("Helvetica", 9)
        c.drawString(MARGEM + 0.7*cm, y, desc)
        y -= 0.7*cm


def slide_10_stack(c):
    add_header(c, "Stack Tecnológica", 10)
    add_footer(c)

    y = ALTURA - 3.5*cm
    c.setFillColor(colors.HexColor('#1F2937'))
    c.setFont("Helvetica-Bold", 16)
    c.drawString(MARGEM, y, "Stack enxuto, sem dependências externas pesadas")
    y -= 1.5*cm

    stack = [
        ("Frontend/Backend", "Python 3.10+ + Streamlit 1.68+"),
        ("Dados/Visualização", "Pandas 3.1+ + Plotly 5.2+"),
        ("Persistência", "JSON local → migração planejada SQLite/PostgreSQL"),
        ("Testes", "pytest / stdlib (6 suítes — 100% passando)"),
        ("Exportação", "openpyxl (Excel .xlsx) + CSV nativo"),
        ("Ambiente", "Python 3.10+, venv, zero dependências externas pagas"),
    ]

    for titulo, desc in stack:
        c.setFillColor(colors.HexColor('#1E40AF'))
        c.circle(MARGEM + 0.3*cm, y - 0.15*cm, 0.1*cm, fill=True)

        c.setFillColor(colors.HexColor('#1F2937'))
        c.setFont("Helvetica-Bold", 11)
        c.drawString(MARGEM + 0.7*cm, y, titulo)
        y -= 0.5*cm

        c.setFillColor(colors.HexColor('#6B7280'))
        c.setFont("Helvetica", 10)
        c.drawString(MARGEM + 0.7*cm, y, desc)
        y -= 0.9*cm


def slide_11_conclusao(c):
    add_header(c, "Execução, Validação e Conclusão", 11)
    add_footer(c)

    y = ALTURA - 3.5*cm

    # Como rodar
    c.setFillColor(colors.HexColor('#1E40AF'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(MARGEM, y, "Como rodar")
    y -= 1*cm

    c.setFont("Courier", 9)
    c.setFillColor(colors.HexColor('#1F2937'))
    comandos = [
        "git clone <repo>",
        "cd LiveMode-Chamados",
        "python3 -m venv .venv && source .venv/bin/activate",
        "pip install -r requirements.txt",
        "streamlit run app.py",
    ]
    for cmd in comandos:
        c.drawString(MARGEM + 0.5*cm, y, f"$ {cmd}")
        y -= 0.45*cm

    y -= 0.5*cm
    c.setFillColor(colors.HexColor('#1E40AF'))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(MARGEM, y, "Login demo: admin / admin")
    y -= 0.4*cm
    c.drawString(MARGEM, y, "Testes: python tests/test_triage.py (e demais)")
    y -= 1*cm

    # Conclusão
    c.setFillColor(colors.HexColor('#1E40AF'))
    c.rect(MARGEM, 4*cm, LARGURA - 2*MARGEM, 3.5*cm, fill=True, stroke=False)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(CENTRO_X, 6.5*cm, "Protótipo funcional entregue")
    c.setFont("Helvetica", 12)
    c.drawCentredString(CENTRO_X, 5.8*cm, "Interface · Classificação determinística · Dashboard · Exportação CSV/Excel · 6 testes passando")
    c.drawCentredString(CENTRO_X, 5.1*cm, "Base sólida para automação incremental com IA no dia a dia da equipe")


def add_header(c, titulo, slide_num, total=11):
    c.setFillColor(colors.HexColor('#1E40AF'))
    c.rect(0, ALTURA - 1.8*cm, LARGURA, 1.8*cm, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(MARGEM, ALTURA - 1.3*cm, titulo)
    c.setFont("Helvetica", 9)
    c.drawRightString(LARGURA - MARGEM, ALTURA - 1.3*cm, f"Slide {slide_num}/11")


def add_footer(c):
    c.setFillColor(colors.HexColor('#9CA3AF'))
    c.setFont("Helvetica", 7)
    c.drawCentredString(LARGURA/2, 0.6*cm, "Case LiveMode | Triagem de Chamados | Dezembro 2026")


def gerar_pdf():
    """Gera o PDF final com 11 slides paisagem"""
    c = canvas.Canvas(OUTPUT_PDF, pagesize=landscape(A4))
    global LARGURA, ALTURA
    LARGURA, ALTURA = landscape(A4)

    slides = [
        (slide_1_capa, "Capa"),
        (slide_2_problema, "Problema"),
        (slide_3_solucao, "Solução"),
        (slide_4_mecanica, "Mecânica"),
        (slide_5_demo, "Demo"),
        (slide_6_painel, "Painel"),
        (slide_7_testes, "Testes"),
        (slide_8_automacao, "Automação"),
        (slide_9_limitações, "Limitações"),
        (slide_10_stack, "Stack"),
        (slide_11_conclusao, "Conclusão"),
    ]

    for i, (slide_fn, nome) in enumerate(slides, 1):
        print(f"Gerando slide {i}: {nome}...")
        slide_fn(c)
        c.showPage()

    c.save()
    tamanho_mb = os.path.getsize(OUTPUT_PDF) / (1024 * 1024)
    print(f"\n✓ PDF gerado: {OUTPUT_PDF}")
    print(f"✓ Tamanho: {tamanho_mb:.2f} MB")
    if tamanho_mb > 10:
        print("⚠ ATENÇÃO: PDF excede 10MB")
    else:
        print("✓ Tamanho dentro do limite de 10MB")


if __name__ == "__main__":
    gerar_pdf()