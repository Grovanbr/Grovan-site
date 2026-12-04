"""Motor do Gerador de Demos da Grovan.

Pega um kit de site em modelos/<kit>/index.html e troca os dados ficticios
pelos dados de uma empresa (arquivo .json em _gerador-demos/empresas/).
O resultado vai para demos/<slug>/index.html, usando as fotos do proprio kit.
"""
import html
import json
import re
import unicodedata
import urllib.parse
from pathlib import Path

WHATS_GROVAN = "5511945426510"

FOTOS = {
    "loja": ["vela1", "vela2", "vela3", "vela4", "dif1", "dif3", "sab1", "sab2", "presente1"],
    "restaurante": ["classico", "bacon", "duplo", "veggie", "fritas", "onion", "refri", "suco"],
}


# ---------------------------------------------------------------- utilidades
def slug(txt):
    t = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60] or "empresa"


def esc(t):
    return html.escape(str(t), quote=True)


def tom(cor, quanto=0.85):
    """Mistura a cor com branco (quanto=0.85 => bem clarinha)."""
    c = cor.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda x: round(x + (255 - x) * quanto)
    return "#%02X%02X%02X" % (f(r), f(g), f(b))


def js(v):
    return json.dumps(v, ensure_ascii=False)


def brl(v):
    s = f"{float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + (s[:-3] if s.endswith(",00") else s)


def campos(e):
    """Completa os campos derivados da empresa."""
    d = dict(e)
    d.setdefault("nome_curto", d["nome"])
    cid = d.get("cidade", "")
    d.setdefault("cidade_curta", cid.split(" - ")[0].split("/")[0].strip())
    d.setdefault("endereco", "")
    d.setdefault("bairro", "")
    d.setdefault("instagram", "")
    if d["instagram"] and not d["instagram"].startswith("@"):
        d["instagram"] = "@" + d["instagram"]
    d.setdefault("horarios", [])
    d.setdefault("itens", [])
    d["slug"] = d.get("slug") or slug(d["nome_curto"] + "-" + d["cidade_curta"])
    return d


# --------------------------------------------------------- pecas em comum
def barra_demo(d):
    msg = f"Olá, Grovan! Vi a demonstração do site de {d['nome']} e quero saber mais."
    link = f"https://wa.me/{WHATS_GROVAN}?text={urllib.parse.quote(msg)}"
    return (f'<div class="modelo" role="note"><span>Demonstração feita pela Grovan para {esc(d["nome"])}'
            f'<span class="longo">. Preços e fotos são de exemplo; no site de verdade entram os seus</span>.</span>'
            f'<a href="{link}" target="_blank" rel="noopener">Quero este site</a>'
            f'<a class="v" href="https://grovan.com.br/portfolio/">Ver outros trabalhos</a></div>')


def local(d, sep=" · "):
    partes = [p for p in (d["endereco"], d["bairro"], d["cidade_curta"]) if p]
    return sep.join(partes)


