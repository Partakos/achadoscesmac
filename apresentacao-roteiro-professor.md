# Roteiro de apresentação do **Campus Achados**

Este roteiro foi pensado para uma apresentação de **3 a 5 minutos**, com foco em demonstrar que você entende o aplicativo, sabe justificar as decisões técnicas e consegue mostrar que o projeto foi realmente construído por você.

## Objetivo da fala

A ideia é apresentar o **Campus Achados** como um aplicativo mobile de achados e perdidos dentro do campus. O ponto principal da sua explicação deve ser mostrar que o projeto não é apenas uma interface bonita, mas um fluxo coerente de uso, com autenticação, navegação, listagem, formulário validado, recursos nativos e persistência local.

| Ponto que o professor quer ver | Como você demonstra |
|---|---|
| Aplicativo mobile real | Rodando no celular Android ou no emulador Android |
| Tela de autenticação | Abrindo primeiro a tela de login |
| Múltiplas telas | Mostrando login, home, lista, detalhe, cadastro e perfil |
| Formulário com validação | Tentando enviar com campos inválidos e depois corrigindo |
| Navegação | Entrando e voltando entre telas e detalhes |
| Lista otimizada | Mostrando a tela com FlatList |
| Recurso nativo | Usando câmera e GPS |
| Qualidade do código | Explicando estrutura por arquivos e responsabilidades |

## Antes de começar a apresentação

O ideal é rodar o aplicativo em um **celular Android com Expo Go**. Se você não tiver um celular disponível, pode usar um **emulador no Android Studio**. Para a apresentação, a melhor escolha é evitar navegador web, porque o professor deixou claro que quer algo realmente mobile.

Se o professor perguntar se precisa de Android Studio, a resposta correta é: **não obrigatoriamente**. Ele só é necessário caso você queira rodar em emulador no computador. Se rodar em celular Android com Expo Go, isso já resolve a demonstração do app de forma totalmente válida.

## Ordem ideal da apresentação

A melhor sequência é começar pelo fluxo do usuário e depois passar para o código. Assim, primeiro você convence pelo funcionamento; depois, pelo entendimento técnico.

| Ordem | Tela ou parte | Objetivo da demonstração |
|---|---|---|
| 1 | Login | Mostrar autenticação e início do fluxo |
| 2 | Home | Mostrar visão geral e atalhos principais |
| 3 | Lista de itens | Mostrar FlatList, filtros e busca |
| 4 | Detalhe do item | Mostrar navegação Stack e dados completos |
| 5 | Cadastro | Mostrar formulário com validação |
| 6 | Câmera e GPS | Mostrar recursos nativos |
| 7 | Salvar item | Mostrar persistência local entre sessões |
| 8 | Perfil | Mostrar fechamento de sessão |
| 9 | Código | Mostrar organização do projeto |

## Roteiro falado, pronto para usar

Você pode apresentar quase literalmente assim:

> “Professor, o aplicativo que eu desenvolvi se chama **Campus Achados**. A proposta dele é organizar o registro e a consulta de objetos achados e perdidos dentro do campus. Eu escolhi esse tema porque ele faz sentido como aplicação mobile e permite demonstrar navegação, formulário, listagem e uso de recurso nativo de forma coerente.”

> “Começando pelo fluxo principal, aqui eu tenho a **tela de login**, que atende ao requisito de autenticação. Depois que o usuário entra, ele vai para a **tela inicial**, onde eu centralizei um resumo dos itens cadastrados e os atalhos principais do sistema.”

> “Na tela de **itens encontrados**, eu usei uma **FlatList** para renderizar a listagem de forma apropriada para mobile. Também adicionei **busca** e **filtro por categoria**, para que a navegação pelos registros não fique apenas estática.”

> “Quando eu seleciono um item, entro na **tela de detalhes**, que mostra as informações completas do registro. Aqui eu demonstro a navegação por **Stack**, porque o usuário sai da lista e entra em um detalhe específico.”

> “Na tela de **cadastro**, eu tenho um formulário com **validação**. Se os campos estiverem vazios ou inválidos, o aplicativo bloqueia o envio. Isso mostra que não é apenas uma interface com inputs, mas uma tela com regra de negócio mínima e controle de dados.”

> “Além disso, eu integrei **recursos nativos**. O usuário pode abrir a **câmera** para registrar a foto do item e pode usar o **GPS** para preencher a localização atual. Esses dois pontos atendem diretamente à exigência da disciplina sobre uso de recursos do dispositivo.”

> “Outro ponto importante é que os cadastros agora têm **persistência local**. Então, quando eu salvo um item, ele continua disponível entre sessões do aplicativo. Isso deixa o projeto mais próximo de um app real, mesmo sem depender de back-end nesta etapa.”

