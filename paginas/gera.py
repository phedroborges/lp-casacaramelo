#!/usr/bin/env python3
"""Gera as páginas internas em public/<endereço>/index.html.

Estilo, ícones, pixels e rodapé saem do public/index.html, então mudou lá, é só rodar de novo:
    python3 paginas/gera.py
"""
import json, pathlib, re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PUB = RAIZ / "public"
DOM = "https://acasacaramelo.com.br"
home = (PUB / "index.html").read_text()


def trecho(ini, fim, inclui_fim=True, txt=home):
    a = txt.index(ini)
    b = txt.index(fim, a)
    return txt[a:b + (len(fim) if inclui_fim else 0)]


def absoluto(t):
    """assets/ vira /assets/ e âncoras da LP viram /#âncora"""
    t = re.sub(r'(?<![/\w])assets/', '/assets/', t)
    return t


def foto(nome, larguras, w, h, alt, sizes, extra='loading="lazy"', estilo=""):
    """larguras: lista de (sufixo, largura real)"""
    ss = ", ".join(f"/assets/img/{nome}{s}.webp {l}w" for s, l in larguras)
    st = f' style="{estilo}"' if estilo else ""
    return (f'<img src="/assets/img/{nome}{larguras[-1][0]}.webp" srcset="{ss}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{alt}" {extra}{st}>')


ESTILO = absoluto(trecho("<style>", "</style>", False)) + (RAIZ / "paginas/paginas.css").read_text() + "</style>"
PIXELS = trecho("<!-- Pixel do Tintim", "</head>", False)
NOSCRIPT = trecho("<noscript><img", "</noscript>")
SIMBOLOS = trecho('<svg width="0" height="0"', "</symbol>\n</svg>")
RODAPE = absoluto(trecho('<footer class="rodape">', "</nav>\n\n<script>", False))
RODAPE += "</nav>\n"
LINHA = absoluto(trecho('<ol class="linha">', "</ol>"))
PARCEIROS = absoluto(trecho('<div class="parceiros">', "</ul>")) + "</div>"
MOSAICO = absoluto(trecho('<div class="mosaico">', "</div>"))
# a foto das rações já está no topo da página da loja: aqui entra a da farmácia
MOSAICO = re.sub(r'<figure class="m1">.*?</figure>', lambda _: '<figure class="m1">' + foto("loja-farmacia", [("-400", 400), ("-800", 800), ("", 1400)], 1400, 1867, "Prateleiras da farmácia veterinária", "(max-width: 759px) 46vw, 300px") + '</figure>', MOSAICO, flags=re.S)
CIRURGIA = absoluto(trecho('<div class="cirurgia">', "</ol>")) + "</div></div>"

ZAP = "https://tintim.link/s/yB8zr3EW"


def botao(texto, cor="creme"):
    return (f'<a class="btn btn--{cor}" href="{ZAP}" target="_blank" rel="noopener">'
            f'<svg class="ico" aria-hidden="true"><use href="#i-zap"/></svg>{texto}</a>')


VISITA = """
<section class="passa">
  <div class="wrap passa__grade">
    <div>
      <h2 class="titulo">Estamos na Castelo Branco.</h2>
      <p>Av. Castelo Branco, Qd. 09, Lt. 10<br>Setor José de Oliveira Martins, <span style="white-space:nowrap">Mineiros-GO</span></p>
      <a class="btn btn--rosa" href="https://www.google.com/maps/dir/?api=1&amp;destination=Casa+Caramelo+Mineiros+GO" target="_blank" rel="noopener"><svg class="ico" aria-hidden="true"><use href="#i-pino"/></svg>Ver como chegar</a>
    </div>
    <div class="passa__horas">
      %s
    </div>
  </div>
</section>
"""
T_CONS = """<table class="horarios"><caption>Consultório</caption>
        <tr><th scope="row">Segunda a sexta</th><td>8h às 13h e 15h às 18h</td></tr>
        <tr><th scope="row">Sábado</th><td>7h30 às 14h</td></tr>
        <tr><th scope="row">Domingo</th><td>Fechado</td></tr></table>"""
T_LOJA = """<table class="horarios"><caption>Loja e farmácia</caption>
        <tr><th scope="row">Segunda a sexta</th><td>7h30 às 18h</td></tr>
        <tr><th scope="row">Sábado</th><td>7h30 às 14h</td></tr>
        <tr><th scope="row">Domingo</th><td>Fechado</td></tr></table>"""

