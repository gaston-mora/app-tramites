FROM node:22-alpine

WORKDIR /app

COPY package.json package-lock.json /app/
COPY apps/web/package.json /app/apps/web/package.json

RUN npm ci

COPY apps/web /app/apps/web

RUN npm run build --workspace web

ENV NODE_ENV=production

EXPOSE 3000

CMD ["npm", "run", "start", "--workspace", "web", "--", "--hostname", "0.0.0.0", "--port", "3000"]
