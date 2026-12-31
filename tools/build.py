#!/usr/bin/env python3
"""Gera os arquivos derivados do Loot da Casa a partir de products.json e das páginas em p/.

Roda sozinho pela GitHub Action (.github/workflows/build.yml) a cada push, e também à mão:
    pip install pillow && python tools/build.py

O que faz:
  1. collections.json: lista as páginas de carrossel em p/ (título "... — Loot da Casa"), mais nova primeiro.
  2. img/t/*.webp: miniaturas leves dos achados e das capas das coleções.
  3. index.html: escreve no HTML, entre os marcadores <!--nome--> e <!--/nome-->, o último drop,
     a vitrine, os filtros, as coleções e os dados estruturados (JSON-LD), para o Google ler sem JavaScript.
  4. sitemap.xml: home, pets e todas as páginas de p/ com a data da última mudança.
Nada aqui altera products.json, pets.json ou as páginas de p/.
"""
import html, json, math, os, re, subprocess, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://lootdacasa.com.br"
MES = "jan fev mar abr mai jun jul ago set out nov dez".split()
THUMB = 560

def esc(s): return html.escape(str(s if s is not None else ""), quote=True)
def money(v): return "R$ " + f"{float(v or 0):.2f}".replace(".", ",")
def jround(x): return int(math.floor(x + 0.5))
def off(p):
    o, n = p.get("old_price") or 0, p.get("price_num") or 0
    return jround((1 - n / o) * 100) if o and o > n else 0
def rarity(p):
    d = off(p)
    return ("r-leg", "Lendário") if d >= 50 else ("r-epi", "Épico") if d >= 30 else ("r-rar", "Raro") if d >= 15 else ("r-com", "")
def day(d):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", d or "")
    return f"{int(m[3])} {MES[int(m[2]) - 1]}" if m else ""
def K(n):
    if n >= 1000:
        s = f"{n / 1000:.1f}".replace(".0", "").replace(".", ",")
        return s + " mil"
    return str(n)
def url(u): return u if re.match(r"^https://", u or "") else "#"

def git_date(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(path)], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out or None
    except Exception:
        return None

def thumb(src):
    """img/x.jpg -> img/t/x.webp (cria se faltar ou se a original for mais nova)."""
    src_p = ROOT / src
    if not src_p.exists():
        return None
    out = Path("img/t") / (src_p.stem + ".webp")
    out_p = ROOT / out
    if not out_p.exists() or out_p.stat().st_mtime < src_p.stat().st_mtime:
        try:
            from PIL import Image
        except ImportError:
            return out.as_posix() if out_p.exists() else None
        out_p.parent.mkdir(parents=True, exist_ok=True)
        im = Image.open(src_p).convert("RGB")
        im.thumbnail((THUMB, THUMB * 2))
        im.save(out_p, "WEBP", quality=80, method=6)
    return out.as_posix()

# ---------- coleções ----------
def meta(page, prop):
    m = re.search(r'<meta property="%s" content="([^"]*)"' % re.escape(prop), page)
    return html.unescape(m[1]) if m else ""

def collections():
    items = []
    for f in sorted((ROOT / "p").glob("*.html")):
        page = f.read_text(encoding="utf-8", errors="ignore")
        if re.search(r'http-equiv="refresh"|location\.replace', page, re.I):
            continue
        title = meta(page, "og:title")
        if not title.endswith("— Loot da Casa"):
            continue  # páginas de produto têm "Nome — R$ preço"
        name = re.sub(r"\s*—\s*Loot da Casa$", "", title)
        name = re.sub(r":\s*(top\s*)?\d+\s+achados geek$", "", name, flags=re.I).strip()
        desc = meta(page, "og:description")
        m = re.search(r"(\d{2})/(\d{2})/(\d{4})", desc)
        d = f"{m[3]}-{m[2]}-{m[1]}" if m else (git_date(f) or date.today().isoformat())
        img = re.sub(r"^https?://[^/]+/", "", meta(page, "og:image"))
        n = len(set(re.findall(r"https://s\.shopee\.com\.br/\w+", page)))
        items.append({"title": name, "items": n, "image": img, "url": f"{SITE}/p/{f.name}", "date": d})
    items.sort(key=lambda c: c["date"], reverse=True)
    return items