> “Na parte de código, eu organizei o projeto separando responsabilidades. A estrutura de navegação fica nos arquivos de layout, a sessão do usuário fica em um provider, os itens cadastrados ficam em outro provider, a validação do formulário fica separada, e os componentes visuais reutilizáveis também foram isolados. Isso melhora manutenção, leitura e escalabilidade.”

> “Então, resumindo, o aplicativo foi feito em **React Native**, está estruturado como um projeto mobile, atende aos requisitos de telas, autenticação, formulário validado, navegação, listagem otimizada e recursos nativos, e foi construído de forma organizada para que eu consiga explicar cada parte.”

## O que mostrar em cada tela

Quando você estiver com o app aberto, vale seguir um comentário curto em cada etapa, para não se perder.

| Tela | O que clicar | O que falar |
|---|---|---|
| Login | Entrar com o usuário local | “Essa é a tela de autenticação exigida no trabalho.” |
| Home | Mostrar resumo e atalhos | “Aqui eu reuni uma visão geral do app.” |
| Itens encontrados | Buscar e filtrar | “Aqui está a FlatList com filtros e busca.” |
| Detalhe | Abrir um item da lista | “Esse detalhe mostra a navegação Stack e a profundidade do registro.” |
| Cadastro | Tentar enviar errado primeiro | “Aqui o formulário valida antes de salvar.” |
| Cadastro | Abrir câmera e GPS | “Esses são os recursos nativos integrados.” |
| Pós-salvamento | Voltar para home/lista | “O item salvo aparece na listagem e fica persistido no dispositivo.” |
| Perfil | Mostrar logout | “Aqui eu fecho o fluxo básico de sessão.” |

## Parte do código que você deve abrir para explicar

Na hora de mostrar código, não tente abrir tudo. O ideal é abrir poucos arquivos e explicar bem o papel de cada um.

| Arquivo | O que ele prova |
|---|---|
| `app/_layout.tsx` | Estrutura global do app e navegação principal |
| `app/(tabs)/_layout.tsx` | Navegação por abas, que entra como bônus de usabilidade |
| `app/login.tsx` | Tela de autenticação |
| `providers/session-provider.tsx` | Controle da sessão do usuário |
| `providers/items-provider.tsx` | Persistência local dos cadastros |
| `app/(tabs)/create.tsx` | Formulário validado com câmera e GPS |
| `lib/validation/forms.ts` | Regras de validação |
| `app/(tabs)/items.tsx` | FlatList, busca e filtros |
| `app/item/[id].tsx` | Tela de detalhe na navegação stack |
| `components/item-card.tsx` | Reutilização e organização visual |

## Como responder se o professor perguntar se foi você que fez

A melhor estratégia é responder com entendimento técnico, não com defesa emocional. Você pode dizer que definiu um tema coerente para mobile, organizou o fluxo principal do usuário, separou a lógica de sessão e a lógica dos itens em camadas diferentes, aplicou validação, usou recursos nativos e depois acrescentou persistência local para não deixar os dados apenas em memória.

Uma resposta segura seria esta:

> “Sim. Eu consigo explicar a estrutura porque organizei o projeto por responsabilidade. A navegação está separada das telas, a sessão está em um provider, os itens persistidos estão em outro, a validação do formulário está isolada, e os componentes visuais reutilizáveis também foram extraídos. Eu pensei o app para fazer sentido como aplicação mobile, não só para cumprir requisito visual.”

## Resposta curta para perguntas importantes

| Pergunta | Resposta recomendada |
|---|---|
| Foi feito em React Native? | “Sim, em React Native com Expo.” |
| Precisa Android Studio? | “Só se eu quiser usar emulador; no celular Android com Expo Go não precisa.” |
| Tem back-end? | “Não nesta etapa, porque o foco era o app mobile e as funcionalidades locais.” |
| Como os dados continuam no app? | “Com persistência local no dispositivo.” |
| Onde está a validação? | “Na camada de validação separada e aplicada na tela de cadastro.” |
| Onde está a navegação? | “Nos layouts e nas rotas do projeto.” |

## Fechamento da apresentação

Para encerrar, vale terminar com uma fala objetiva e madura:

> “Meu foco foi construir um aplicativo mobile coerente, com fluxo real de uso, navegação funcional, formulário validado, recursos nativos e organização de código suficiente para manutenção e explicação técnica. A ideia não foi só cumprir checklist, mas mostrar uma base consistente de construção em React Native.”

## Dica final de postura

Treine esse roteiro uma ou duas vezes antes da apresentação. Fale devagar, abra primeiro o app rodando e só depois o código. Sempre que possível, explique o **porquê** da decisão técnica. Isso é o que mais transmite autoria e domínio.
