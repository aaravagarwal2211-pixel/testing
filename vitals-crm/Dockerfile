FROM node:24-slim
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY server.js ./
COPY src ./src
COPY public ./public
ENV NODE_ENV=production DB_PATH=/data/vitals.db PORT=3000
RUN mkdir /data && chown node /data
USER node
EXPOSE 3000
CMD ["node", "server.js"]