# ------------------------------------------------------------------ conteúdo
racoes = json.loads((RAIZ / "catalogo/racoes.json").read_text())["produtos"]
MARCAS = {}
for p in racoes:
    if p["categoria"] != "Areia":
        m = "Supra" if "Supra" in p["marca"] else p["marca"]
        MARCAS[m] = MARCAS.get(m, 0) + 1
MARCAS = [m for m, _ in sorted(MARCAS.items(), key=lambda x: -x[1])]


def faixa():
    """faixa com as logos oficiais (assets/img/marca-*.webp, fundo branco): a lista vai duas vezes e anda metade, então o loop fecha sem emenda"""
    from PIL import Image
    itens = ""
    for m in MARCAS:
        arq = "marca-" + m.lower().replace("ó", "o").replace(" ", "-") + ".webp"
        w, h = Image.open(PUB / "assets/img" / arq).size
        # mesma área pra todas: logo comprida fica mais baixa, logo compacta fica mais alta
        alt = min(84, max(40, round((8600 / (w / h)) ** .5)))
        itens += f'<li><img src="/assets/img/{arq}" width="{round(alt * w / h)}" height="{alt}" alt="{m}" loading="lazy"></li>'
    copia = re.sub(r'alt="[^"]*"', 'alt=""', itens)
    return (f'<div class="faixa"><div class="faixa__trilho"><ul>{itens}</ul>'
            f'<ul aria-hidden="true">{copia}</ul></div></div>')


FAIXA = faixa()

