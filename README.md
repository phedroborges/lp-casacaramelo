# Casa Caramelo: site

Site da Casa Caramelo (pet shop e consultório veterinário em Mineiros-GO).

- `public/`: o site (index.html e assets)
- `paginas/`: gerador das páginas internas. Mudou estilo, rodapé ou texto: `python3 paginas/gera.py`
- `instagram/`: atualizador dos posts do Instagram da página inicial. O servidor roda sozinho ao subir e a cada 3 horas; as fotos de `public/instagram/` são o ponto de partida
- `Dockerfile` e `nginx.conf`: servidor nginx na porta 8080, com compressão e cache

Deploy no Easypanel: fonte GitHub, build por Dockerfile, domínio apontando para a porta 8080. Cada push na `main` publica sozinho com o Auto Deploy ligado.
