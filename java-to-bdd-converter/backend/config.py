"""
Configuration Settings for the Application

=== IMPORTANT: PATHS TO REPLACE ===
The following paths need to be updated based on your actual project structure:
1. JAVA_PROJECT_BASE_PATH - The root path to your Java test project
2. EXAMPLE_FOLDER_PATH - The path where example Java test cases are stored
3. LLM_API_KEY - Your LLM API key (e.g., OpenAI, Anthropic, etc.)
4. LLM_MODEL - The model to use for BDD generation
"""

import os

# =============================================================================
# === PATH CONFIGURATION (REPLACE THESE WITH YOUR ACTUAL PATHS) ===
# =============================================================================

# Get the project root directory (parent of backend folder)
_BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_BACKEND_DIR)

# Base path for the Java project containing test cases
# TODO: Replace this with your actual Java project path
# This should point to the source root directory where package paths start
JAVA_PROJECT_BASE_PATH = os.path.join(
    _PROJECT_ROOT,
    "examples",
    "original_auto_scripts",
    "cds_ird_cir_ui_autotest"
)

# Path to the example folder containing test case folders
# TODO: Replace this with your actual test cases folder path
EXAMPLE_FOLDER_PATH = os.path.join(
    _PROJECT_ROOT,
    "examples",
    "original_auto_scripts",
    "cds_ird_cir_ui_autotest",
    "cases"
    # "newexamples",
    # "src",
    # "test",
    # "java",
    # "com",
    # "anhtester",
    # "projects",
    # "google"
)

# =============================================================================
# === LLM CONFIGURATION (REPLACE WITH YOUR API SETTINGS) ===
# =============================================================================

# TODO: Replace with your actual LLM API key
# You can also set this as an environment variable: export LLM_API_KEY=your_key
LLM_API_KEY = os.environ.get('LLM_API_KEY', 'your-api-key-here')

# TODO: Replace with your preferred model
# Options: 'gpt-4', 'gpt-3.5-turbo', 'claude-3-opus', 'claude-3-sonnet', etc.
LLM_MODEL = os.environ.get('LLM_MODEL', 'gpt-4')

# LLM API Base URL (for OpenAI-compatible APIs)
# TODO: Replace if using a different API endpoint
LLM_API_BASE_URL = os.environ.get('LLM_API_BASE_URL', 'https://api.openai.com/v1')

# =============================================================================
# === RAG CONFIGURATION ===
# =============================================================================

# Path to store the vector database for RAG
RAG_STORAGE_PATH = os.path.join(
    os.path.dirname(__file__),
    "rag",
    "vector_store"
)

# Embedding model for RAG
EMBEDDING_MODEL = os.environ.get('EMBEDDING_MODEL', 'text-embedding-ada-002')

# =============================================================================
# === SERVER CONFIGURATION (DO NOT CHANGE) ===
# =============================================================================

# Backend port (DO NOT CHANGE - must be 5000)
BACKEND_PORT = 5000

# Frontend port (DO NOT CHANGE - must be 3000)
FRONTEND_PORT = 3000

# =============================================================================
# === FILE PATTERNS ===
# =============================================================================

# Pattern to identify Java test files
JAVA_TEST_FILE_PATTERN = "*.java"

# Pattern to identify test step constants
TEST_STEP_PATTERN = r"LocalConstants\s*\.\s*TestStep\s*\.\s*TESTSTEP\d+"