PAGINAS = [
    dict(
        url="veterinario-em-mineiros", nome="Consultório", cor="violeta",
        title="Consultório veterinário em Mineiros-GO | Casa Caramelo",
        desc="Veterinário em Mineiros-GO para cães e gatos: consulta, vacina, ultrassom, coleta de exames e testes rápidos. Fernando Costa Luciano, CRMV-GO 8293. Marque pelo WhatsApp.",
        h1="Veterinário em Mineiros para cães e gatos.",
        lead="Quem atende é o Fernando, no Consultório Caramelo, que fica dentro da nossa loja. Marque pelo WhatsApp ou chegue direto.",
        cta="Agendar uma consulta", cartao="Consultas, vacinas, ultrassom e exames.",
        selo="gato-piscando",
        figura=foto("fernando-dalmata", [("-480", 480), ("", 864)], 864, 1080, "O veterinário Fernando, de jaleco lilás, ao lado de um dálmata", "(max-width: 899px) min(420px, 80vw), 420px", 'fetchpriority="high"', "object-position:50% 30%"),
        legenda="Fernando Costa Luciano<span>Médico-veterinário, CRMV-GO 8293</span>",
        corpo=f"""
<section class="bloco bloco--creme">
  <div class="wrap">
    <h2 class="titulo">O que dá pra resolver aqui.</h2>
    <ul class="servicos">
      <li><div><strong>Consulta</strong><span>Pra cães e gatos, do filhote ao idoso.</span></div></li>
      <li><div><strong>Vacina</strong><span>Protocolo completo e carteirinha sempre em dia.</span></div></li>
      <li><div><strong>Ultrassom</strong><span>Feito aqui mesmo, sem mandar você pra outro endereço.</span></div></li>
      <li><div><strong>Coleta de exames</strong><span>A amostra é colhida aqui e o Fernando explica o resultado pra você.</span></div></li>
      <li><div><strong>Teste rápido</strong><span>Resultado em minutos para as suspeitas mais comuns.</span></div></li>
      <li><div><strong>Atestado de saúde</strong><span>Pra quem vai viajar com o pet.</span></div></li>
    </ul>
  </div>
</section>

<section class="bloco bloco--violeta">
  <div class="wrap dupla">
    <div>
      <h2 class="titulo adesivo">Não espere pra trazer.</h2>
      <p class="lead">Alguns sinais pedem veterinário no mesmo dia:</p>
      <ul class="sinais">
        <li>Gato que vai à caixa de areia e não consegue fazer xixi</li>
        <li>Vômito ou diarreia que se repete, ou com sangue</li>
        <li>Dificuldade pra respirar</li>
        <li>Barriga inchada e dura de repente</li>
        <li>Mais de um dia sem comer</li>
        <li>Comeu veneno, remédio de gente ou chocolate</li>
      </ul>
    </div>
    <div class="ficha">
      <h3 class="sub">O que trazer na consulta</h3>
      <ul class="lista">
        <li>A carteirinha de vacina, se tiver</li>
        <li>Exames antigos e receitas</li>
        <li>O nome dos remédios que ele toma</li>
        <li>Um vídeo do que está acontecendo, se for tosse, mancar ou tremor</li>
        <li>Guia pro cachorro e caixa de transporte pro gato</li>
      </ul>
      {botao("Falar com o consultório")}
    </div>
  </div>
  <div class="wrap">{CIRURGIA}</div>
</section>
""", horas=T_CONS),

    dict(
        url="farmacia-veterinaria", nome="Farmácia", cor="violeta",
        title="Farmácia veterinária em Mineiros-GO | Casa Caramelo",
        desc="A farmácia pet mais completa de Mineiros-GO: antipulgas, vermífugos, antibióticos, dermatológicos, suplementos e pós-operatório. Pergunte pelo remédio no WhatsApp.",
        h1="Farmácia veterinária em Mineiros, com a prateleira cheia.",
        lead="Do antipulgas ao remédio de uso contínuo. Mande o nome ou a foto da receita e a gente responde se tem.",
        cta="Perguntar por um remédio", cartao="Do antipulgas ao remédio de uso contínuo.",
        selo="gato-normal",
        figura=foto("fernando-farmacia", [("-400", 400), ("", 880)], 880, 1100, "Fernando sorrindo no balcão, com as prateleiras da farmácia ao fundo", "(max-width: 899px) min(420px, 80vw), 420px", 'fetchpriority="high"'),
        legenda="",
        corpo=f"""
<section class="bloco bloco--creme">
  <div class="wrap dupla dupla--foto">
    <figure class="janela retrato">{foto("loja-farmacia", [("-400", 400), ("-800", 800), ("", 1400)], 1400, 1867, "Prateleiras da farmácia veterinária da Casa Caramelo", "(max-width: 899px) 88vw, 460px")}</figure>
    <div>
      <h2 class="titulo">O que tem na farmácia.</h2>
      <ul class="lista lista--rotulo">
        <li><strong>Antipulgas e carrapaticidas</strong> pra cada peso e idade</li>
        <li><strong>Vermífugos</strong> pra cães e gatos</li>
        <li><strong>Antibióticos e anti-inflamatórios</strong> com a orientação do veterinário</li>
        <li><strong>Dermatológicos</strong> pra coceira, ferida e queda de pelo</li>
        <li><strong>Suplementos e vitaminas</strong> pra filhote, idoso e recuperação</li>
        <li><strong>Pós-operatório</strong> com colar elizabetano de vários tamanhos</li>
      </ul>
    </div>
  </div>
</section>

<section class="bloco bloco--violeta">
  <div class="wrap dupla">
    <div>
      <h2 class="titulo adesivo">Remédio de gente não é remédio de bicho.</h2>
      <p class="lead">Paracetamol pode matar um gato. Ibuprofeno e diclofenaco fazem mal pra cachorro, mesmo em dose pequena. Antes de dar qualquer coisa que está na gaveta de casa, pergunte.</p>
      <p class="lead">E se ele já tomou, procure um veterinário na hora e leve a caixa do remédio.</p>
    </div>
    <div class="ficha">
      <h3 class="sub">Pra gente achar rápido</h3>
      <p>Mande no WhatsApp:</p>
      <ul class="lista">
        <li>O nome do remédio ou a foto da receita</li>
        <li>O peso do seu pet</li>
        <li>A idade, principalmente se for filhote</li>
      </ul>
      <p>Não tem receita? O <a href="/veterinario-em-mineiros/">consultório</a> fica aqui dentro.</p>
      {botao("Mandar a receita")}
    </div>
  </div>
</section>
""", horas=T_LOJA),

    dict(
        url="racao-e-acessorios", nome="Loja", cor="rosa",
        title="Ração, acessórios e entrega em Mineiros-GO | Casa Caramelo",
        desc=f"Mais de 100 opções de ração em Mineiros-GO, em saco ou a granel: {', '.join(MARCAS[:5])} e outras. Petiscos, brinquedos, caminhas e entrega em toda a cidade.",
        h1="Ração, acessórios e entrega em toda Mineiros.",
        lead="São mais de 100 opções de ração pra cães e gatos, em saco ou a granel. Peça pelo WhatsApp e a gente leva, com taxa fixa.",
        cta="Fazer um pedido", cartao="Mais de 100 rações, acessórios e entrega.",
        selo="cao-normal",
        figura=foto("loja-racoes", [("-480", 480), ("-960", 960), ("", 1400)], 1400, 1867, "Parede de rações da loja, com sacos empilhados em prateleiras laranja", "(max-width: 899px) min(420px, 80vw), 420px", 'fetchpriority="high"'),
        legenda="",
        corpo=f"""
<section class="bloco bloco--creme">
  <div class="wrap">
    <h2 class="titulo">As marcas de ração que a gente tem.</h2>
    <p class="lead">São {len(MARCAS)}, pra cães e gatos. Se a sua não estiver aqui, pergunte no WhatsApp.</p>
  </div>
  {FAIXA}
  <div class="wrap">
    <div class="trio">
      <div><h3 class="sub">Pra cada fase</h3><p>Filhote, adulto, castrado e idoso, de porte pequeno, médio ou grande.</p></div>
      <div><h3 class="sub">Pra cada caso</h3><p>Ração medicamentosa, pra quando o veterinário recomenda uma dieta específica.</p></div>
      <div><h3 class="sub">Pra cada bolso</h3><p>Da premium à super premium. A granel, você leva só a quantidade que precisa.</p></div>
    </div>
  </div>
</section>

<section class="bloco bloco--amarelo">
  <div class="wrap">
    <h2 class="titulo adesivo">E o resto da casa também.</h2>
    {MOSAICO}
    <ul class="categorias">
      <li><strong>Brinquedos e petiscos</strong>Pelúcia, corda, mordedor e galinha que grita.</li>
      <li><strong>Passeio e viagem</strong>Coleiras, guias e caixas de transporte.</li>
      <li><strong>Pra dormir e comer</strong>Caminhas, comedouros e bebedouros.</li>
      <li><strong>Higiene</strong>Shampoo, tapete higiênico e areia pra gato.</li>
      <li><strong>Aves e roedores</strong>Gaiolas, alimentos e acessórios.</li>
      <li><strong>Peixes</strong>Aquários e o que vai dentro deles.</li>
    </ul>
    <div class="entrega">
      <img class="entrega__cao" src="/assets/img/cao-satisfeito.webp" width="360" height="360" alt="" loading="lazy">
      <div>
        <h3 class="adesivo">Pediu, chegou!</h3>
        <p>Diga a marca, o tamanho do saco e o seu endereço. A gente confirma e entrega em qualquer bairro de Mineiros.</p>
      </div>
      {botao("Fazer um pedido")}
    </div>
  </div>
</section>
""", horas=T_LOJA),

    dict(
        url="causa-animal", nome="Causa animal", cor="roxo",
        title="Causa animal em Mineiros-GO: Ração Solidária e Feijocão | Casa Caramelo",
        desc="Mais de 2.700 kg de ração doados para ONGs de Mineiros-GO. Conheça a Ração Solidária, a Cãorrida, a ação com a LAF e o Feijocão, e saiba como participar.",
        h1="Mais de 2.700 kg de ração para a causa animal de Mineiros.",
        lead="É o que clientes, parceiros e ONGs já juntaram com a gente em três campanhas, desde 2024.",
        cta="Quero ajudar também", cartao="Ração Solidária, Cãorrida e Feijocão.",
        selo="cao-fofo",
        figura=foto("cao-rei", [("-480", 480), ("-760", 760), ("", 1264)], 1264, 1148, "Cachorro vira-lata caramelo usando uma coroa dourada", "(max-width: 899px) min(88vw, 460px), 540px", 'fetchpriority="high"'),
        legenda="", recorte=True,
        corpo=f"""
<section class="causa causa--pagina">
  <div class="wrap">
    <h2 class="titulo adesivo">O que já aconteceu.</h2>
    {LINHA}
    {PARCEIROS}
  </div>
</section>

<section class="bloco bloco--amarelo">
  <div class="wrap dupla">
    <div>
      <h2 class="titulo">Como você entra nessa.</h2>
      <p class="lead">Escolha o seu jeito e chama a gente no WhatsApp.</p>
      {botao("Falar com a gente", "vinho")}
    </div>
    <ul class="lista lista--rotulo">
      <li><strong>Doar ração</strong> pras ONGs que caminham com a gente</li>
      <li><strong>Adotar</strong> um aumigo das ONGs parceiras</li>
      <li><strong>Ser parceiro</strong> da próxima ação, com a sua empresa ou turma</li>
    </ul>
  </div>
</section>
""", horas=T_LOJA),
]


