/**
 * Source Code Panel Component
 *
 * Displays the selected Java file's source code with syntax highlighting.
 * Shows line numbers and provides a read-only view.
 */

import React from 'react'
import '../styles/SourceCodePanel.css'

function SourceCodePanel({ content, fileName, isLoading }) {
  /**
   * Split content into lines for line numbering
   */
  const lines = content ? content.split('\n') : []

  return (
    <div className="source-code-panel">
      {/* Panel Header */}
      <div className="panel-header">
        <h3>Java Source Code</h3>
        {fileName && <span className="file-name">{fileName}</span>}
      </div>

      {/* Code Content */}
      <div className="code-container">
        {isLoading ? (
          <div className="loading-overlay">
            <div className="loading-spinner"></div>
            <span>Loading...</span>
          </div>
        ) : !content ? (
          <div className="empty-state">
            <div className="empty-icon">📄</div>
            <p>Select a Java file to view its source code</p>
            <small>Choose a folder from the left panel, then select a file</small>
          </div>
        ) : (
          <div className="code-wrapper">
            {/* Line Numbers */}
            <div className="line-numbers">
              {lines.map((_, index) => (
                <div key={index} className="line-number">
                  {index + 1}
                </div>
              ))}
            </div>

            {/* Code Content */}
            <pre className="code-content">
              <code className="language-java">
                {lines.map((line, index) => (
                  <div key={index} className="code-line">
                    {highlightJavaSyntax(line)}
                  </div>
                ))}
              </code>
            </pre>
          </div>
        )}
      </div>

      {/* Panel Footer with Stats */}
      {content && (
        <div className="panel-footer">
          <span>{lines.length} lines</span>
          <span>{content.length} characters</span>
        </div>
      )}
    </div>
  )
}

/**
 * Simple Java syntax highlighting
 * Highlights keywords, strings, comments, and annotations
 */
function highlightJavaSyntax(line) {
  if (!line) return '\u00A0' // Non-breaking space for empty lines

  // Check for single-line comment
  if (line.trim().startsWith('//')) {
    return <span className="comment">{line}</span>
  }

  // Check for multi-line comment markers
  if (line.trim().startsWith('/*') || line.trim().startsWith('*')) {
    return <span className="comment">{line}</span>
  }

  // Keywords to highlight
  const keywords = [
    'public', 'private', 'protected', 'class', 'interface', 'extends',
    'implements', 'static', 'final', 'void', 'return', 'new', 'this',
    'super', 'if', 'else', 'for', 'while', 'do', 'switch', 'case',
    'break', 'continue', 'try', 'catch', 'finally', 'throw', 'throws',
    'import', 'package', 'boolean', 'int', 'long', 'double', 'float',
    'char', 'byte', 'short', 'String', 'true', 'false', 'null',
    'abstract', 'synchronized', 'volatile', 'transient', 'native'
  ]

  // Build regex pattern for keywords
  const keywordPattern = new RegExp(`\\b(${keywords.join('|')})\\b`, 'g')

  // Patterns for different syntax elements
  const patterns = [
    { regex: /@\w+/g, className: 'annotation' },
    { regex: /"[^"]*"/g, className: 'string' },
    { regex: /'[^']*'/g, className: 'string' },
    { regex: keywordPattern, className: 'keyword' },
    { regex: /\b\d+\b/g, className: 'number' },
    { regex: /LocalConstants\s*\.\s*TestStep\s*\.\s*TESTSTEP\d+/g, className: 'teststep' }
  ]

  // Apply highlighting
  let result = line
  let segments = []
  let lastIndex = 0

  // Simple approach: just return the line with keyword spans
  // For a more sophisticated approach, consider using a proper tokenizer

  // For now, return line with basic keyword highlighting
  const parts = []
  let currentPos = 0

  // Find all matches and their positions
  const allMatches = []
  patterns.forEach(({ regex, className }) => {
    let match
    const regexCopy = new RegExp(regex.source, regex.flags)
    while ((match = regexCopy.exec(line)) !== null) {
      allMatches.push({
        start: match.index,
        end: match.index + match[0].length,
        text: match[0],
        className
      })
    }
  })

  // Sort by start position
  allMatches.sort((a, b) => a.start - b.start)

  // Remove overlapping matches (keep first one)
  const filteredMatches = []
  let lastEnd = 0
  allMatches.forEach(match => {
    if (match.start >= lastEnd) {
      filteredMatches.push(match)
      lastEnd = match.end
    }
  })

  // Build parts array
  filteredMatches.forEach(match => {
    if (match.start > currentPos) {
      parts.push(line.substring(currentPos, match.start))
    }
    parts.push(
      <span key={match.start} className={match.className}>
        {match.text}
      </span>
    )
    currentPos = match.end
  })

  // Add remaining text
  if (currentPos < line.length) {
    parts.push(line.substring(currentPos))
  }

  return parts.length > 0 ? parts : line
}

export default SourceCodePanel
