# Java to BDD Converter

A web application that converts Java test automation code to BDD (Cucumber) feature files with intelligent analysis and RAG-powered assistance.

## Architecture Overview

```
+------------------+------------------------+------------------------+------------------+
|                  |                        |                        |                  |
|   Left Panel     |    Java Source Code    |    BDD Feature File    |  Analysis Panel  |
|   (Folders/      |    Panel               |    Panel               |                  |
|    Files Tabs)   |                        |                        |                  |
|                  |                        |                        |                  |
+------------------+------------------------+------------------------+------------------+
```

## Technology Stack

- **Frontend**: React + Vite (Port 3000)
- **Backend**: Flask (Port 5000)
- **LLM Integration**: Configurable (OpenAI, Anthropic, etc.)
- **RAG**: Vector database for storing reusable function mappings

## Project Structure

```
java-to-bdd-converter/
├── backend/
│   ├── app.py                    # Flask application entry point
│   ├── config.py                 # Configuration settings (IMPORTANT: Update paths here)
│   ├── requirements.txt          # Python dependencies
│   ├── services/
│   │   ├── folder_service.py     # Service 1: Query Java folders
│   │   ├── file_service.py       # Service 2: Query Java files
│   │   ├── bdd_generator_service.py  # Service 3: BDD generation
│   │   ├── analysis_service.py   # Service 4: Function mapping analysis
│   │   └── rag_service.py        # Service 5: RAG operations
│   ├── utils/
│   │   ├── java_parser.py        # Java code parser
│   │   └── llm_client.py         # LLM API client
│   ├── prompts/
│   │   └── bdd_prompts.py        # LLM prompts for BDD generation
│   └── rag/
│       └── vector_store/         # RAG vector database storage
├── frontend/
│   ├── src/
│   │   ├── App.jsx               # Main application component
│   │   ├── components/
│   │   │   ├── NavigationPanel.jsx    # Folders/Files navigation
│   │   │   ├── SourceCodePanel.jsx    # Java source code display
│   │   │   ├── BDDPanel.jsx           # BDD feature file display
│   │   │   └── AnalysisPanel.jsx      # Analysis and RAG panel
│   │   ├── services/
│   │   │   └── api.js            # API service for backend calls
│   │   └── styles/               # CSS styles
│   ├── package.json
│   └── vite.config.js
└── examples/                     # Example Java test cases
    └── original_auto_scripts/
        └── cds_ird_cir_ui_autotest/
            └── src/main/java/
                └── com/test/
                    ├── cases/        # Test case files
                    ├── base/         # Base test class
                    ├── utils/        # Helper utilities
                    └── constants/    # Constants and enums
```

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure paths (IMPORTANT!)
# Edit config.py and update:
# - JAVA_PROJECT_BASE_PATH: Path to your Java project
# - EXAMPLE_FOLDER_PATH: Path to test case folders
# - LLM_API_KEY: Your LLM API key
# - LLM_MODEL: Your preferred model

# Run the server
python app.py
```

The backend will start on http://localhost:5000

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will start on http://localhost:3000

## Configuration

### Important Paths to Update

Edit `backend/config.py`:

```python
# Path to your Java test project
JAVA_PROJECT_BASE_PATH = "path/to/your/java/project/src/main/java"

# Path to test case folders
EXAMPLE_FOLDER_PATH = "path/to/your/test/cases"

# LLM Configuration
LLM_API_KEY = "your-api-key"
LLM_MODEL = "gpt-4"  # or claude-3-sonnet, etc.
```

## Services

### Service 1: Folder Service (`/api/folders`)
Queries and returns available Java test case folders.

### Service 2: File Service (`/api/files`)
Returns Java files within a selected folder and their content.

### Service 3: BDD Generator Service (`/api/bdd`)
Converts Java test code to BDD feature files using LLM.

### Service 4: Analysis Service (`/api/analysis`)
Provides detailed mapping analysis between Java functions and BDD steps.

### Service 5: RAG Service (`/api/rag`)
Manages reusable function storage for improved BDD generation accuracy.

## Java Parsing Logic

The parser follows this hierarchy for finding method implementations:

1. **Current File**: First look in the current Java file
2. **Base Class**: If not found and method has no prefix, check base class
3. **Imported Class**: If method has prefix (e.g., `helper.method()`), find corresponding import
4. **Recursive Resolution**: Continue for nested method calls

### TestStep Pattern

The parser looks for methods containing `LocalConstants.TestStep.TESTSTEP1`, `TESTSTEP2`, etc. to identify test steps.

Example:
```java
createNewReportAndSetDataMartColumns(LocalConstants.TestStep.TESTSTEP1, ...);
```

## Features

- **Folder Navigation**: Browse test case folders and files
- **Source Code Display**: Syntax-highlighted Java code viewer
- **BDD Generation**: Convert Java tests to Cucumber feature files
- **Analysis View**: See function-to-BDD mapping with confidence scores
- **RAG Integration**: Store reusable functions for better generation
- **Revert Support**: Undo RAG additions if needed

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/folders/` | List folders |
| GET | `/api/files/` | List files in folder |
| GET | `/api/files/content` | Get file content |
| POST | `/api/bdd/generate` | Generate BDD |
| POST | `/api/analysis/function-mapping` | Get analysis |
| POST | `/api/rag/add` | Add to RAG |
| DELETE | `/api/rag/revert/:id` | Remove from RAG |

## Development Notes

### Mock Mode

When `LLM_API_KEY` is not configured, the application runs in mock mode with sample data for development and testing.

### Port Configuration

- Frontend: 3000 (DO NOT CHANGE)
- Backend: 5000 (DO NOT CHANGE)

### Comments and TODOs

Look for these markers in the code:
- `=== TODO ===`: Sections that need customization
- `=== MOCK DATA ===`: Placeholder data for development
- `=== PATH CONFIGURATION ===`: Paths to update
- `=== RAG CANDIDATE ===`: Functions suitable for RAG storage

## License

Internal use only.
