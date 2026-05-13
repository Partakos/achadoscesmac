# Guia de código para apresentar ao professor

Este guia seleciona **7 arquivos** do projeto **Campus Achados** para você abrir durante a apresentação. A ideia é mostrar arquitetura, navegação, validação, persistência local e recursos nativos sem precisar abrir o projeto inteiro. Em cada arquivo, eu indico **quais linhas comentar**, **o que dizer** e **por que isso é importante**.

| Ordem sugerida | Arquivo | O que esse arquivo prova |
|---|---|---|
| 1 | `app/_layout.tsx` | Estrutura global do app e organização dos providers |
| 2 | `app/(tabs)/_layout.tsx` | Navegação mobile com abas |
| 3 | `providers/session-provider.tsx` | Autenticação local e sessão persistida |
| 4 | `lib/validation/forms.ts` | Validação centralizada dos formulários |
| 5 | `providers/items-provider.tsx` | Persistência local dos cadastros |
| 6 | `app/(tabs)/create.tsx` | Formulário, câmera, GPS e gravação do item |
| 7 | `app/(tabs)/items.tsx` e `app/item/[id].tsx` | FlatList, filtros, navegação e detalhe dinâmico |

## 1. `app/_layout.tsx`

Esse é um dos melhores arquivos para começar, porque ele mostra a arquitetura do aplicativo. Quando você abrir esse arquivo, vale comentar principalmente as linhas **2**, **21–22** e **74–92**.

| Linhas | O que mostrar | Como explicar |
|---|---|---|
| 2 | `import "../global.css";` | “Aqui é onde o estilo global do app é carregado.” |
| 21–22 | `ItemsProvider` e `SessionProvider` | “Eu separei o estado da sessão e dos itens em providers para organizar melhor o projeto.” |
| 74–92 | Árvore de providers + `Stack` | “Aqui está a estrutura principal do app, com navegação e contexto global.” |
| 80–85 | `Stack.Screen` | “Essas são as rotas principais: login, abas e detalhe do item.” |

A melhor fala aqui é dizer que **esse arquivo controla o esqueleto da aplicação**. Ele mostra que você não deixou a lógica espalhada nas telas. Em vez disso, montou uma base com **tema**, **safe area**, **sessão**, **itens** e **navegação stack**.

## 2. `app/(tabs)/_layout.tsx`

Depois disso, abra a navegação por abas. As linhas mais importantes são **9–13**, **16–34** e **36–63**.

| Linhas | O que mostrar | Como explicar |
|---|---|---|
| 9–13 | cálculo de espaçamento e altura da tab bar | “Eu adaptei a barra inferior ao espaço do aparelho.” |
| 16–34 | `screenOptions` | “Aqui defini comportamento visual e padrão das abas.” |
| 36–63 | `Tabs.Screen` | “Aqui organizei as telas principais: início, itens, cadastrar e perfil.” |

Aqui você pode dizer que usou **navegação principal pensada para mobile**, com tabs inferiores para acesso rápido. Isso também te ajuda a falar do **bônus de navegação complementar**, além do stack.

## 3. `providers/session-provider.tsx`

Esse arquivo é ótimo para defender a tela de autenticação. Mostre as linhas **16**, **23–36**, **38–46** e **48–50**.

| Linhas | O que mostrar | Como explicar |
|---|---|---|
| 16 | `STORAGE_KEY` | “Defini uma chave específica para salvar o usuário no dispositivo.” |
| 23–36 | `loadUser()` | “Quando o app abre, ele tenta recuperar a sessão salva localmente.” |
| 38–41 | `login()` | “No login, eu salvo o usuário no armazenamento local e atualizo o estado.” |
| 43–46 | `logout()` | “No logout, eu removo a sessão salva.” |
| 48–50 | `value` + provider | “Aqui exponho os dados e ações da sessão para o app inteiro.” |

A fala principal aqui é: você implementou uma **autenticação local suficiente para o escopo da atividade**, sem depender de back-end. Isso mostra entendimento do problema e adequação ao objetivo da entrega.

## 4. `lib/validation/forms.ts`

Esse é um arquivo pequeno, mas muito forte. Abra e foque nas linhas **3–6** e **8–18**.

| Linhas | O que mostrar | Como explicar |
|---|---|---|
| 3–6 | `loginSchema` | “A validação do login fica centralizada, não espalhada na tela.” |
| 8–15 | `itemSchema` | “Aqui estão as regras do formulário de cadastro.” |
| 17–18 | tipos inferidos | “Além de validar, eu ainda reaproveito os tipos no TypeScript.” |

Aqui sua explicação deve ser madura: em vez de validar “na mão” dentro de cada componente, você concentrou as regras em um módulo único. Isso melhora **manutenção**, **reuso** e **clareza do código**.

## 5. `providers/items-provider.tsx`

Esse é talvez o arquivo mais importante para provar que o app não é só tela. As linhas mais fortes são **16**, **19–21**, **23–39**, **41–50** e **53–67**.

| Linhas | O que mostrar | Como explicar |
|---|---|---|
| 16 | `STORAGE_KEY` | “Criei uma chave própria para salvar os itens no dispositivo.” |
| 19–21 | estado inicial | “O provider começa com dados base e um estado de carregamento.” |
| 23–39 | `loadItems()` | “Quando o app abre, ele busca os itens já salvos localmente.” |
| 41–44 | `persist()` | “Centralizei a gravação no AsyncStorage em uma função única.” |
| 46–50 | `addItem()` | “Quando o usuário cadastra um item, ele entra na lista e já é salvo.” |
| 53–67 | `findItemById()` e provider | “Também deixei pronta a busca do item para a tela de detalhes.” |