# --------------------------------------------------------------- os kits
def kit_loja(h, d, avisos):
    cor = d.get("cor", "#8A5A3B")
    t = [
        ('<span>Casa Aroma</span>', f'<span>{esc(d["nome_curto"])}</span>'),
        ('placeholder="Buscar velas, difusores..."', 'placeholder="Buscar produtos..."'),
        ('<a class="btn acc" href="#cat-velas">Ver as velas</a>', '<a class="btn acc" href="#cat-todos">Ver os produtos</a>'),
        ('© 2026 Casa Aroma · Loja fictícia, criada como exemplo.',
         f'© 2026 {esc(d["nome"])}' + (f' · {esc(local(d))}' if local(d) else '') + (f' · {esc(d["instagram"])}' if d["instagram"] else '')),
        ('--acc2:#EDE2D4', '--acc2:' + tom(cor, .82)),
    ]
    if d.get("aviso"):
        t.append(('Frete grátis acima de R$ 199 · 5% de desconto no Pix', esc(d["aviso"])))
    if d.get("chamada"):
        t.append(('<span style="color:var(--acc);font-weight:600">Coleção de verão</span>',
                  f'<span style="color:var(--acc);font-weight:600">{esc(d["chamada"])}</span>'))
    if d.get("titulo"):
        t.append(('<h1>Aromas que deixam a casa com cara de férias</h1>', f'<h1>{esc(d["titulo"])}</h1>'))
    if d.get("texto"):
        t.append(('<p>Velas artesanais de cera vegetal, difusores e sabonetes feitos em pequenos lotes.</p>', f'<p>{esc(d["texto"])}</p>'))
    if not d.get("foto_capa"):
        ini = esc(d["nome_curto"][:1].upper())
        t.append(('.banner .arte{background:#2E2621 url(img/vela3.webp) center/cover!important}',
                  f'.banner .arte{{background:linear-gradient(150deg,{tom(cor,.35)},{cor})!important;display:grid;place-items:center}}'
                  f'.banner .arte::after{{content:"{ini}";font:700 9rem/1 Fraunces,Georgia,serif;color:#ffffff55}}'))
    elif d["foto_capa"] != "vela3":
        t.append(('url(img/vela3.webp)', f'url(img/{d["foto_capa"]}.webp)'))
    h = trocar(h, t, avisos)

    if d["itens"]:
        cats, prods = [], []
        for i, it in enumerate(d["itens"], 1):
            c = it.get("cat", "Produtos")
            k = slug(c).replace("-", "")
            if k not in [x[0] for x in cats]:
                cats.append((k, c))
            p = {"id": i, "cat": k, "nome": it["nome"], "preco": float(it.get("preco", 0)),
                 "tipo": "item", "cor": cor, "desc": it.get("desc", ""), "var": it.get("opcoes") or ["Padrão"]}
            if it.get("de"):
                p["de"] = float(it["de"])
            if it.get("tag"):
                p["tag"] = it["tag"]
            if it.get("foto") in FOTOS["loja"]:
                p["foto"] = it["foto"]
            prods.append(p)
        tons = [tom(cor, .86), tom(cor, .78), tom(cor, .9), tom(cor, .72), tom(cor, .82)]
        cor_cat = {k: tons[i % len(tons)] for i, (k, _) in enumerate(cats)}
        h = sub1(h, r"const COR=\{.*?\};", "const COR=" + js(cor_cat) + ";", "lista de cores", avisos)
        h = sub1(h, r"const P=\[.*?\];", "const P=" + js(prods) + ";", "lista de produtos", avisos)
        h = sub1(h, r"const CATS=\[.*?\];", "const CATS=" + js([["todos", "Todos"]] + [list(x) for x in cats]) + ";", "categorias", avisos)
        h = h.replace("const SVG={", 'const SVG={item:(c)=>`<svg viewBox="0 0 100 110"><path d="M24 40h52l-5 58H29z" fill="${c}" opacity=".9"/>'
                      '<path d="M38 42v-8a12 12 0 0 1 24 0v8" fill="none" stroke="#2E2621" stroke-width="3"/></svg>`,', 1)
    return troca_cor(h, "#8A5A3B", cor)


