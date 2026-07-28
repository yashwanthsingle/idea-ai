# idear AI (Dataset-to-Project AI Platform)

`idear AI` is a premium AI-powered platform designed for developers, students, and researchers to discover Kaggle datasets and transform them into detailed project structures, ML execution roadmaps, interactive charts, copyable resume descriptions, research paper ideas, and patent opportunities.

---

## Technical Stack

- **Frontend**: React, TypeScript, Tailwind CSS v4, Lucide Icons, and Recharts.
- **Backend**: Node.js, Express, TypeScript, and Prisma ORM.
- **Database**: SQLite (local cache) with a direct layout compatible with PostgreSQL for production.
- **Dataset Source**: Kaggle Dataset API.
- **AI Analysis Engine**: Mistral AI API (`mistral-small-latest` with structured JSON output formats).

---

## Directory Structure

```
idear-ai/
├── backend/
│   ├── src/
│   │   ├── controllers/      # Route request handlers (Search, History, Blueprints)
│   │   ├── services/         # API Clients for Kaggle and Mistral AI
│   │   ├── prisma/           # Prisma schema, migrations, and local SQLite DB
│   │   └── index.ts          # Express entry point
│   ├── .env                  # Port, DB, and API credential configs
│   ├── tsconfig.json         # TypeScript compiler configurations
│   └── package.json
├── frontend/
│   ├── src/
│   │   ├── App.tsx           # Main dashboard workspace & interactive tabs
│   │   ├── index.css         # Tailwind v4 configuration, font setups, and CSS variables
│   │   └── main.tsx
│   ├── vite.config.ts        # Vite + Tailwind compiler configs
│   └── package.json
└── README.md                 # Running & setup instructions
```

---

## Installation & Running Guide

### Prerequisite
Ensure you have **Node.js (v18+)** and **npm** installed on your machine.

---

### Step 1: Add Credentials (Optional)
Edit the `.env` file at `backend/.env` to configure your API keys:
- **Kaggle Username & Key**: From your Kaggle Account settings page -> Create New API Token.
- **Mistral API Key**: From the Mistral console dashboard.
- *Note: If these keys are left empty, the application automatically runs in a high-fidelity **Mock Mode** allowing you to test full search and generation functionalities instantly without setup.*

---

### Step 2: Install and Run from the Root Directory

1. Open your terminal in the root `idear-ai` directory:
   ```bash
   cd C:/Users/yashwanth/.gemini/antigravity/scratch/idear-ai
   ```

2. Install all dependencies across the project (backend, frontend, and concurrently orchestrator):
   ```bash
   npm run install:all
   ```

3. Run both the backend API and frontend dashboard concurrently:
   ```bash
   npm run dev
   ```

Open **[http://localhost:5173](http://localhost:5173)** in your browser to start using **idear AI**!

---

## Architectural Features

1. **Prisma Caching Layer**: Generated project blueprints are automatically saved to your SQLite database. The next time you (or anyone) clicks to inspect a dataset, it retrieves the cached blueprint immediately, ensuring zero-latency loads and saving API costs.
2. **Tailwind CSS v4 CSS-First Configuration**: Global theme definitions, dark mode configurations, and custom utility classes (such as `.glass-card` and `.loading-shimmer`) are defined elegantly in `index.css` via the new `@theme` directive, avoiding config file overhead.
3. **Structured JSON Output**: System instructs Mistral AI to output valid, structured JSON containing mock chart coordinates, code pipelines, and markdown blueprints.