# ---------- HTML (o mesmo que o script da página desenha) ----------
def price(p):
    s = str(p.get("price") or money(p.get("price_num"))).strip()
    m = re.match(r"^(a partir de)?\s*(R\$\s?[\d.]+(?:,\d{2})?)\s*(.*)$", s, re.I)
    pre, val, note = (m[1] or "", m[2], re.sub(r"\bc/\s*", "com ", m[3], flags=re.I)) if m else ("", s, "")
    o = p.get("old_price") or 0
    return ('<p class="pr">' + (f"<small>{esc(pre)}</small>" if pre else "") + f"<b>{esc(val)}</b>"
            + (f"<i>{esc(note)}</i>" if note else "") + (f"<s>{money(o)}</s>" if o > (p.get('price_num') or 0) else "") + "</p>")

def rar(p):
    _, n = rarity(p); d = off(p)
    return f'<p class="rar">{esc(n)}{f"<b>-{d}%</b>" if d else ""}</p>' if (n or d) else ""

def img(p, lazy=True, full=False):
    src = p["image"]
    t = None if full else thumb(src)
    a = f'src="{esc(t or src)}"' + (f' data-full="{esc(src)}"' if t else "")
    return f'<img {a} alt="{esc(p["name"])}" width="600" height="600"' + (' loading="lazy"' if lazy else ' fetchpriority="high"') + ' decoding="async">'

def link(p): return f'href="{esc(url(p.get("link")))}" target="_blank" rel="noopener sponsored"'

def slot(p):
    r, _ = rarity(p)
    return (f'<a class="slot" {link(p)} aria-label="{esc(p["name"])}, {esc(p.get("price"))}. Ver na Shopee"><span class="fr {r}"><span class="in">'
            f'<span class="shot">{img(p)}</span><span class="meta">{rar(p)}<span class="nm">{esc(p["name"])}</span>{price(p)}'
            '<span class="go" aria-hidden="true">Ver na Shopee</span></span></span></span></a>')

def drop(p):
    r, _ = rarity(p)
    rate = ""
    if p.get("rating") and (p.get("reviews") or 0) >= 20:
        rate = f'<p class="rate"><span>★</span> {str(p["rating"]).replace(".", ",")} de nota em {K(p["reviews"])} avaliações na Shopee</p>'
    from urllib.parse import quote
    share = "https://wa.me/?text=" + quote(f'Olha esse achado geek: {p["name"]} por {p.get("price")} {p.get("link")}')
    return (f'<div class="stage {r}"><div class="fr big"><div class="in"><div class="dhead"><span>Último drop</span>'
            f'<time datetime="{esc(p.get("date"))}">{esc(day(p.get("date")))}</time></div>'
            f'<a class="shot" {link(p)} tabindex="-1" aria-hidden="true">{img(p, lazy=False, full=True)}</a>'
            f'<div class="dbody">{rar(p)}<h2 class="dname">{esc(p["name"])}</h2>{rate}{price(p)}'
            f'<div class="dacts"><a class="cta gold" {link(p)}>Ver oferta na Shopee</a>'
            f'<a class="share" href="{esc(share)}" target="_blank" rel="noopener" aria-label="Mandar no WhatsApp">'
            '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5.1-1.3A10 10 0 1 0 12 2zm5.2 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.9-1.2-4.7-4.1-4.9-4.3-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.4 1.8 2.2 1.2 1.1 2.3 1.5 2.6 1.6.3.1.5.1.7-.1l1-1.2c.2-.3.4-.2.7-.1l2.1 1c.3.2.5.3.6.4 0 .1 0 .7-.2 1.3z"/></svg></a></div></div></div></div></div>')

def top3(P):
    t = [q for q in sorted(P[1:], key=lambda q: -off(q))[:3] if off(q)]
    if not t: return ""
    return "<h2>Maiores descontos agora</h2>" + "".join(
        f'<a class="t3 {rarity(q)[0]}" {link(q)}><span class="shot">{img(q)}</span><span><span class="n">{esc(q["name"])}</span>{price(q)}</span>{rar(q)}</a>' for q in t)

def chips(P):
    cats = list(dict.fromkeys(p["category"] for p in P))
    opts = [("all", "Tudo", len(P))] + [(c, c, sum(p["category"] == c for p in P)) for c in cats] + \
           [("30", "Até R$ 30", sum((p.get("price_num") or 0) <= 30 for p in P)), ("deal", "Com desconto", sum(off(p) >= 15 for p in P))]
    return "".join(f'<button class="chip" data-f="{esc(v)}" aria-pressed="{"true" if v == "all" else "false"}">{esc(l)} <small>{n}</small></button>' for v, l, n in opts)