def kit_salao(h, d, avisos):
    cor = d.get("cor", "#B5476A")
    t = [
        ('<span><b>Bella Flor</b><small>Studio de beleza</small></span>',
         f'<span><b>{esc(d["nome_curto"])}</b><small>{esc(d.get("subtitulo", "Salão de beleza"))}</small></span>'),
        ('<h5 style="margin-top:8px">Studio Bella Flor</h5>', f'<h5 style="margin-top:8px">{esc(d["nome"])}</h5>'),
        ('© 2026 Studio Bella Flor', f'© 2026 {esc(d["nome"])}'),
        ('Profissionais fixas, que lembram do seu nome e do seu último tom. Retratos ilustrados.',
         f'No site real, aqui entra a equipe de {esc(d["nome_curto"])}. Retratos ilustrados.'),
        ('<h4>Marina Flor</h4><p>Fundadora · coloração e mechas</p>', '<h4>Profissional</h4><p>Cabelo</p>'),
        ('<h4>Jéssica Souza</h4><p>Unhas em gel e alongamento</p>', '<h4>Profissional</h4><p>Unhas</p>'),
        ('<h4>Renata Lima</h4><p>Estética facial e sobrancelhas</p>', '<h4>Profissional</h4><p>Estética</p>'),
        ('--rosa2:#F6DCE3', '--rosa2:' + tom(cor, .82)),
        ('<li>Rua das Acácias, 120</li><li>Vila Exemplo · São Paulo</li><li>@bellaflor.studio</li>',
         "".join(f"<li>{esc(x)}</li>" for x in (d["endereco"], " · ".join(p for p in (d["bairro"], d["cidade_curta"]) if p), d["instagram"]) if x)),
    ]
    if d["horarios"]:
        t.append(('<li>Ter a sex: 9h às 19h</li><li>Sábado: 8h às 17h</li><li>Dom e seg: fechado</li>',
                  "".join(f"<li>{esc(x)}</li>" for x in d["horarios"])))
    if d.get("subtitulo"):
        t.append(('<p>Cabelo, unhas e estética com hora marcada.</p>', f'<p>{esc(d["subtitulo"])} com hora marcada.</p>'))
    if d.get("chamada"):
        t.append(('<small>Cabelo · Unhas · Estética</small>', f'<small>{esc(d["chamada"])}</small>'))
    if d.get("titulo"):
        t.append(('<h1>Você merece sair daqui se sentindo <em>linda</em></h1>', f'<h1>{esc(d["titulo"])}</h1>'))
    h = trocar(h, t, avisos)
    if d["itens"]:
        grupos = {}
        for it in d["itens"]:
            grupos.setdefault(it.get("cat", "Serviços"), []).append(it)
        carta = "".join(f'\n    <div><h3>{esc(c)}</h3>' + "".join(
            f'<div class="linha"><span>{esc(i["nome"])}</span><span></span><b>{esc(brl(i.get("preco", 0)))}</b></div>' for i in its) + '</div>'
            for c, its in grupos.items())
        h = sub1(h, r'<div class="carta">.*?\n  </div>\n</div></section>', '<div class="carta">' + carta + '\n  </div>\n</div></section>', "carta de serviços", avisos)
        s = [[i["nome"], round(float(i.get("preco", 0))), 60] for i in d["itens"][:8]]
        h = sub1(h, r"const S=\[.*?\];", "const S=" + js(s) + ";", "serviços da agenda", avisos)
    return troca_cor(h, "#B5476A", cor)


def kit_restaurante(h, d, avisos):
    cor = d.get("cor", "#F2A007")
    t = [
        ('<b>Brasa & Cia</b>', f'<b>{esc(d["nome_curto"])}</b>'),
        ('© 2026 Brasa & Cia', f'© 2026 {esc(d["nome"])}'),
        ('Pedido Brasa & Cia', f'Pedido {d["nome_curto"].replace("`", "")}'),
        ('<b>Av. Exemplo, 980</b>Centro · São Paulo · @brasaecia',
         f'<b>{esc(d["endereco"] or d["cidade_curta"])}</b>' + esc(" · ".join(p for p in (d["bairro"], d["cidade_curta"], d["instagram"]) if p))),
    ]
    if d.get("titulo"):
        t.append(('<h1>Hambúrguer<br>na <span>brasa</span></h1>', f'<h1>{esc(d["titulo"])}</h1>'))
    if d.get("texto"):
        t.append(('<p>Pão de fermentação natural, carne moída na hora e entrega em até 40 minutos no bairro. Monte o pedido aqui e mande direto no WhatsApp.</p>',
                  f'<p>{esc(d["texto"])} Monte o pedido aqui e mande direto no WhatsApp.</p>'))
    if d["horarios"]:
        t.append(('<span><b>18h–23h30</b>terça a domingo</span>', f'<span><b>Horário</b>{esc(d["horarios"][0])}</span>'))
    h = trocar(h, t, avisos)
    if d["itens"]:
        m = {}
        for it in d["itens"]:
            f = it.get("foto")
            arte = (f'<img src="img/{f}.webp" alt="" loading="lazy">' if f in FOTOS["restaurante"]
                    else f'<span style="font-size:2.4rem">{esc(it.get("emoji", "🍽️"))}</span>')
            m.setdefault(it.get("cat", "Cardápio"), []).append([it["nome"], it.get("desc", ""), float(it.get("preco", 0)), arte])
        h = sub1(h, r"const M=\{.*?\};", "const M=" + js(m) + ";", "cardápio", avisos)
        h = h.replace('let aba="Burgers";', "let aba=" + js(next(iter(m))) + ";", 1)
        if not d.get("combo"):
            h = h.replace('<div class="combo">', '<div class="combo" hidden>', 1)
    return troca_cor(h, "#F2A007", cor)


