from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

BASE = Path('/home/ubuntu/campus-achados')
OUTPUT = BASE / 'entrega-ux-campus-achados.docx'
FLOW_IMG = BASE / 'ux-fluxo-navegacao.png'


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False):
    cell.text = ''
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(10.5)


def add_title(doc, text, subtitle=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(17, 24, 39)
    if subtitle:
        s = doc.add_paragraph()
        s.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = s.add_run(subtitle)
        r.italic = True
        r.font.size = Pt(11)


def add_heading(doc, text, level=1):
    h = doc.add_paragraph()
    run = h.add_run(text)
    run.bold = True
    run.font.size = Pt(15 if level == 1 else 12)
    run.font.color.rgb = RGBColor(37, 99, 235)


def add_paragraph(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.font.size = Pt(10.5)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_text(hdr[i], h, bold=True)
        shade_cell(hdr[i], 'DBEAFE')
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], str(value))
    doc.add_paragraph()
    return table


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.7)
section.right_margin = Inches(0.7)

add_title(doc, 'Documento Único de UX — Campus Achados', 'Persona, jornada do usuário, fluxo de navegação e decisões de UX')

add_heading(doc, '1. Contexto do produto')
add_paragraph(doc, 'O Campus Achados é um aplicativo mobile em React Native voltado ao registro e à consulta de objetos perdidos e encontrados dentro do ambiente universitário. A proposta de experiência foi pensada para reduzir a fricção em dois momentos críticos: localizar rapidamente um item já cadastrado e registrar um novo item sem depender de memória detalhada do usuário. Por isso, a solução privilegia navegação simples, linguagem visual clara, leitura rápida e interação orientada a tarefas curtas, adequadas ao uso em trânsito dentro do campus.')
add_paragraph(doc, 'Todas as decisões de interface foram baseadas em princípios consolidados de UX, com ênfase em visibilidade do estado do sistema, reconhecimento em vez de memorização, consistência visual, redução de carga cognitiva em formulários e clareza da navegação em dispositivos móveis [1] [2] [3] [4] [5].')

add_heading(doc, '2. Definição da persona')
add_table(doc,
          ['Atributo', 'Definição'],
          [
              ['Nome fictício', 'Ana Luiza Ferreira'],
              ['Idade', '21 anos'],
              ['Perfil', 'Estudante universitária que passa longos períodos no campus entre aulas, biblioteca e laboratório'],
              ['Objetivo principal', 'Encontrar ou registrar rapidamente um objeto perdido sem enfrentar um processo demorado'],
              ['Dores', 'Falta de tempo, ansiedade ao perder materiais acadêmicos, excesso de informação desorganizada e receio de esquecer detalhes do item'],
              ['Comportamento digital', 'Usa o celular de forma frequente, prefere fluxos rápidos, busca visual e interfaces com poucos passos'],
              ['Necessidades de UX', 'Navegação previsível, formulário simples, feedback imediato, listas fáceis de escanear e acesso rápido às ações principais']
          ])
add_paragraph(doc, 'A persona escolhida representa o usuário mais recorrente do contexto acadêmico: alguém que precisa resolver uma situação prática com agilidade e pouca disponibilidade de atenção. Por isso, o aplicativo foi desenhado para funcionar bem com uma mão, em orientação retrato, com informações agrupadas em blocos e hierarquia visual evidente.')

add_heading(doc, '3. Jornada do usuário')
add_table(doc,
          ['Etapa', 'Ação da persona', 'Emoção predominante', 'Oportunidade de UX'],
          [
              ['1. Acesso', 'Abre o aplicativo e entra com e-mail e senha locais', 'Expectativa', 'Tornar a entrada simples e direta, com validação imediata'],
              ['2. Exploração', 'Vai para a tela inicial e entende rapidamente o estado do sistema', 'Orientação', 'Exibir resumo visual e atalhos para as tarefas principais'],
              ['3. Busca', 'Acessa a aba de itens, pesquisa por nome, categoria ou local e aplica filtros', 'Foco', 'Reduzir o tempo de procura com lista escaneável e filtros reconhecíveis'],
              ['4. Verificação', 'Abre a tela de detalhe para confirmar se o item encontrado corresponde ao que procura', 'Confirmação', 'Apresentar foto, local, status e descrição de forma organizada'],
              ['5. Cadastro', 'Caso tenha encontrado um objeto, acessa o formulário e registra o item', 'Responsabilidade', 'Guiar o preenchimento com campos claros, validação e suporte da câmera/GPS'],
              ['6. Continuidade', 'Fecha e reabre o app depois, mantendo os registros locais', 'Confiança', 'Garantir persistência local para reforçar sensação de aplicativo funcional']
          ])
