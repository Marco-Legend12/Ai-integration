FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package.json .
COPY package-lock.json .

# Install dependencies
RUN npm install

# Copy application code
COPY . .

# Build the application
RUN npm run build

# Serve the application
EXPOSE 3000
CMD ["npm", "start"]