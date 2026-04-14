# Design do Aplicativo — Campus Achados

## Visão do produto

O **Campus Achados** é um aplicativo mobile pensado para estudantes, professores e funcionários registrarem objetos perdidos e encontrados dentro do campus. A proposta faz sentido para a disciplina porque combina um problema cotidiano, fluxo claro de navegação, formulário relevante, listagem de itens e uso de recursos nativos do celular. O aplicativo será desenvolvido com foco em **orientação retrato**, **uso com uma mão** e linguagem visual próxima de aplicativos iOS contemporâneos.

## Screen List

| Tela | Objetivo | Tipo de navegação |
|---|---|---|
| Login | Permitir autenticação local do usuário para acessar o app | Stack |
| Início | Exibir resumo do sistema, categorias e atalhos principais | Tab + Stack |
| Itens Encontrados | Listar objetos cadastrados com rolagem otimizada | Tab |
| Cadastrar Item | Permitir registrar um item com formulário validado, foto e localização | Tab |
| Detalhes do Item | Mostrar informações completas do objeto selecionado | Stack |
| Perfil | Exibir dados do usuário e ações rápidas | Tab |

## Primary Content and Functionality

| Tela | Conteúdo principal | Funcionalidade principal |
|---|---|---|
| Login | Logo, saudação, campos de e-mail e senha, mensagem de erro, botão de entrar | Validar campos e liberar acesso às demais telas |
| Início | Cabeçalho com saudação, card de estatísticas, atalhos para cadastrar e buscar, destaques recentes | Direcionar o usuário para os fluxos principais do app |
| Itens Encontrados | Barra de busca visual, filtros por categoria, lista em cards com imagem, local e data | Navegar pelos itens e abrir detalhes |
| Cadastrar Item | Campos de nome, categoria, descrição, local, data, contato; botões para câmera e GPS | Validar e cadastrar um novo item localmente |
| Detalhes do Item | Imagem ampliada, descrição, status, local do achado, coordenadas resumidas, contato | Consultar todas as informações do item |
| Perfil | Avatar, nome, e-mail, resumo de publicações e ações como sair | Encerrar sessão e reforçar contexto do usuário |

## Key User Flows

### Fluxo 1 — Entrar no aplicativo

O usuário abre o aplicativo, visualiza a tela de **Login**, informa e-mail e senha, passa pela validação dos campos e, em caso de sucesso, segue para a navegação principal com abas.

### Fluxo 2 — Consultar um item encontrado

O usuário entra no aplicativo, acessa a aba **Itens Encontrados**, percorre a lista otimizada, toca em um card e visualiza a tela de **Detalhes do Item** com foto, descrição e local.

### Fluxo 3 — Cadastrar um objeto encontrado

O usuário entra no aplicativo, acessa a aba **Cadastrar Item**, preenche o formulário, usa a **câmera** para registrar uma foto do item, utiliza o **GPS** para capturar a localização atual e envia o cadastro após a validação.

### Fluxo 4 — Encerrar sessão

O usuário entra no aplicativo, acessa a aba **Perfil** e utiliza a ação de sair para voltar à tela de autenticação.

## Estrutura de navegação

A navegação principal será híbrida e simples de explicar durante a apresentação. O aplicativo usará **Stack** para o fluxo global e **Bottom Tabs** para as áreas principais após a autenticação. Essa escolha ajuda a cumprir o requisito obrigatório de navegação simples e ainda oferece o bônus de subnavegação.

| Camada | Telas |
|---|---|
| Stack raiz | Login, Área Principal, Detalhes do Item |
| Bottom Tabs | Início, Itens Encontrados, Cadastrar Item, Perfil |

## Escolhas visuais

A linguagem visual será inspirada em aplicativos de produtividade e comunidade, com cards amplos, cantos arredondados, áreas de respiro generosas e hierarquia tipográfica clara. O objetivo não é exagerar nos efeitos, mas evitar um visual genérico ou improvisado.

## Color Choices

| Elemento | Cor | Uso |
|---|---|---|
| Cor principal | `#2563EB` | Botões primários, destaques e ações principais |
| Fundo base | `#F7F8FC` | Fundo geral das telas |
| Superfície | `#FFFFFF` | Cards, formulários e blocos de conteúdo |
| Texto principal | `#111827` | Títulos e informações prioritárias |
| Texto secundário | `#6B7280` | Descrições e metadados |
| Sucesso | `#16A34A` | Confirmação de cadastro e estados positivos |
| Alerta/erro | `#DC2626` | Validação, campos inválidos e mensagens de erro |
| Destaque suave | `#DBEAFE` | Chips, badges e áreas informativas |

## Diretrizes de layout por tela

### Login

A tela terá composição vertical simples, com topo de respiro grande, bloco de marca, formulário central e botão principal fixado visualmente na metade inferior. A área clicável dos campos e do botão será confortável para uso com uma mão.

### Início

A tela inicial terá um cabeçalho com saudação, um card de resumo com números rápidos e uma seção de atalhos. A rolagem será curta, priorizando visão rápida do estado do aplicativo.

### Itens Encontrados

A listagem será baseada em cards empilhados com imagem à esquerda, informações principais no centro e um indicador visual de categoria ou status. A barra de busca e os filtros ficarão no topo da tela.

### Cadastrar Item

O formulário será dividido em blocos curtos e claros para reduzir fadiga. Os elementos de câmera e localização aparecerão como botões auxiliares acima do botão final de envio.

### Detalhes do Item

A tela mostrará imagem de destaque no topo, seguida por texto bem organizado e bloco de localização. O foco será facilitar a leitura e a explicação na apresentação.

### Perfil

A tela de perfil será compacta, com informações do usuário, estatísticas simples e ação de logout destacada de forma segura.

## Estrutura de código prevista

A organização do código priorizará legibilidade para que você consiga explicar bem na apresentação. As responsabilidades ficarão separadas entre telas, componentes reutilizáveis, dados simulados, tipos e utilitários de validação. Isso também reduz o risco de o projeto parecer desorganizado ou montado sem critério.

## Escopo da primeira entrega

Para atender à avaliação, o projeto incluirá pelo menos uma tela de autenticação, quatro ou mais telas úteis, formulário validado, navegação funcional, listagem com `FlatList`, recursos nativos de câmera e localização, e um visual coerente com o tema escolhido.
