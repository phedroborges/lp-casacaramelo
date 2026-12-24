#!/bin/sh
# Busca os posts novos do Instagram quando o site sobe e depois a cada 3 horas, sem segurar o nginx
(
  while :; do
    python3 /opt/instagram/atualiza.py /usr/share/nginx/html/instagram
    sleep 10800
  done
) &
