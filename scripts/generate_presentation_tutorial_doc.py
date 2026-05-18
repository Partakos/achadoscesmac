from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt


def add_heading(doc, text, level=1):
    doc.add_heading(text, level=level)


def add_paragraph(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    if bold_prefix and text.startswith(bold_prefix):
        r1 = p.add_run(bold_prefix)
        r1.bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    return p


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
    return table


doc = Document()
style = doc.styles['Normal']
style.font.name = 'Arial'
style.font.size = Pt(11)

# Title
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Tutorial de Apresentação — Última Atualização do Campus Achados')
r.bold = True
r.font.size = Pt(16)

p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.add_run('Foco: autenticação real, CRUD com back-end e explicação objetiva do código')

add_heading(doc, '1. Objetivo da apresentação', level=1)
add_paragraph(doc, 'Este roteiro foi feito para apresentar somente a última atualização mais útil do aplicativo Campus Achados. O foco é mostrar que o projeto deixou de ser apenas uma aplicação com dados locais e passou a ter autenticação real e CRUD conectado ao back-end, mantendo a navegação e a experiência mobile já construídas.')

add_heading(doc, '2. Frase de abertura sugerida', level=1)
add_paragraph(doc, 'Você pode iniciar a apresentação com a seguinte fala: “Na última atualização, eu transformei o app de uma versão local em uma versão com back-end real. Agora o usuário cria conta, faz login e cadastra itens que ficam salvos no banco, não apenas no celular.”')

add_heading(doc, '3. Cronograma da apresentação', level=1)
add_table(
    doc,
    ['Tempo', 'Tela/arquivo', 'O que mostrar', 'O que dizer'],
    [
        ['0:00–0:30', 'Tela de Login', 'Abrir a tela inicial e mostrar que agora existe entrada e cadastro reais', '“Aqui eu tenho autenticação real por e-mail e senha. Não é mais um login fake/local.”'],
        ['0:30–1:10', 'Criar conta / Entrar', 'Mostrar cadastro ou login funcionando', '“O fluxo agora conversa com o back-end. Quando eu cadastro ou entro, a sessão do usuário passa a ser controlada pelo servidor.”'],
        ['1:10–1:50', 'Tela de Listagem de Itens', 'Mostrar os itens carregados após login', '“Aqui está a leitura do CRUD. A lista não vem mais só de dados locais; ela é buscada do banco para o usuário autenticado.”'],
        ['1:50–2:40', 'Tela Cadastrar Item', 'Abrir o formulário e cadastrar um item', '“Aqui eu mantenho a validação do formulário e, no envio, os dados são gravados no banco. A câmera e o GPS continuam no fluxo mobile.”'],
        ['2:40–3:10', 'Tela de Detalhe', 'Abrir o item recém-criado', '“Depois que o item é salvo, ele já aparece no fluxo do app e pode ser consultado em detalhe.”'],
        ['3:10–4:00', 'Código: arquivos principais', 'Mostrar os arquivos-chave da integração', '“Eu separei a lógica em camadas: conexão, autenticação, CRUD e interface.”'],
        ['4:00–4:30', 'Fechamento', 'Retomar o resultado final', '“A última entrega útil foi justamente sair da persistência local e passar para autenticação e CRUD reais com back-end.”'],
    ]
)

doc.add_paragraph()
add_heading(doc, '4. Ordem exata do que abrir', level=1)
add_table(
    doc,
    ['Ordem', 'O que abrir', 'Por que mostrar'],
    [
        ['1', 'Tela de login em execução', 'Mostrar o novo ponto de entrada com autenticação real'],
        ['2', 'Entrar no app com a sua conta', 'Provar que existe sessão real'],
        ['3', 'Aba Itens', 'Provar leitura do banco'],
        ['4', 'Aba Cadastrar', 'Provar criação no CRUD'],
        ['5', 'Tela de detalhe do item', 'Provar continuidade do fluxo'],
        ['6', 'Código no editor', 'Explicar onde cada responsabilidade ficou'],
    ]
)

doc.add_paragraph()
add_heading(doc, '5. Arquivos mais úteis para mostrar no código', level=1)
add_table(
    doc,
    ['Arquivo', 'O que ler', 'Como explicar ao professor'],
    [
        ['lib/supabase.ts', 'Criação do client e persistência da sessão', '“Aqui eu configuro a conexão com o Supabase e deixo a sessão persistida no dispositivo.”'],
        ['providers/session-provider.tsx', 'login, register, logout e escuta do estado de autenticação', '“Aqui eu centralizei a autenticação. A tela não fala direto com o banco; ela chama esse provider.”'],
        ['providers/items-provider.tsx', 'refreshItems, addItem, updateItem e deleteItem', '“Aqui está o CRUD dos itens. A regra de negócio ficou separada da interface.”'],
        ['app/(tabs)/create.tsx', 'handleSubmit e fluxo do formulário', '“Aqui a tela valida os dados e chama o provider para salvar no banco, sem misturar tudo na UI.”'],
        ['app/login.tsx', 'Campos, alternância entre entrar e criar conta, submissão do formulário', '“Aqui está a interface da autenticação, mas a lógica principal permanece separada no provider.”'],
    ]
)

doc.add_paragraph()
add_heading(doc, '6. Termos técnicos que vale usar', level=1)
add_table(
    doc,
    ['Termo', 'Como usar na fala'],
    [
        ['Cliente Supabase', '“É a conexão central do aplicativo com o back-end.”'],
        ['Persistência de sessão', '“O usuário continua autenticado sem precisar entrar a cada tela.”'],
        ['Provider de sessão', '“Centraliza login, cadastro e logout em um único lugar.”'],
        ['CRUD', '“É o conjunto de criar, ler, atualizar e excluir itens.”'],
        ['Separação de responsabilidades', '“A interface mostra os dados, enquanto os providers concentram a lógica.”'],
        ['Validação de formulário', '“Os dados são conferidos antes de serem enviados.”'],
        ['Recursos nativos', '“A câmera e o GPS continuam fazendo parte do fluxo mobile.”'],
    ]
)

doc.add_paragraph()
add_heading(doc, '7. Fala pronta para o professor', level=1)
add_paragraph(doc, '“A última melhoria principal do projeto foi a integração com back-end real. Antes o aplicativo funcionava com dados locais; agora eu tenho autenticação por e-mail e senha e um CRUD real de itens. Eu organizei isso em camadas: em lib/supabase.ts fica a conexão; em session-provider.tsx fica a autenticação; em items-provider.tsx fica o CRUD; e nas telas, como create.tsx, fica a interface com validação, câmera e GPS. Assim, eu mantenho o app organizado e consigo evoluir sem misturar regra de negócio com layout.”')

add_heading(doc, '8. O que mostrar e o que evitar alongar', level=1)
add_table(
    doc,
    ['Mostrar', 'Evitar gastar muito tempo'],
    [
        ['Login funcionando', 'Detalhes visuais pequenos'],
        ['Cadastro de item funcionando', 'Ajustes de texto que não mudam regra de negócio'],
        ['Item aparecendo na listagem', 'Arquivos secundários de componente'],
        ['Arquivos principais da integração', 'Muitos arquivos de estilo'],
    ]
)

doc.add_paragraph()
add_heading(doc, '9. Fechamento ideal', level=1)
add_paragraph(doc, 'Você pode encerrar com a seguinte fala: “O principal avanço desta última atualização foi transformar o app em uma aplicação com autenticação e CRUD reais, mantendo a estrutura organizada e a experiência mobile já pronta.”')

output = '/home/ubuntu/campus-achados/tutorial-apresentacao-ultima-atualizacao.docx'
doc.save(output)
print(output)
