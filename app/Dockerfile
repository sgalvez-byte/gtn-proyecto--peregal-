# Solo para ver el sitio en local (en AWS se sirve desde S3 + CloudFront, sin contenedores).
FROM python:3.12-slim AS build
WORKDIR /app
COPY build.py .
COPY site/ site/
RUN python build.py

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