add_paragraph(doc, 'A jornada foi planejada para manter baixa a carga cognitiva. Em vez de exigir que a pessoa memorize caminhos complexos, o aplicativo repete padrões de navegação, utiliza títulos claros e deixa as ações principais visíveis. Esse desenho conversa diretamente com a heurística de reconhecimento em vez de memorização e com boas práticas de navegação mobile [1] [2] [5].')

add_heading(doc, '4. Fluxo de navegação')
add_paragraph(doc, 'O fluxo principal combina uma camada de navegação stack com uma camada de abas inferiores. O stack controla a entrada, a área principal e a tela de detalhe, enquanto as tabs organizam os quatro pontos centrais do aplicativo: início, itens, cadastrar e perfil. Essa escolha equilibra simplicidade estrutural com rapidez de acesso, reduzindo toques desnecessários e tornando o fluxo fácil de explicar em contexto acadêmico.')
if FLOW_IMG.exists():
    doc.add_picture(str(FLOW_IMG), width=Inches(6.1))
    last = doc.paragraphs[-1]
    last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run('Figura 1 — Fluxo de navegação do Campus Achados')
    r.italic = True
    r.font.size = Pt(9.5)

add_table(doc,
          ['Camada', 'Telas', 'Justificativa de UX'],
          [
              ['Stack', 'Login, Área Principal, Detalhes do Item', 'Mantém o fluxo global enxuto e previsível, com entrada e aprofundamento de conteúdo em níveis distintos'],
              ['Bottom Tabs', 'Início, Itens, Cadastrar, Perfil', 'Facilitam acesso rápido às tarefas mais frequentes sem esconder funcionalidades importantes'],
              ['Fluxo de cadastro', 'Formulário, câmera, GPS e retorno ao detalhe', 'Aproveita recursos do dispositivo e diminui o esforço de preenchimento manual'],
          ])

add_heading(doc, '5. Protótipo em média fidelidade descrito')
add_paragraph(doc, 'O protótipo foi elaborado em média fidelidade com foco na estrutura da informação, na hierarquia dos blocos e na clareza da navegação. Na tela de login, a composição é vertical, com marca no topo, campos centrais e ação principal de acesso. Na tela inicial, um cabeçalho de saudação é seguido por um card de resumo e por atalhos para navegação rápida. Na tela de itens, a busca aparece antes da lista e os filtros por categoria ficam visíveis no topo, permitindo reconhecimento imediato. Já a tela de cadastro prioriza blocos curtos, botões auxiliares para câmera e GPS e um CTA final único para evitar ambiguidade. A tela de detalhe destaca imagem, descrição, local e status, enquanto o perfil fecha o ciclo com informações básicas da sessão e logout seguro.')
add_paragraph(doc, 'Essa abordagem de média fidelidade é suficiente para demonstrar decisão de layout, lógica de navegação e intenção de interação, sem depender de acabamento gráfico extremo. Em termos de UX, o foco está menos em decoração e mais em usabilidade: leitura rápida, ações compreensíveis e baixa fricção operacional.')

