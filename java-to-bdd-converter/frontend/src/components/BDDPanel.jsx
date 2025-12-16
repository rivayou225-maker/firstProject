/**
 * BDD Panel Component
 *
 * Displays the generated BDD feature file content.
 * Includes:
 * - Generate BDD button to trigger conversion
 * - Show Analysis button to display detailed mapping
 * - Syntax highlighted Gherkin/Cucumber feature file display
 */

import React, { useState, useCallback } from 'react'
import { generateBDD, getAnalysis } from '../services/api'
import '../styles/BDDPanel.css'

function BDDPanel({
  javaContent,
  bddContent,
  selectedFile,
  onBDDGenerated,
  onLoadingChange,
  onError
}) {
  // Local state for analysis loading
  const [isGenerating, setIsGenerating] = useState(false)
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  /**
   * Handle Generate BDD button click
   */
  const handleGenerateBDD = useCallback(async () => {
    if (!javaContent || !selectedFile) {
      onError('Please select a Java file first')
      return
    }

    setIsGenerating(true)
    onLoadingChange(true)

    try {
      const response = await generateBDD(selectedFile.path, javaContent)

      if (response.success) {
        onBDDGenerated(response.feature_content, response.analysis)
      } else {
        onError(response.error || 'Failed to generate BDD')
      }
    } catch (err) {
      onError(err.message || 'Failed to generate BDD')
    } finally {
      setIsGenerating(false)
      onLoadingChange(false)
    }
  }, [javaContent, selectedFile, onBDDGenerated, onLoadingChange, onError])

  /**
   * Handle Show Analysis button click
   */
  const handleShowAnalysis = useCallback(async () => {
    if (!javaContent) {
      onError('Please select a Java file first')
      return
    }

    setIsAnalyzing(true)
    onLoadingChange(true)

    try {
      const response = await getAnalysis(javaContent, selectedFile?.path)

      if (response.success) {
        // Update analysis in parent (this will show in AnalysisPanel)
        onBDDGenerated(bddContent, {
          mappings: response.mappings,
          confidence_summary: response.confidence_summary,
          trace: response.trace
        })
      } else {
        onError(response.error || 'Failed to get analysis')
      }
    } catch (err) {
      onError(err.message || 'Failed to get analysis')
    } finally {
      setIsAnalyzing(false)
      onLoadingChange(false)
    }
  }, [javaContent, selectedFile, bddContent, onBDDGenerated, onLoadingChange, onError])

  /**
   * Split BDD content into lines for display
   */
  const lines = bddContent ? bddContent.split('\n') : []

  return (
    <div className="bdd-panel">
      {/* Panel Header with Action Buttons */}
      <div className="panel-header">
        <h3>BDD Feature File</h3>
        <div className="action-buttons">
          <button
            className="btn btn-primary"
            onClick={handleGenerateBDD}
            disabled={!javaContent || isGenerating}
          >
            {isGenerating ? 'Generating...' : 'Generate BDD'}
          </button>
          <button
            className="btn btn-secondary"
            onClick={handleShowAnalysis}
            disabled={!javaContent || isAnalyzing}
          >
            {isAnalyzing ? 'Analyzing...' : 'Show Analysis'}
          </button>
        </div>
      </div>

      {/* BDD Content Display */}
      <div className="bdd-container">
        {isGenerating ? (
          <div className="loading-overlay">
            <div className="loading-spinner"></div>
            <span>Generating BDD feature file...</span>
            <small>Analyzing Java code and creating Cucumber steps</small>
          </div>
        ) : !bddContent ? (
          <div className="empty-state">
            <div className="empty-icon">🥒</div>
            <p>BDD feature file will appear here</p>
            <small>Click "Generate BDD" to convert the Java test case</small>
          </div>
        ) : (
          <div className="bdd-wrapper">
            {/* Line Numbers */}
            <div className="line-numbers">
              {lines.map((_, index) => (
                <div key={index} className="line-number">
                  {index + 1}
                </div>
              ))}
            </div>

            {/* BDD Content */}
            <pre className="bdd-content">
              <code className="language-gherkin">
                {lines.map((line, index) => (
                  <div key={index} className="bdd-line">
                    {highlightGherkinSyntax(line)}
                  </div>
                ))}
              </code>
            </pre>
          </div>
        )}
      </div>

      {/* Panel Footer with Stats */}
      {bddContent && (
        <div className="panel-footer">
          <span>{lines.length} lines</span>
          <span>{countScenarios(bddContent)} scenario(s)</span>
          <span>{countSteps(bddContent)} step(s)</span>
        </div>
      )}
    </div>
  )
}

/**
 * Simple Gherkin/Cucumber syntax highlighting
 */
function highlightGherkinSyntax(line) {
  if (!line) return '\u00A0' // Non-breaking space for empty lines

  const trimmedLine = line.trim()

  // Check for comments
  if (trimmedLine.startsWith('#')) {
    return <span className="gherkin-comment">{line}</span>
  }

  // Check for tags
  if (trimmedLine.startsWith('@')) {
    return <span className="gherkin-tag">{line}</span>
  }

  // Keywords to highlight
  const keywords = [
    'Feature:', 'Background:', 'Scenario:', 'Scenario Outline:',
    'Given', 'When', 'Then', 'And', 'But', 'Examples:'
  ]

  // Check if line starts with a keyword
  for (const keyword of keywords) {
    if (trimmedLine.startsWith(keyword)) {
      const keywordIndex = line.indexOf(keyword)
      const before = line.substring(0, keywordIndex)
      const after = line.substring(keywordIndex + keyword.length)

      return (
        <>
          {before}
          <span className="gherkin-keyword">{keyword}</span>
          <span className="gherkin-text">{after}</span>
        </>
      )
    }
  }

  // Check for quoted strings
  if (line.includes('"')) {
    return highlightQuotedStrings(line)
  }

  // Check for table rows
  if (trimmedLine.startsWith('|')) {
    return <span className="gherkin-table">{line}</span>
  }

  return line
}

/**
 * Highlight quoted strings in a line
 */
function highlightQuotedStrings(line) {
  const parts = []
  let currentPos = 0
  let inQuote = false
  let quoteStart = 0

  for (let i = 0; i < line.length; i++) {
    if (line[i] === '"') {
      if (!inQuote) {
        // Start of quote - add text before
        if (i > currentPos) {
          parts.push(line.substring(currentPos, i))
        }
        quoteStart = i
        inQuote = true
      } else {
        // End of quote
        parts.push(
          <span key={i} className="gherkin-string">
            {line.substring(quoteStart, i + 1)}
          </span>
        )
        currentPos = i + 1
        inQuote = false
      }
    }
  }

  // Add remaining text
  if (currentPos < line.length) {
    parts.push(line.substring(currentPos))
  }

  return parts
}

/**
 * Count scenarios in BDD content
 */
function countScenarios(content) {
  const matches = content.match(/Scenario:|Scenario Outline:/g)
  return matches ? matches.length : 0
}

/**
 * Count steps in BDD content
 */
function countSteps(content) {
  const matches = content.match(/^\s*(Given|When|Then|And|But)\s/gm)
  return matches ? matches.length : 0
}

export default BDDPanel
