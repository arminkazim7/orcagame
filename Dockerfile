# Build the browser game into one self-contained HTML file.
FROM node:20-alpine AS build
WORKDIR /app

COPY src/package.json ./src/package.json
RUN npm --prefix src install --no-audit --no-fund

COPY src ./src
COPY demo ./demo
RUN npm --prefix src run build

# Serve the generated game with a small HTTP server.
FROM nginx:alpine
COPY --from=build /app/dist/orca-adventure.html /usr/share/nginx/html/index.html
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 8080
