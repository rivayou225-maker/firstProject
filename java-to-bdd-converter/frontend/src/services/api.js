/**
 * API Service
 *
 * Handles all API calls to the backend Flask server.
 * Backend runs on port 5000 (DO NOT CHANGE).
 *
 * === API ENDPOINTS ===
 * - GET  /api/folders         - List available test case folders
 * - GET  /api/files           - List Java files in a folder
 * - GET  /api/files/content   - Get file content
 * - POST /api/bdd/generate    - Generate BDD from Java code
 * - POST /api/analysis/function-mapping - Get detailed analysis
 * - POST /api/rag/add         - Add function to RAG
 * - DELETE /api/rag/revert/:id - Remove function from RAG
 */

import axios from 'axios'

// API Base URL configuration
// In development, Vite proxy handles /api routes to port 5000
// In production, update this to your backend URL
const API_BASE_URL = '/api'

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds timeout for LLM operations
  headers: {
    'Content-Type': 'application/json'
  }
})

// =============================================================================
// === FOLDER SERVICE (Service 1) ===
// =============================================================================

/**
 * Get all available test case folders
 *
 * @returns {Promise<{success: boolean, folders: Array, message?: string}>}
 */
export async function getFolders() {
  try {
    const response = await api.get('/folders/')
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to fetch folders')
  }
}

// =============================================================================
// === FILE SERVICE (Service 2) ===
// =============================================================================

/**
 * Get Java files in a specific folder
 *
 * @param {string} folderPath - Full path to the folder
 * @param {string} folderName - Name of the folder
 * @returns {Promise<{success: boolean, files: Array}>}
 */
export async function getFiles(folderPath, folderName) {
  try {
    const params = {}
    if (folderPath) params.folder_path = folderPath
    if (folderName) params.folder_name = folderName

    const response = await api.get('/files/', { params })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to fetch files')
  }
}

/**
 * Get content of a specific Java file
 *
 * @param {string} filePath - Full path to the file
 * @returns {Promise<{success: boolean, content: string, file_name: string}>}
 */
export async function getFileContent(filePath) {
  try {
    const response = await api.get('/files/content', {
      params: { file_path: filePath }
    })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to fetch file content')
  }
}

// =============================================================================
// === BDD GENERATOR SERVICE (Service 3) ===
// =============================================================================

/**
 * Generate BDD feature file from Java code
 *
 * @param {string} filePath - Path to the Java file
 * @param {string} content - Java source code content
 * @returns {Promise<{success: boolean, feature_content: string, analysis: Object}>}
 */
export async function generateBDD(filePath, content) {
  try {
    const response = await api.post('/bdd/generate', {
      file_path: filePath,
      content: content
    })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to generate BDD')
  }
}

/**
 * Preview BDD generation (quick preview without full analysis)
 *
 * @param {string} content - Java source code content
 * @returns {Promise<{success: boolean, preview: string}>}
 */
export async function previewBDD(content) {
  try {
    const response = await api.post('/bdd/preview', { content })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to preview BDD')
  }
}

// =============================================================================
// === ANALYSIS SERVICE (Service 4) ===
// =============================================================================

/**
 * Get detailed function mapping analysis
 *
 * @param {string} content - Java source code content
 * @param {string} filePath - Optional file path for context
 * @returns {Promise<{success: boolean, mappings: Array, confidence_summary: Object, trace: Array}>}
 */
export async function getAnalysis(content, filePath = '') {
  try {
    const response = await api.post('/analysis/function-mapping', {
      content: content,
      file_path: filePath
    })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to get analysis')
  }
}

/**
 * Get parsing trace details
 *
 * @param {string} content - Java source code content
 * @returns {Promise<{success: boolean, trace: Array}>}
 */
export async function getParsingTrace(content) {
  try {
    const response = await api.post('/analysis/trace', { content })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to get parsing trace')
  }
}

/**
 * Analyze shared/reusable functions
 *
 * @param {string} content - Java source code content
 * @returns {Promise<{success: boolean, shared_functions: Array}>}
 */
export async function analyzeSharedFunctions(content) {
  try {
    const response = await api.post('/analysis/shared-functions', { content })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to analyze shared functions')
  }
}

// =============================================================================
// === RAG SERVICE (Service 5) ===
// =============================================================================

/**
 * Add a function to the RAG database
 *
 * @param {Object} functionData - Function data to add
 * @param {string} functionData.function_name - Name of the function
 * @param {string} functionData.function_body - Function implementation
 * @param {Array} functionData.bdd_statements - Corresponding BDD statements
 * @param {string} functionData.source_file - Source file path
 * @param {Object} functionData.metadata - Additional metadata
 * @returns {Promise<{success: boolean, entry_id: string, message: string}>}
 */
export async function addToRag(functionData) {
  try {
    const response = await api.post('/rag/add', functionData)
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to add to RAG')
  }
}

/**
 * Remove a function from the RAG database (revert)
 *
 * @param {string} entryId - The entry ID to remove
 * @returns {Promise<{success: boolean, message: string}>}
 */
export async function revertFromRag(entryId) {
  try {
    const response = await api.delete(`/rag/revert/${entryId}`)
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to revert from RAG')
  }
}

/**
 * Query the RAG database for relevant functions
 *
 * @param {string} query - Search query
 * @param {number} limit - Maximum results to return
 * @returns {Promise<{success: boolean, results: Array}>}
 */
export async function queryRag(query, limit = 5) {
  try {
    const response = await api.post('/rag/query', { query, limit })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to query RAG')
  }
}

/**
 * List all entries in the RAG database
 *
 * @returns {Promise<{success: boolean, entries: Array}>}
 */
export async function listRagEntries() {
  try {
    const response = await api.get('/rag/list')
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to list RAG entries')
  }
}

/**
 * Check if a function is recommended for RAG
 *
 * @param {string} functionName - Name of the function
 * @param {string} functionBody - Function implementation
 * @returns {Promise<{success: boolean, is_recommended: boolean, confidence: number, reasoning: Array}>}
 */
export async function checkSharedFunction(functionName, functionBody) {
  try {
    const response = await api.post('/rag/check-shared', {
      function_name: functionName,
      function_body: functionBody
    })
    return response.data
  } catch (error) {
    return handleError(error, 'Failed to check shared function')
  }
}

// =============================================================================
// === UTILITY FUNCTIONS ===
// =============================================================================

/**
 * Handle API errors consistently
 *
 * @param {Error} error - The error object
 * @param {string} defaultMessage - Default error message
 * @returns {{success: boolean, error: string}}
 */
function handleError(error, defaultMessage) {
  console.error('API Error:', error)

  // Extract error message from response if available
  const message = error.response?.data?.error
    || error.response?.data?.message
    || error.message
    || defaultMessage

  return {
    success: false,
    error: message
  }
}

/**
 * Health check for the backend server
 *
 * @returns {Promise<{success: boolean, message: string}>}
 */
export async function healthCheck() {
  try {
    const response = await api.get('/health')
    return {
      success: true,
      message: response.data.message
    }
  } catch (error) {
    return {
      success: false,
      error: 'Backend server is not responding'
    }
  }
}

export default api