def kit_oficina(h, d, avisos):
    cor = d.get("cor", "#D92D20")
    t = [
        ('<span><b>Motor Certo</b><small>Auto Center · desde 2011</small></span>',
         f'<span><b>{esc(d["nome_curto"])}</b><small>{esc(d.get("subtitulo", "Oficina mecânica"))}</small></span>'),
        ('Motor Certo Auto Center · Rua Exemplo das Oficinas, 45 · São Paulo<br>Seg a sex 8h–18h · Sáb 8h–12h',
         esc(d["nome"] + (" · " + local(d) if local(d) else "")) + "<br>" + esc(" · ".join(d["horarios"]) or "Seg a sex 8h–18h · Sáb 8h–12h")),
    ]
    if d.get("telefone"):
        t.append(('<span class="tel">(11) 0000-0000</span>', f'<span class="tel">{esc(d["telefone"])}</span>'))
    if d.get("chamada"):
        t.append(('MECÂNICA GERAL · REVISÃO · ELÉTRICA', esc(d["chamada"].upper())))
    if d.get("nota_google"):
        t.append(('<div><b>15 anos</b>no bairro</div><div><b>4,8/5</b>no Google</div>',
                  f'<div><b>{esc(d["cidade_curta"])}</b>atendimento local</div><div><b>{esc(d["nota_google"])}/5</b>no Google</div>'))
    h = trocar(h, t, avisos)
    if d["itens"]:
        s = [[i["nome"], round(float(i.get("preco", 0))), round(float(i.get("preco_max", i.get("preco", 0))))] for i in d["itens"]]
        h = sub1(h, r"const S=\[.*?\];", "const S=" + js(s) + ";", "serviços", avisos)
    return troca_cor(h, "#D92D20", cor)


def kit_clinica(h, d, avisos):
    cor = d.get("cor", "#0F8B8D")
    t = [
        ('<span><b>Vitalis</b><small>Fisioterapia e pilates</small></span>',
         f'<span><b>{esc(d["nome_curto"])}</b><small>{esc(d.get("subtitulo", "Fisioterapia"))}</small></span>'),
        ('Clínica Vitalis · Rua da Saúde Exemplo, 300, sala 12 · São Paulo<br>Seg a sex 7h–20h · Sáb 8h–12h',
         esc(d["nome"] + (" · " + local(d) if local(d) else "")) + "<br>" + esc(" · ".join(d["horarios"]) or "Seg a sex 7h–20h · Sáb 8h–12h")),
        ('Fisioterapeutas com registro no conselho regional. Retratos ilustrados.',
         f'No site real, aqui entra a equipe de {esc(d["nome_curto"])}. Retratos ilustrados.'),
        ('<b>Dra. Laura Costa</b>', '<b>Profissional da equipe</b>'),
        ('<b>Dr. Pedro Moura</b>', '<b>Profissional da equipe</b>'),
        ('<b>Dra. Ana Silveira</b>', '<b>Profissional da equipe</b>'),
        ('--teal2:#D7EFEE', '--teal2:' + tom(cor, .85)),
    ]
    if d.get("chamada"):
        t.append(('Avaliação individual · turmas de até 3 pessoas', esc(d["chamada"])))
    if d.get("titulo"):
        t.append(('<h1>Movimento sem dor, <em>no seu ritmo</em></h1>', f'<h1>{esc(d["titulo"])}</h1>'))
    h = trocar(h, t, avisos)
    return troca_cor(h, "#0F8B8D", cor)


