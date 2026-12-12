# Casa Caramelo: site

Página única da Casa Caramelo (pet shop e consultório veterinário em Mineiros-GO).

- `public/`: o site (index.html e assets)
- `Dockerfile` e `nginx.conf`: servidor nginx na porta 8080, com compressão e cache

Deploy no Easypanel: fonte GitHub, build por Dockerfile, domínio apontando para a porta 8080. Cada push na `main` publica sozinho com o Auto Deploy ligado.