def pagina(p):
    url = f"{DOM}/{p['url']}/"
    atual = ' aria-current="page"'
    menu = "".join(
        f'<a href="/{q["url"]}/"{atual if q is p else ""}>{q["nome"]}</a>' for q in PAGINAS)
    outras = "".join(
        f'<a class="porta porta--{"consultorio" if q["cor"] == "violeta" else "loja"}" href="/{q["url"]}/">'
        f'<img src="/assets/img/{q["selo"]}.webp" width="360" height="360" alt="" loading="lazy">'
        f'<div><h3>{q["nome"]}</h3><p>{q["cartao"]}</p></div></a>' for q in PAGINAS if q is not p)
    migalha = json.dumps({
        "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Casa Caramelo", "item": DOM + "/"},
            {"@type": "ListItem", "position": 2, "name": p["nome"], "item": url}]}, ensure_ascii=False)
    legenda = f'<figcaption>{p["legenda"]}</figcaption>' if p["legenda"] else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<!-- gerado por paginas/gera.py: edite lá, não aqui -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{p['title']}</title>
<meta name="description" content="{p['desc']}">
<meta name="theme-color" content="{dict(violeta='#60469C', rosa='#D91F8B', roxo='#3D0066')[p['cor']]}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Casa Caramelo">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{p['title']}">
<meta property="og:description" content="{p['desc']}">
<meta property="og:image" content="{DOM}/assets/img/og-casa-caramelo.jpg">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/img/favicon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/KetchupManis.woff" as="font" type="font/woff" crossorigin>
{ESTILO}
<script type="application/ld+json">{migalha}</script>
{PIXELS}</head>
<body class="pag pag--{p['cor']}">
{NOSCRIPT}
{SIMBOLOS}
<a class="pular" href="#conteudo">Pular para o conteúdo</a>

