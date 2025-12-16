# Java to BDD Converter - Technology Stack

## Overview

This project is a web application that converts Java test cases to BDD (Behavior-Driven Development) feature files using Cucumber syntax.

---

## Runtime Environment

| Technology | Version | Description |
|------------|---------|-------------|
| Python | 3.11.4 | Backend runtime environment |
| Node.js | 18.17.1 | Frontend runtime environment |
| npm | 10.1.0 | Node package manager |

---

## Backend Technologies

### Core Framework

| Package | Version | Description |
|---------|---------|-------------|
| Flask | >=2.3.0 | Python web framework for building REST APIs |
| Flask-CORS | >=4.0.0 | Cross-Origin Resource Sharing support |

### HTTP & API

| Package | Version | Description |
|---------|---------|-------------|
| requests | >=2.31.0 | HTTP library for LLM API calls |

### Configuration

| Package | Version | Description |
|---------|---------|-------------|
| python-dotenv | >=1.0.0 | Environment variable management |

### Development Tools

| Package | Version | Description |
|---------|---------|-------------|
| pytest | >=7.4.0 | Testing framework |
| black | >=23.0.0 | Code formatter |
| flake8 | >=6.0.0 | Code linter |

### Optional (RAG Support)

| Package | Version | Description |
|---------|---------|-------------|
| chromadb | >=0.4.0 | Local vector database (optional) |
| pinecone-client | >=2.2.0 | Cloud-based vector database (optional) |
| openai | >=1.0.0 | OpenAI API client for embeddings (optional) |

---

## Frontend Technologies

### Core Framework

| Package | Version | Description |
|---------|---------|-------------|
| React | ^18.2.0 | JavaScript library for building user interfaces |
| React DOM | ^18.2.0 | React package for DOM rendering |

### Build Tool

| Package | Version | Description |
|---------|---------|-------------|
| Vite | ^4.4.5 | Next generation frontend build tool |
| @vitejs/plugin-react | ^4.0.3 | Vite plugin for React |

### HTTP Client

| Package | Version | Description |
|---------|---------|-------------|
| Axios | ^1.6.0 | Promise-based HTTP client |

### Code Highlighting

| Package | Version | Description |
|---------|---------|-------------|
| PrismJS | ^1.29.0 | Syntax highlighting library |
| react-syntax-highlighter | ^15.5.0 | React component for syntax highlighting |

### Development Tools

| Package | Version | Description |
|---------|---------|-------------|
| ESLint | ^8.45.0 | JavaScript linter |
| eslint-plugin-react | ^7.32.2 | React-specific linting rules |
| eslint-plugin-react-hooks | ^4.6.0 | React Hooks linting rules |
| eslint-plugin-react-refresh | ^0.4.3 | React Refresh linting rules |

### TypeScript Support

| Package | Version | Description |
|---------|---------|-------------|
| @types/react | ^18.2.15 | TypeScript definitions for React |
| @types/react-dom | ^18.2.7 | TypeScript definitions for React DOM |

---

## Project Architecture

```
java-to-bdd-converter/
├── backend/                    # Python Flask Backend
│   ├── app.py                 # Application entry point
│   ├── config.py              # Configuration settings
│   ├── services/              # Business logic layer
│   │   └── bdd_generator_service.py
│   ├── utils/                 # Utility classes
│   │   ├── java_parser.py     # Java code parser
│   │   └── llm_client.py      # LLM API client
│   ├── prompts/               # LLM prompt templates
│   └── rag/                   # RAG vector storage
│
├── frontend/                   # React Frontend
│   ├── src/
│   │   ├── App.jsx            # Main application component
│   │   ├── components/        # React components
│   │   ├── services/          # API service layer
│   │   └── styles/            # CSS styles
│   ├── package.json
│   └── vite.config.js
│
├── newexamples/               # Java test case examples
│   └── src/test/java/...
│
├── start.bat                  # Windows startup script
├── stop.bat                   # Windows stop script
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/bdd/generate` | Generate BDD feature file from Java test case |
| POST | `/api/bdd/preview` | Preview BDD generation without saving |
| GET | `/api/files/list` | List available Java test files |

---

## Ports Configuration

| Service | Port | Description |
|---------|------|-------------|
| Backend | 5000 | Flask REST API server |
| Frontend | 3000 | Vite development server |

---

## Key Features

1. **Java Code Parsing**: Deep resolution of Java test cases with multi-level inheritance support
2. **Atomic Action Detection**: Identifies UI actions (click, type, select, etc.) for BDD mapping
3. **Parameter Resolution**: Tracks parameter values through method call chains
4. **BDD Generation**: Converts parsed Java code to Cucumber feature files
5. **Parameter Tables**: Generates Cucumber Examples tables with parameter names and values

---

## Development Commands

### Backend

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run development server
python app.py
```

### Frontend

```bash
# Install dependencies
cd frontend
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Lint code
npm run lint
```

---

*Document generated on: December 2024*
