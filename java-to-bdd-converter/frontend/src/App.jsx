/**
 * Main Application Component
 *
 * Layout:
 * +------------------+------------------------+------------------------+------------------+
 * |                  |                        |                        |                  |
 * |   Left Panel     |    Java Source Code    |    BDD Feature File    |  Analysis Panel  |
 * |   (Folders/      |    Panel               |    Panel               |  (Resizable)     |
 * |    Files Tabs)   |                        |                        |                  |
 * |                  |                        |                        |                  |
 * +------------------+------------------------+------------------------+------------------+
 */

import React, { useState, useCallback, useRef, useEffect } from 'react'
import NavigationPanel from './components/NavigationPanel'
import SourceCodePanel from './components/SourceCodePanel'
import BDDPanel from './components/BDDPanel'
import AnalysisPanel from './components/AnalysisPanel'
import './styles/App.css'

function App() {
  // State for selected folder and file
  const [selectedFolder, setSelectedFolder] = useState(null)
  const [selectedFile, setSelectedFile] = useState(null)

  // State for file content and BDD output
  const [javaContent, setJavaContent] = useState('')
  const [bddContent, setBddContent] = useState('')

  // State for analysis data
  const [analysisData, setAnalysisData] = useState(null)

  // Loading and error states
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)

  // Message state for user notifications
  const [message, setMessage] = useState(null)

  // Resizable panel state
  const [analysisPanelWidth, setAnalysisPanelWidth] = useState(400)
  const [isResizing, setIsResizing] = useState(false)
  const resizeRef = useRef(null)

  // Handle panel resize
  useEffect(() => {
    const handleMouseMove = (e) => {
      if (!isResizing) return
      const containerRect = document.querySelector('.main-content').getBoundingClientRect()
      const newWidth = containerRect.right - e.clientX
      // Constrain between 250px and 800px
      setAnalysisPanelWidth(Math.min(800, Math.max(250, newWidth)))
    }

    const handleMouseUp = () => {
      setIsResizing(false)
      document.body.style.cursor = 'default'
      document.body.style.userSelect = 'auto'
    }

    if (isResizing) {
      document.addEventListener('mousemove', handleMouseMove)
      document.addEventListener('mouseup', handleMouseUp)
      document.body.style.cursor = 'col-resize'
      document.body.style.userSelect = 'none'
    }

    return () => {
      document.removeEventListener('mousemove', handleMouseMove)
      document.removeEventListener('mouseup', handleMouseUp)
    }
  }, [isResizing])

  const startResize = useCallback(() => {
    setIsResizing(true)
  }, [])

  /**
   * Handle folder selection
   */
  const handleFolderSelect = useCallback((folder) => {
    setSelectedFolder(folder)
    setSelectedFile(null)
    setJavaContent('')
    setBddContent('')
    setAnalysisData(null)
    setError(null)
  }, [])

  /**
   * Handle file selection
   */
  const handleFileSelect = useCallback((file, content) => {
    setSelectedFile(file)
    setJavaContent(content)
    setBddContent('')
    setAnalysisData(null)
    setError(null)
  }, [])

  /**
   * Handle BDD generation completion
   */
  const handleBDDGenerated = useCallback((bdd, analysis) => {
    setBddContent(bdd)
    setAnalysisData(analysis)
  }, [])

  /**
   * Handle loading state changes
   */
  const handleLoadingChange = useCallback((loading) => {
    setIsLoading(loading)
  }, [])

  /**
   * Handle error
   */
  const handleError = useCallback((err) => {
    setError(err)
    setIsLoading(false)
  }, [])

  /**
   * Show message notification
   */
  const showMessage = useCallback((msg, type = 'success') => {
    setMessage({ text: msg, type })
    // Auto-hide after 3 seconds
    setTimeout(() => setMessage(null), 3000)
  }, [])

  /**
   * Handle RAG operations (add/revert)
   */
  const handleRagOperation = useCallback((operation, result) => {
    if (result.success) {
      showMessage(result.message, 'success')
    } else {
      showMessage(result.error || 'Operation failed', 'error')
    }
  }, [showMessage])

  return (
    <div className="app-container">
      {/* Header */}
      <header className="app-header">
        <h1>Java to BDD Converter</h1>
        <span className="header-subtitle">Convert Java test cases to Cucumber BDD feature files</span>
      </header>

      {/* Message Notification */}
      {message && (
        <div className={`notification ${message.type}`}>
          {message.text}
        </div>
      )}

      {/* Error Display */}
      {error && (
        <div className="error-banner">
          <span>{error}</span>
          <button onClick={() => setError(null)}>Dismiss</button>
        </div>
      )}

      {/* Main Content Area */}
      <main className="main-content" style={{ gridTemplateColumns: `250px 1fr 1fr ${analysisPanelWidth}px` }}>
        {/* Left Navigation Panel - Folders and Files */}
        <NavigationPanel
          selectedFolder={selectedFolder}
          selectedFile={selectedFile}
          onFolderSelect={handleFolderSelect}
          onFileSelect={handleFileSelect}
          onError={handleError}
        />

        {/* Java Source Code Panel */}
        <SourceCodePanel
          content={javaContent}
          fileName={selectedFile?.name || ''}
          isLoading={isLoading}
        />

        {/* BDD Feature File Panel */}
        <BDDPanel
          javaContent={javaContent}
          bddContent={bddContent}
          selectedFile={selectedFile}
          onBDDGenerated={handleBDDGenerated}
          onLoadingChange={handleLoadingChange}
          onError={handleError}
        />

        {/* Resize Handle */}
        <div
          className={`resize-handle ${isResizing ? 'resizing' : ''}`}
          onMouseDown={startResize}
          ref={resizeRef}
        />

        {/* Analysis Panel - Right Side (Resizable) */}
        <AnalysisPanel
          analysisData={analysisData}
          onRagOperation={handleRagOperation}
          isLoading={isLoading}
          width={analysisPanelWidth}
        />
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <span>Java to BDD Converter v1.0</span>
        <span>Frontend: Port 3000 | Backend: Port 5000</span>
      </footer>
    </div>
  )
}

export default App
