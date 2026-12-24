#!/usr/bin/env python3
"""Atualiza os posts do Instagram mostrados na página inicial.

Lê a página pública de incorporação do perfil (os 6 últimos posts), guarda as fotos
em <pasta>/ e escreve <pasta>/posts.json. Se qualquer coisa falhar, não mexe em nada:
o site continua com os últimos posts que já tinha.

Uso: atualiza.py <pasta>
"""
import json
import os
import re
import sys
import time
import urllib.request

PERFIL = "casacaramelo.myn"
MAXIMO = 10
CODIGO = re.compile(r"[A-Za-z0-9_-]{5,20}")


def baixa(url, limite=8_000_000):
    if not url.startswith("https://"):
        raise ValueError("endereço inesperado")
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=30) as r:
        return r.read(limite)


def contexto(url):
    html = baixa(url).decode("utf-8", "replace")
    achado = re.search(r'"contextJSON":("(?:[^"\\]|\\.)*")', html)
    if not achado:
        raise ValueError("o Instagram não devolveu os posts")
    return json.loads(json.loads(achado.group(1)))["context"]


def resume(midia):
    codigo = midia["shortcode"]
    if not CODIGO.fullmatch(codigo):
        raise ValueError("código de post inesperado")
    # a versão de 640 px é a única que vem sempre inteira, sem corte quadrado
    foto = min(midia["display_resources"], key=lambda r: abs(r["config_width"] - 640))
    legenda = midia["edge_media_to_caption"]["edges"]
    texto = legenda[0]["node"]["text"] if legenda else ""
    return {
        "codigo": codigo,
        "tipo": {"GraphVideo": "video", "GraphSidecar": "album"}.get(midia["__typename"], "foto"),
        "data": int(midia["taken_at_timestamp"]),
        "largura": int(foto["config_width"]),
        "altura": int(foto["config_height"]),
        "legenda": " ".join(texto.split())[:220],
    }, foto["src"]


def grava(caminho, dados):
    with open(caminho + ".novo", "wb") as f:
        f.write(dados)
    os.chmod(caminho + ".novo", 0o644)
    os.replace(caminho + ".novo", caminho)


def main(pasta):
    lista = os.path.join(pasta, "posts.json")
    try:
        with open(lista, encoding="utf-8") as f:
            guardados = json.load(f)["posts"]
    except FileNotFoundError:
        guardados = []

    midias = [g["shortcode_media"] for g in contexto(f"https://www.instagram.com/{PERFIL}/embed/")["graphql_media"]]
    if not midias:
        raise ValueError("lista de posts vazia")
    recentes = [resume(m) for m in midias]
    corte = recentes[-1][0]["data"]  # o último da lista é o mais antigo dos recentes

    posts = {}
    for p in guardados:  # post mais novo que o corte e fora da lista foi apagado no Instagram
        if p["data"] < corte:
            posts[p["codigo"]] = p
    for p, foto in recentes:
        arquivo = os.path.join(pasta, p["codigo"] + ".jpg")
        if not os.path.exists(arquivo):
            dados = baixa(foto)
            if dados[:3] != b"\xff\xd8\xff":
                raise ValueError("foto em formato inesperado")
            grava(arquivo, dados)
        posts[p["codigo"]] = p

    final = sorted(posts.values(), key=lambda p: -p["data"])[:MAXIMO]
    if final != guardados:
        grava(lista, json.dumps({"posts": final}, ensure_ascii=False, indent=1).encode())
    usados = {p["codigo"] + ".jpg" for p in final}
    for nome in os.listdir(pasta):
        caminho = os.path.join(pasta, nome)
        if nome.endswith(".jpg") and nome not in usados and time.time() - os.path.getmtime(caminho) > 86400:
            os.remove(caminho)
    print(f"instagram: {len(final)} posts, o mais novo é {final[0]['codigo']}", flush=True)


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Exception as erro:
        print(f"instagram: não atualizou ({erro})", file=sys.stderr, flush=True)
        sys.exit(1)