def rail(C):
    out = []
    for c in C:
        t = thumb(c["image"])
        src = f'src="{esc(t or c["image"])}"' + (f' data-full="{esc(c["image"])}"' if t else "")
        n = int(c.get("items") or 0)
        out.append(f'<a class="col" href="{esc(url(c["url"]))}"><span class="fr"><span class="in"><span class="shot"><img {src} alt="{esc(c["title"])}" width="1080" height="1350" loading="lazy" decoding="async"></span></span></span>'
                   f'<h3>{esc(c["title"])}</h3><span>{f"{n} achados com link" if n else "Ver os achados"}</span></a>')
    return "".join(out)

def ld(P, C):
    pages = {f.stem for f in (ROOT / "p").glob("*.html")}
    items = []
    for i, p in enumerate(P, 1):
        stem = Path(p["image"]).stem
        prod = {"@type": "Product", "name": p["name"], "image": f'{SITE}/{p["image"]}', "category": p["category"],
                "description": f'Achado geek selecionado pelo @lootdacasa: {p["name"]}. Preço conferido em {p.get("date") or "data do post"}; a venda é feita pela Shopee, pelo link de afiliado.',
                "offers": {"@type": "Offer", "price": f'{float(p.get("price_num") or 0):.2f}', "priceCurrency": "BRL", "url": p.get("link"),
                           "availability": "https://schema.org/InStock",
                           "seller": {"@type": "Organization", "name": "Shopee"}}}
        if stem in pages:
            prod["url"] = f"{SITE}/p/{stem}.html"
        items.append({"@type": "ListItem", "position": i, "item": prod})
    data = [
        {"@context": "https://schema.org", "@type": "WebSite", "name": "Loot da Casa", "url": SITE + "/", "inLanguage": "pt-BR",
         "description": "Achados geek da Shopee para casa: setup gamer, luminárias, quarto geek e presentes, com preço conferido."},
        {"@context": "https://schema.org", "@type": "Organization", "name": "Loot da Casa", "url": SITE + "/", "logo": SITE + "/img/logo.jpg",
         "sameAs": ["https://www.instagram.com/lootdacasa/", "https://t.me/lootdacasa"]},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "Achados geek do Loot da Casa", "numberOfItems": len(P), "itemListElement": items},
    ]
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"

def put(doc, name, content):
    pat = re.compile(r"<!--%s-->.*?<!--/%s-->" % (name, name), re.S)
    if not pat.search(doc):
        sys.exit(f"marcador <!--{name}--> não encontrado no index.html")
    return pat.sub(lambda _: f"<!--{name}-->{content}<!--/{name}-->", doc)

def sitemap(P):
    urls = [(SITE + "/", max([p.get("date") or "" for p in P] + [git_date(ROOT / "index.html") or ""])),
            (SITE + "/pets/", git_date(ROOT / "pets.json") or git_date(ROOT / "pets/index.html"))]
    for f in sorted((ROOT / "p").glob("*.html")):
        if re.search(r'http-equiv="refresh"|location\.replace', f.read_text(encoding="utf-8", errors="ignore"), re.I):
            continue
        urls.append((f"{SITE}/p/{f.name}", git_date(f)))
    rows = "".join(f"<url><loc>{esc(u)}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>\n" for u, d in urls)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n"

def main():
    P = [p for p in json.loads((ROOT / "products.json").read_text(encoding="utf-8")) if p and p.get("name")]
    C = collections()
    (ROOT / "collections.json").write_text(json.dumps(C, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    doc = (ROOT / "index.html").read_text(encoding="utf-8")
    if P:
        doc = put(doc, "pre", f'<link rel="preload" as="image" href="{esc(P[0]["image"])}" fetchpriority="high">')
        doc = put(doc, "drop", drop(P[0]))
        doc = put(doc, "top3", top3(P))
    doc = put(doc, "chips", chips(P))
    doc = put(doc, "count", f'{len(P)} {"item" if len(P) == 1 else "itens"}')
    doc = put(doc, "grid", "".join(slot(p) for p in P))
    doc = put(doc, "rail", rail(C))
    doc = put(doc, "ld", ld(P, C))
    (ROOT / "index.html").write_text(doc, encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(P), encoding="utf-8")
    print(f"{len(P)} achados, {len(C)} coleções, sitemap com {sitemap(P).count('<url>')} páginas")

if __name__ == "__main__":
    main()