<header class="abre" id="topo">
  <div class="wrap topo">
    <a class="marca" href="/"><img src="/assets/img/logo-casa-caramelo.svg" width="314" height="44" alt="Casa Caramelo, página inicial"></a>
    <nav class="menu" aria-label="Páginas">{menu}
      <a class="btn btn--creme menu__zap" href="{ZAP}" target="_blank" rel="noopener" aria-label="Chamar no WhatsApp"><svg class="ico" aria-hidden="true"><use href="#i-zap"/></svg><span class="rotulo">Chamar no WhatsApp</span></a>
    </nav>
  </div>
  <div class="wrap abre__grade{' abre__grade--recorte' if p.get('recorte') else ''}">
    <div class="abre__texto">
      <h1 class="titulo adesivo">{p['h1']}</h1>
      <p class="lead">{p['lead']}</p>
      {botao(p['cta'])}
    </div>
    <figure class="abre__foto"><svg class="abre__aneis" aria-hidden="true"><use href="#aneis"/></svg><div class="{'recorte' if p.get('recorte') else 'janela'}">{p['figura']}</div>{legenda}</figure>
  </div>
</header>

<main id="conteudo">
{p['corpo']}
{VISITA % p['horas']}
<section class="segue">
  <div class="wrap">
    <h2 class="titulo">Veja também.</h2>
    <div class="segue__grade">{outras}</div>
  </div>
</section>
</main>

{RODAPE}
<script>
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) document.querySelectorAll('#aneis animate').forEach(function (a) {{ a.remove(); }});
  document.getElementById('ano').textContent = new Date().getFullYear();
  (function () {{
    var barra = document.querySelector('.barra'), alvo = document.querySelector('.abre__texto .btn');
    if (!('IntersectionObserver' in window)) {{ barra.classList.add('barra--visivel'); return; }}
    new IntersectionObserver(function (es) {{ var e = es[0]; barra.classList.toggle('barra--visivel', !e.isIntersecting && e.boundingClientRect.top < 0); }}).observe(alvo);
  }})();
</script>
</body>
</html>
"""


for p in PAGINAS:
    d = PUB / p["url"]
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(pagina(p))
    print(p["url"], len(p["title"]), len(p["desc"]))
