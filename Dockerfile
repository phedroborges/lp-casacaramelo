# Site da Casa Caramelo: página estática servida pelo nginx (sem root, porta 8080)
FROM nginxinc/nginx-unprivileged:stable-alpine
# python: só para o atualizador dos posts do Instagram (instagram/atualiza.py)
USER root
RUN apk add --no-cache python3
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY public/ /usr/share/nginx/html/
COPY --chown=nginx:nginx public/instagram/ /usr/share/nginx/html/instagram/
RUN chown nginx:nginx /usr/share/nginx/html/instagram
COPY catalogo/ /usr/share/nginx/catalogo/
COPY instagram/atualiza.py /opt/instagram/atualiza.py
COPY instagram/50-instagram.sh /docker-entrypoint.d/50-instagram.sh
USER nginx
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -q --spider http://127.0.0.1:8080/ || exit 1