Aqui você pode dizer uma frase muito forte para o professor:

> “Eu quis evitar lógica solta em cada tela, então centralizei o domínio dos itens em um provider, com carregamento, persistência e busca por ID.”

Isso passa bastante autoria e organização.

## 6. `app/(tabs)/create.tsx`

Esse é o arquivo mais rico da apresentação, porque junta **formulário**, **validação**, **câmera**, **GPS** e **persistência**. Vale abrir com calma. As linhas mais importantes são **27–45**, **50–72**, **74–100**, **102–145** e **147–228**.

| Linhas | O que mostrar | Como explicar |
|---|---|---|
| 27–45 | estados do formulário | “Aqui controlo todos os dados da tela de cadastro.” |
| 50–60 | `handleOpenCamera()` | “Antes de abrir a câmera, eu verifico a permissão.” |
| 62–72 | `handleTakePicture()` | “Depois de capturar, salvo a URI da foto para exibir no app.” |
| 74–100 | `handleGetLocation()` | “Aqui peço permissão do GPS e preencho a localização automaticamente.” |
| 102–116 | `itemSchema.safeParse(form)` | “Aqui o formulário é validado antes de salvar.” |
| 118–145 | `addItem()` + feedback | “Quando passa na validação, eu persisto o item e navego para o detalhe.” |
| 147–228 | interface da tela | “Aqui monto o layout do formulário e a parte visual dos recursos nativos.” |

Esse arquivo é ideal para você mostrar que o trabalho não ficou superficial. Sua fala pode ser:

> “Essa tela concentra boa parte da lógica do aplicativo: recebe dados, valida, usa câmera, usa GPS, salva localmente e encaminha o usuário para o detalhe do item cadastrado.”

## 7. `app/(tabs)/items.tsx` e `app/item/[id].tsx`

Eu estou juntando esses dois arquivos porque eles fecham o fluxo do usuário. Primeiro a listagem, depois o detalhe. Na listagem, foque nas linhas **10–24**, **35–41**, **43–56** e **58–74**. No detalhe, foque nas linhas **8–10**, **12–21** e **23–59**.

### `app/(tabs)/items.tsx`

| Linhas | O que mostrar | Como explicar |
|---|---|---|
| 10–24 | estado + `useMemo` | “Aqui faço a busca e o filtro por categoria sem recalcular tudo sem necessidade.” |
| 35–41 | campo de busca | “O usuário pode pesquisar por item, local ou categoria.” |
| 43–56 | chips de categoria | “Esses botões filtram a lista por categoria.” |
| 58–74 | `FlatList` | “Aqui usei FlatList, que é o componente mais adequado para listas mobile.” |
| 64 | `router.push(...)` | “Ao tocar em um item, eu navego para a tela dinâmica de detalhe.” |

### `app/item/[id].tsx`

| Linhas | O que mostrar | Como explicar |
|---|---|---|
| 8–10 | `useLocalSearchParams` + `findItemById` | “Recebo o ID da rota e busco o item no estado compartilhado.” |
| 12–21 | fallback de item ausente | “Também tratei o caso em que o item não é encontrado.” |
| 23–59 | renderização do detalhe | “Aqui mostro os dados completos do registro selecionado.” |

A explicação mais forte desse bloco é dizer que você criou um **fluxo completo**: o item é cadastrado, aparece na listagem e pode ser aberto em uma rota dinâmica de detalhes.

## Como falar sem parecer decorado

Em vez de tentar memorizar tudo, vale seguir esta lógica na fala: primeiro você mostra a **estrutura do app**, depois a **navegação**, depois a **sessão**, depois a **validação**, depois a **persistência**, e por fim o **fluxo do item do cadastro até o detalhe**. Isso te faz parecer seguro e coerente.

| Bloco da fala | Arquivo para abrir |
|---|---|
| Estrutura geral | `app/_layout.tsx` |
| Navegação | `app/(tabs)/_layout.tsx` |
| Autenticação | `providers/session-provider.tsx` |
| Validação | `lib/validation/forms.ts` |
| Persistência local | `providers/items-provider.tsx` |
| Cadastro com câmera e GPS | `app/(tabs)/create.tsx` |
| Lista e detalhe | `app/(tabs)/items.tsx` e `app/item/[id].tsx` |

## Frases prontas que você pode usar

Você pode usar frases simples como estas durante a apresentação:

> “Eu procurei separar navegação, sessão e dados em camadas diferentes, para o código não ficar misturado.”

> “A validação foi centralizada em um schema, então a regra do formulário não ficou espalhada pela interface.”

> “Os itens ficam persistidos localmente, então o app mantém os registros mesmo depois de fechar.”

> “Na listagem eu usei FlatList, porque é mais apropriado para listas em mobile.”

> “No cadastro eu integrei recursos nativos, com câmera e localização, porque isso era um dos requisitos da atividade.”

## O que evitar falar

Evite dizer que “a IA fez tudo”, “só fui testando” ou “peguei pronto e adaptei”. O melhor é falar em termos de **decisão técnica**, **estrutura**, **fluxo** e **organização**. Mesmo que você tenha tido ajuda, o que convence o professor é a sua capacidade de explicar **por que cada parte existe** e **como elas se conectam**.

## Fechamento sugerido

Para encerrar a parte do código, uma boa fala é esta:

> “Eu organizei o projeto para que a lógica principal ficasse separada da interface. Por isso eu tenho validação em um módulo próprio, persistência em provider, navegação estruturada e telas que consomem esse estado compartilhado. Isso deixou o app mais fácil de evoluir e de explicar.”
