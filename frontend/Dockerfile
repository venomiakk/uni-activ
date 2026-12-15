# Development (docker-compose `frontend` service): Vite dev server with hot reload.
FROM node:24-alpine AS dev
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev"]

# Production build: type-check + static bundle.
FROM dev AS build
RUN npm run build

# Production: Nginx serves the SPA and proxies /api to the backend (one origin, no CORS).
FROM nginx:1.29-alpine AS prod
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
