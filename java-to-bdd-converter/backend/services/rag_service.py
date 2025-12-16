"""
RAG Service - Service 5
Handles the RAG (Retrieval-Augmented Generation) functionality.

This service manages:
1. Adding reusable functions and their BDD mappings to the vector database
2. Querying the vector database for relevant BDD patterns
3. Reverting/removing entries from the RAG database

The RAG system helps improve BDD generation accuracy by providing
context from previously mapped functions.
"""

import os
import json
import hashlib
from datetime import datetime
from flask import Blueprint, jsonify, request
from config import RAG_STORAGE_PATH

rag_bp = Blueprint('rag', __name__)

# In-memory storage for development (replace with actual vector DB in production)
# === MOCK STORAGE ===
# TODO: Replace with actual vector database (e.g., ChromaDB, Pinecone, Weaviate)
_rag_storage = {}
_rag_history = []  # For tracking additions for revert functionality


@rag_bp.route('/add', methods=['POST'])
def add_to_rag():
    """
    Add a function-BDD mapping to the RAG database.

    Request Body:
        function_name: name of the Java function
        function_body: the function implementation
        bdd_statements: list of corresponding BDD statements
        source_file: the source Java file
        metadata: additional metadata

    Returns:
        JSON object with:
        - entry_id: unique ID for the added entry (used for revert)
        - success: boolean indicating success
    """
    data = request.get_json()

    function_name = data.get('function_name')
    function_body = data.get('function_body', '')
    bdd_statements = data.get('bdd_statements', [])
    source_file = data.get('source_file', '')
    metadata = data.get('metadata', {})

    if not function_name:
        return jsonify({
            'success': False,
            'error': 'function_name is required'
        }), 400

    try:
        # Generate unique entry ID
        entry_id = _generate_entry_id(function_name, function_body)

        # Create RAG entry
        entry = {
            'entry_id': entry_id,
            'function_name': function_name,
            'function_body': function_body,
            'bdd_statements': bdd_statements,
            'source_file': source_file,
            'metadata': metadata,
            'created_at': datetime.now().isoformat(),
            'embedding': _generate_embedding(function_name, function_body)  # Mock embedding
        }

        # Store in RAG database
        _rag_storage[entry_id] = entry

        # Add to history for revert functionality
        _rag_history.append({
            'action': 'add',
            'entry_id': entry_id,
            'timestamp': datetime.now().isoformat()
        })

        # Persist to file (for development)
        _persist_rag_storage()

        return jsonify({
            'success': True,
            'entry_id': entry_id,
            'message': f'Successfully added {function_name} to RAG database'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@rag_bp.route('/revert/<entry_id>', methods=['DELETE'])
def revert_from_rag(entry_id):
    """
    Remove a previously added entry from the RAG database.

    This is the revert functionality that allows users to undo
    accidental additions to the RAG database.

    Path Parameters:
        entry_id: the unique ID of the entry to remove

    Returns:
        JSON object with success status and message
    """
    try:
        if entry_id not in _rag_storage:
            return jsonify({
                'success': False,
                'error': f'Entry {entry_id} not found in RAG database'
            }), 404

        # Get entry info before deletion for confirmation message
        entry = _rag_storage[entry_id]
        function_name = entry.get('function_name', 'Unknown')

        # Remove from storage
        del _rag_storage[entry_id]

        # Add to history
        _rag_history.append({
            'action': 'revert',
            'entry_id': entry_id,
            'function_name': function_name,
            'timestamp': datetime.now().isoformat()
        })

        # Persist changes
        _persist_rag_storage()

        return jsonify({
            'success': True,
            'message': f'Successfully reverted: {function_name} has been removed from RAG database'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@rag_bp.route('/query', methods=['POST'])
def query_rag():
    """
    Query the RAG database for relevant BDD patterns.

    Request Body:
        query: search query (function name or description)
        limit: maximum number of results to return

    Returns:
        JSON list of relevant RAG entries
    """
    data = request.get_json()
    query = data.get('query', '')
    limit = data.get('limit', 5)

    if not query:
        return jsonify({
            'success': False,
            'error': 'query is required'
        }), 400

    try:
        # Search RAG database (simple text search for development)
        # TODO: Replace with actual vector similarity search
        results = _search_rag(query, limit)

        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@rag_bp.route('/list', methods=['GET'])
def list_rag_entries():
    """
    List all entries in the RAG database.

    Returns:
        JSON list of all RAG entries
    """
    try:
        entries = list(_rag_storage.values())

        return jsonify({
            'success': True,
            'entries': entries,
            'count': len(entries)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@rag_bp.route('/history', methods=['GET'])
def get_rag_history():
    """
    Get the history of RAG additions and reversions.

    Useful for tracking changes and auditing.
    """
    try:
        return jsonify({
            'success': True,
            'history': _rag_history
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@rag_bp.route('/check-shared', methods=['POST'])
def check_if_shared():
    """
    Check if a function is commonly used and should be added to RAG.

    This endpoint uses LLM to intelligently determine if a function
    is a good candidate for the RAG database.

    Request Body:
        function_name: name of the function
        function_body: the function implementation
        context: additional context about usage

    Returns:
        JSON object with recommendation and reasoning
    """
    data = request.get_json()
    function_name = data.get('function_name', '')
    function_body = data.get('function_body', '')

    try:
        # Analyze if function is suitable for RAG
        analysis = _analyze_function_for_rag(function_name, function_body)

        return jsonify({
            'success': True,
            'is_recommended': analysis['is_recommended'],
            'confidence': analysis['confidence'],
            'reasoning': analysis['reasoning'],
            'similar_entries': analysis['similar_entries']
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def _generate_entry_id(function_name, function_body):
    """
    Generate a unique ID for a RAG entry.
    """
    content = f"{function_name}:{function_body}"
    return hashlib.md5(content.encode()).hexdigest()[:12]


def _generate_embedding(function_name, function_body):
    """
    Generate embedding vector for semantic search.

    === MOCK IMPLEMENTATION ===
    TODO: Replace with actual embedding generation using the configured
    embedding model (e.g., OpenAI's text-embedding-ada-002)
    """
    # Mock embedding - returns a simple representation
    # In production, use actual embedding model
    return [0.0] * 128  # Placeholder 128-dimensional vector


def _search_rag(query, limit):
    """
    Search the RAG database for relevant entries.

    === MOCK IMPLEMENTATION ===
    TODO: Replace with actual vector similarity search
    """
    results = []
    query_lower = query.lower()

    for entry_id, entry in _rag_storage.items():
        # Simple text-based search
        function_name = entry.get('function_name', '').lower()
        function_body = entry.get('function_body', '').lower()

        if query_lower in function_name or query_lower in function_body:
            results.append(entry)

            if len(results) >= limit:
                break

    return results


def _analyze_function_for_rag(function_name, function_body):
    """
    Analyze if a function is a good candidate for the RAG database.

    === MOCK IMPLEMENTATION ===
    TODO: Use LLM to perform intelligent analysis
    """
    # Patterns indicating reusable functions
    reusable_patterns = [
        'click', 'select', 'type', 'input', 'verify', 'wait',
        'scroll', 'hover', 'drag', 'drop', 'navigate', 'open',
        'close', 'submit', 'check', 'uncheck', 'toggle'
    ]

    is_recommended = False
    confidence = 50
    reasoning = []

    # Check for reusable patterns
    for pattern in reusable_patterns:
        if pattern in function_name.lower():
            is_recommended = True
            confidence += 20
            reasoning.append(f"Contains common UI action pattern: '{pattern}'")
            break

    # Check function body length (shorter = more likely generic)
    if len(function_body) < 500:
        confidence += 10
        reasoning.append("Function is concise, suggesting it's a focused utility")

    # Check for similar existing entries
    similar_entries = _search_rag(function_name, 3)
    if similar_entries:
        reasoning.append(f"Found {len(similar_entries)} similar functions in RAG")

    # Cap confidence at 100
    confidence = min(confidence, 100)

    if not reasoning:
        reasoning.append("No specific patterns detected - manual review recommended")

    return {
        'is_recommended': is_recommended,
        'confidence': confidence,
        'reasoning': reasoning,
        'similar_entries': similar_entries
    }


def _persist_rag_storage():
    """
    Persist RAG storage to file for development.

    === DEVELOPMENT ONLY ===
    TODO: In production, this would sync with the actual vector database
    """
    try:
        os.makedirs(RAG_STORAGE_PATH, exist_ok=True)
        storage_file = os.path.join(RAG_STORAGE_PATH, 'rag_data.json')

        # Remove embeddings before saving (they're not JSON serializable in production)
        storage_data = {}
        for entry_id, entry in _rag_storage.items():
            entry_copy = entry.copy()
            entry_copy.pop('embedding', None)
            storage_data[entry_id] = entry_copy

        with open(storage_file, 'w', encoding='utf-8') as f:
            json.dump(storage_data, f, indent=2)

    except Exception as e:
        print(f"Warning: Failed to persist RAG storage: {e}")


def _load_rag_storage():
    """
    Load RAG storage from file on startup.
    """
    global _rag_storage

    try:
        storage_file = os.path.join(RAG_STORAGE_PATH, 'rag_data.json')
        if os.path.exists(storage_file):
            with open(storage_file, 'r', encoding='utf-8') as f:
                _rag_storage = json.load(f)
    except Exception as e:
        print(f"Warning: Failed to load RAG storage: {e}")
        _rag_storage = {}


# Load storage on module initialization
_load_rag_storage()
