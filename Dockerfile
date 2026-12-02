# 8 House Manglayang — static nginx landing (8hm.fathforce.com)
# Build: podman build -f Dockerfile -t 8hm-web:latest .
#   (context = repo root, so `app/` is visible)
FROM nginx:alpine
RUN rm -rf /usr/share/nginx/html
COPY app/ /usr/share/nginx/html/
# podman/docker COPY preserves source perms; app/index.html is 600 -> nginx 403.
# Force world-readable so the static landing is reachable.
RUN chmod -R a+rX /usr/share/nginx/html
EXPOSE 80