add_heading(doc, '6. Decisões de UX e justificativas')
add_table(doc,
          ['Decisão', 'Aplicação no Campus Achados', 'Fundamentação de UX'],
          [
              ['Navegação híbrida simples', 'Uso de stack para o fluxo global e tabs para as áreas principais', 'Aumenta previsibilidade e reduz desorientação na navegação mobile [2] [5]'],
              ['Validação imediata', 'Login e cadastro verificam dados antes do envio', 'Melhora feedback e reduz erros percebidos pelo usuário [3] [4]'],
              ['Busca e filtros visíveis', 'Lista de itens oferece pesquisa e filtros por categoria no topo', 'Favorece reconhecimento e escaneabilidade em vez de memorização [1] [3]'],
              ['Formulário dividido em blocos', 'Campos foram agrupados por contexto e complementados por câmera e GPS', 'Diminui carga cognitiva e esforço manual em mobile [4] [6]'],
              ['Persistência local', 'Itens cadastrados continuam disponíveis entre sessões', 'Reforça confiança e continuidade do fluxo, preservando o estado do sistema [3]'],
              ['Hierarquia visual por cards e destaque de ação', 'Resumo, listas e CTAs utilizam superfícies e contraste funcional', 'Facilita varredura visual e compreensão rápida da informação [3] [5]']
          ])
add_paragraph(doc, 'As decisões acima foram priorizadas porque o contexto do usuário é de pressa e atenção parcial. Em ambiente universitário, o aplicativo precisa funcionar bem em deslocamento, com consultas rápidas e cadastros objetivos. Assim, a experiência foi desenhada para apoiar mais o reconhecimento do que a lembrança, expor claramente o status do que está acontecendo e limitar o número de passos necessários para completar cada tarefa [1] [3].')

add_heading(doc, '7. Relação entre telas e objetivos de UX')
add_table(doc,
          ['Tela', 'Objetivo funcional', 'Objetivo de UX'],
          [
              ['Login', 'Autenticar o acesso local', 'Criar entrada clara e sem fricção'],
              ['Início', 'Resumir o estado do aplicativo', 'Orientar rapidamente o usuário'],
              ['Itens', 'Permitir busca e consulta', 'Reduzir tempo de localização do item'],
              ['Cadastrar', 'Registrar novo item', 'Guiar o preenchimento com segurança e apoio do dispositivo'],
              ['Detalhe do item', 'Exibir informações completas', 'Aumentar confiança na identificação do objeto'],
              ['Perfil', 'Exibir dados da sessão e logout', 'Fechar o ciclo de forma simples e previsível']
          ])

add_heading(doc, '8. Conclusão')
add_paragraph(doc, 'O Campus Achados foi estruturado como uma solução mobile coerente com um problema real de campus universitário. A persona, a jornada, o fluxo de navegação e as escolhas visuais se conectam por uma lógica única: permitir que o usuário encontre ou registre um objeto com o menor esforço possível. A experiência proposta não depende apenas de telas bonitas, mas de decisões de UX que sustentam clareza, eficiência e confiança durante o uso.')
add_paragraph(doc, 'Como entrega acadêmica, este documento consolida em um único arquivo os elementos estratégicos do projeto e deixa explícito que a construção da interface foi guiada por fundamentos de experiência do usuário, e não apenas por preferência estética.')

add_heading(doc, '9. Referências')
refs = [
    '[1] Nielsen Norman Group. Memory Recognition and Recall in User Interfaces. Disponível em: https://www.nngroup.com/articles/recognition-and-recall/',
    '[2] Apple. Human Interface Guidelines. Disponível em: https://developer.apple.com/design/human-interface-guidelines',
    '[3] Nielsen Norman Group. 10 Usability Heuristics for User Interface Design. Disponível em: https://www.nngroup.com/articles/ten-usability-heuristics/',
    '[4] Nielsen Norman Group. 4 Principles to Reduce Cognitive Load in Forms. Disponível em: https://www.nngroup.com/articles/4-principles-reduce-cognitive-load/',
    '[5] Apple. Navigation and Search. Disponível em: https://developer.apple.com/design/human-interface-guidelines/navigation-and-search',
    '[6] Nielsen Norman Group. A Checklist for Designing Mobile Input Fields. Disponível em: https://www.nngroup.com/articles/mobile-input-checklist/'
]
for ref in refs:
    add_paragraph(doc, ref)

doc.save(str(OUTPUT))
print(OUTPUT)
