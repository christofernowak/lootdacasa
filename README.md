# Loot da Casa — site de achados

Página única com os achados geek do @lootdacasa e links de afiliado da Shopee.
Sem build: é só HTML + `products.json` + imagens. Cada achado novo entra como um item no topo de `products.json` (com a imagem em `img/`), e a página se atualiza sozinha.

## Visual (versão 2)
- Mantém a identidade: roxo `#2A0A4A`, ciano `#00E5FF`, dourado `#FFC53D` e rosa `#FF5C8A`, com o logo do baú.
- Títulos em Pixelify Sans e texto em Geist, as duas hospedadas em `fonts/` (sem depender do Google Fonts).
- O banner em imagem saiu: o topo agora é HTML (título, botões e o "Loot do dia", que é sempre o primeiro item de `products.json`).
- As imagens dos achados são os posts do Instagram. Nos cards, o script mede a moldura ciano de cada post e mostra só a foto do produto; o post inteiro aparece na janela de detalhes. Se um item não tiver a moldura (foto crua), ele aparece inteiro, sem recorte. Para forçar isso, use `"full": true` no item.
- Movimento seguindo as skills de design de [Emil Kowalski](https://github.com/emilkowalski/skills): curvas `ease-out` próprias, uma única entrada no topo, `:active` com `scale(0.97)`, hover só em dispositivos com mouse e nada de movimento para quem prefere menos movimento.

## Como colocar no ar (escolha uma opção)

> Importante: descompacte o zip primeiro. O `index.html` precisa ficar na **raiz** do site/repositório — não envie a pasta que envolve os arquivos, senão o endereço principal abre vazio. O conteúdo certo na raiz é: `index.html`, `products.json`, `README.md` e a pasta `img`.

### Opção A — GitHub Pages (grátis, recomendado para automatizar)
1. Crie uma conta em github.com (se ainda não tiver) e um repositório novo chamado `lootdacasa` (público).
2. Envie o **conteúdo** da pasta descompactada para o repositório (botão "uploading an existing file" na página do repo vazio, arraste `index.html`, `products.json`, `README.md` e a pasta `img` — sem a pasta de fora).
3. No repositório: Settings → Pages → Source: "Deploy from a branch" → Branch: `main` / `(root)` → Save.
4. Em 1–2 minutos o site fica em `https://SEU-USUARIO.github.io/lootdacasa/`.
5. Para o Mimo atualizar sozinho todo dia: crie um token em github.com → Settings → Developer settings → Personal access tokens (permissão de escrita no repositório) e me passe pelo cartão seguro. Aí cada achado novo entra no site junto com o post do Instagram.

### Opção B — Netlify Drop (grátis, mais rápido, sem automação direta)
1. Acesse app.netlify.com/drop e arraste a pasta descompactada (a que contém o `index.html` direto dentro dela).
2. O site entra no ar na hora com um endereço tipo `nome-aleatorio.netlify.app` (dá para renomear em Site settings).
3. Para atualizar, arrasta a pasta de novo — ou conecta um repositório do GitHub para atualizar automático.

### Opção C — Railway (você já usa no AutoDM)
1. Crie um projeto novo no Railway a partir de um repositório do GitHub com estes arquivos.
2. Como é site estático, use um servidor simples (ex.: template "static" ou `npx serve`). Gera um domínio `*.up.railway.app` e dá para ligar domínio próprio.

## Domínio próprio (opcional)
Registre algo como `lootdacasa.com.br` (Registro.br, ~R$ 40/ano) e aponte o DNS para o GitHub Pages/Netlify/Railway conforme o painel de cada um. Aí o link da bio fica profissional.

## Depois de no ar
- Coloque o endereço do site no link da bio do @lootdacasa.
- Avise o Mimo do endereço (e do token, se for GitHub) para a automação diária passar a publicar o achado no site também.