KITS = {
    "loja": ("Loja virtual (produtos, doces, roupas, presentes)", "Casa Aroma", kit_loja),
    "salao": ("Salão de beleza, estética, barbearia", "Studio Bella Flor", kit_salao),
    "restaurante": ("Lanchonete, hamburgueria, delivery", "Brasa & Cia", kit_restaurante),
    "oficina": ("Oficina mecânica, auto center", "Motor Certo", kit_oficina),
    "clinica": ("Clínica, fisioterapia, consultório", "Clínica Vitalis", kit_clinica),
}


# ---------------------------------------------------------------- motor
def trocar(h, pares, avisos):
    for de, para in pares:
        if de in h:
            h = h.replace(de, para)
        else:
            avisos.append("Trecho do kit não encontrado (o kit mudou?): " + de[:60])
    return h


def sub1(h, padrao, novo, nome, avisos):
    h2, n = re.subn(padrao, lambda m: novo, h, count=1, flags=re.S)
    if not n:
        avisos.append("Não achei a " + nome + " no kit.")
    return h2


def troca_cor(h, velha, nova):
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", nova or ""):
        return h
    return re.sub(re.escape(velha), nova.upper(), h, flags=re.I)


def gerar(pasta_site, empresa):
    """Gera a demo. Devolve (caminho do index.html, link publico, avisos)."""
    site = Path(pasta_site)
    d = campos(empresa)
    kit = d.get("kit")
    if kit not in KITS:
        raise ValueError(f"Kit '{kit}' não existe. Use: {', '.join(KITS)}")
    _, nome_kit, func = KITS[kit]
    h = (site / "modelos" / kit / "index.html").read_text(encoding="utf-8")
    avisos = []

    h = re.sub(r"<title>.*?</title>", f"<title>{esc(d['nome'])} · Demonstração Grovan</title>", h, count=1)
    h = re.sub(r'<meta name="description" content="[^"]*">',
               f'<meta name="description" content="Demonstração de site feita pela Grovan para {esc(d["nome"])}.">', h, count=1)
    if '<meta name="robots"' not in h:
        h = h.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
    h = func(h, d, avisos)
    h = h.replace("Empresa fictícia, criada como exemplo.", "Demonstração feita pela Grovan.")
    h = sub1(h, r'<div class="modelo" role="note">.*?</div>', barra_demo(d), "barra do modelo", avisos)
    # fotos: usa as do proprio kit, sem copiar arquivos
    h = re.sub(r'(src="|url\()img/', lambda m: m.group(1) + f"../../modelos/{kit}/img/", h)
    sobra = nome_kit.split()[-1]
    if sobra in h:
        avisos.append(f"Ainda aparece '{sobra}' (nome do modelo) na página. Confira.")

    saida = site / "demos" / d["slug"]
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "index.html").write_text(h, encoding="utf-8")
    link = f"https://grovan.com.br/demos/{d['slug']}/"
    (saida / "mensagem.txt").write_text(mensagem(d, link), encoding="utf-8")
    return saida / "index.html", link, avisos


def mensagem(d, link):
    quem = d.get("contato") or ""
    return (f"Olá{', ' + quem if quem else ''}! Tudo bem? Sou o Cristian, da Grovan. "
            f"Montei uma demonstração de como ficaria um site para a {d['nome_curto']}, "
            f"com {'pedido pelo WhatsApp' if d['kit'] == 'restaurante' else 'agendamento online' if d['kit'] in ('salao', 'clinica') else 'orçamento pelo WhatsApp' if d['kit'] == 'oficina' else 'loja online e carrinho'}:\n\n"
            f"{link}\n\n"
            "Os preços e fotos são só de exemplo. Se gostar, eu coloco os seus produtos, fotos e preços "
            "e deixo no ar com o seu domínio. Sem compromisso: posso te mandar os valores?")


def carregar_empresas(pasta):
    out = []
    for f in sorted(Path(pasta).glob("*.json")):
        try:
            out.append((f, json.loads(f.read_text(encoding="utf-8"))))
        except Exception as e:  # arquivo com erro de digitação
            out.append((f, {"_erro": str(e)}))
    return out
