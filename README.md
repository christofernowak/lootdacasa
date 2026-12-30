# Loot da Casa — site de achados

Página única com os achados geek do @lootdacasa e links de afiliado da Shopee.
Sem build: é só HTML + `products.json` + imagens. Cada achado novo entra como um item no topo de `products.json` (com a imagem em `img/`), e a página se atualiza sozinha.

## Home (versão 3): inventário
- Cada achado é um item de inventário. A cor da moldura mostra o desconto sobre o preço antigo: lendário (dourado) 50%+, épico (rosa) 30%+, raro (ciano) 15%+, comum sem destaque.
- O topo mostra o "Último drop", que é sempre o primeiro item de `products.json`. O card inteiro leva para a Shopee.
- "Coleções do Instagram" lista os carrosséis que têm página em `p/`.
- Títulos em Pixelify Sans, texto e preços em Geist, as duas em `fonts/`.

## O que roda sozinho (GitHub Action)
`.github/workflows/build.yml` roda `tools/build.py` a cada push em `products.json`, `p/`, `img/`, `pets.json` ou `index.html`, e salva o resultado num commit do github-actions:
- `collections.json`: refeito a partir das páginas de `p/` cujo `og:title` termina em "— Loot da Casa" (páginas de carrossel). Página que redireciona fica de fora. Não precisa editar à mão.
- `img/t/*.webp`: miniaturas de 560 px para a vitrine carregar rápido no celular.
- `index.html`: o conteúdo entre os marcadores `<!--drop-->`, `<!--grid-->`, `<!--rail-->`, `<!--ld-->` etc. é reescrito com os achados, para o Google ler sem JavaScript. Edite o resto do arquivo normalmente, mas não apague os marcadores.
- `sitemap.xml`: home, pets e todas as páginas de `p/`.

Para a automação, nada muda: continua publicando `products.json`, as imagens em `img/` e as páginas em `p/`. Uma coleção nova aparece na home quando a página dela em `p/` tem:
```html
<meta property="og:title" content="Nome da coleção: 5 achados geek — Loot da Casa">
<meta property="og:description" content="... Preços do post de 29/12/2026 ...">
<meta property="og:image" content="https://lootdacasa.com.br/img/capa-da-colecao.jpg">
```
e os links `https://s.shopee.com.br/...` dos itens no corpo da página.

Para rodar à mão: `pip install pillow && python tools/build.py`.
