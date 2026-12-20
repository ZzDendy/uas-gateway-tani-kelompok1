FROM nginx:1.27-alpine

COPY web/ /usr/share/nginx/html/
COPY conf/nginx-container.conf /etc/nginx/conf.d/default.conf
COPY conf/htpasswd /etc/nginx/htpasswd

EXPOSE 80
