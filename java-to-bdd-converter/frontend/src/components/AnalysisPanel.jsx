/**
 * Analysis Panel Component
 *
 * Right-side panel showing detailed analysis of the BDD generation process.
 * Displays:
 * - Deep resolution tree for method calls
 * - Function-to-BDD mappings with atomic actions
 * - Parameter tables (Cucumber Examples format)
 * - Confidence scores
 * - Shared function detection with RAG add/revert buttons
 */

import React, { useState, useCallback } from 'react'
import { addToRag, revertFromRag } from '../services/api'
import '../styles/AnalysisPanel.css'

function AnalysisPanel({ analysisData, onRagOperation, isLoading, width }) {
  // Track which functions have been added to RAG
  const [ragEntries, setRagEntries] = useState({})

  // Track loading states for individual RAG operations
  const [ragLoading, setRagLoading] = useState({})

  // Track expanded state for resolution trees
  const [expandedSteps, setExpandedSteps] = useState({})

  /**
   * Toggle expansion of a step's resolution tree
   */
  const toggleStepExpansion = (stepId) => {
    setExpandedSteps(prev => ({
      ...prev,
      [stepId]: !prev[stepId]
    }))
  }

  /**
   * Handle Add to RAG button click
   */
  const handleAddToRag = useCallback(async (mapping) => {
    const methodName = mapping.method_name

    setRagLoading(prev => ({ ...prev, [methodName]: true }))

    try {
      const response = await addToRag({
        function_name: methodName,
        function_body: mapping.method_body || '',
        bdd_statements: mapping.bdd_statements || [],
        source_file: mapping.source_file || '',
        metadata: {
          confidence: mapping.confidence,
          step_id: mapping.step_id,
          atomic_actions: mapping.atomic_actions || []
        }
      })

      if (response.success) {
        setRagEntries(prev => ({
          ...prev,
          [methodName]: response.entry_id
        }))
        onRagOperation('add', {
          success: true,
          message: `Successfully added "${methodName}" to RAG database`
        })
      } else {
        onRagOperation('add', {
          success: false,
          error: response.error || 'Failed to add to RAG'
        })
      }
    } catch (err) {
      onRagOperation('add', {
        success: false,
        error: err.message || 'Failed to add to RAG'
      })
    } finally {
      setRagLoading(prev => ({ ...prev, [methodName]: false }))
    }
  }, [onRagOperation])

  /**
   * Handle Revert from RAG button click
   */
  const handleRevertFromRag = useCallback(async (mapping) => {
    const methodName = mapping.method_name
    const entryId = ragEntries[methodName]

    if (!entryId) {
      onRagOperation('revert', {
        success: false,
        error: 'Entry ID not found'
      })
      return
    }

    setRagLoading(prev => ({ ...prev, [methodName]: true }))

    try {
      const response = await revertFromRag(entryId)

      if (response.success) {
        setRagEntries(prev => {
          const newEntries = { ...prev }
          delete newEntries[methodName]
          return newEntries
        })
        onRagOperation('revert', {
          success: true,
          message: `Successfully reverted "${methodName}" from RAG database`
        })
      } else {
        onRagOperation('revert', {
          success: false,
          error: response.error || 'Failed to revert from RAG'
        })
      }
    } catch (err) {
      onRagOperation('revert', {
        success: false,
        error: err.message || 'Failed to revert from RAG'
      })
    } finally {
      setRagLoading(prev => ({ ...prev, [methodName]: false }))
    }
  }, [ragEntries, onRagOperation])

  /**
   * Check if a function is marked as shared/reusable
   */
  const isSharedFunction = (mapping) => {
    const sharedPatterns = ['click', 'select', 'type', 'verify', 'wait', 'scroll', 'navigate']
    const methodLower = (mapping.method_name || '').toLowerCase()
    return sharedPatterns.some(pattern => methodLower.includes(pattern))
  }

  // If no analysis data, show empty state
  if (!analysisData) {
    return (
      <div className="analysis-panel" style={{ width: width }}>
        <div className="panel-header">
          <h3>Analysis</h3>
        </div>
        <div className="analysis-content">
          <div className="empty-state">
            <div className="empty-icon">🔍</div>
            <p>Analysis will appear here</p>
            <small>Generate BDD to see detailed analysis</small>
          </div>
        </div>
      </div>
    )
  }

  const {
    mappings = [],
    confidence_summary = {},
    trace = [],
    resolution_summary = {},
    parameter_tables = []
  } = analysisData

  return (
    <div className="analysis-panel" style={{ width: width }}>
      {/* Panel Header */}
      <div className="panel-header">
        <h3>Analysis</h3>
        {confidence_summary.average && (
          <span className="confidence-badge">
            Avg: {Math.round(confidence_summary.average)}%
          </span>
        )}
      </div>

      {/* Analysis Content */}
      <div className="analysis-content">
        {isLoading ? (
          <div className="loading-overlay">
            <div className="loading-spinner"></div>
            <span>Analyzing...</span>
          </div>
        ) : (
          <>
            {/* Resolution Summary */}
            {resolution_summary && resolution_summary.total_steps > 0 && (
              <div className="analysis-section resolution-summary-section">
                <h4>Resolution Summary</h4>
                <div className="resolution-stats">
                  <div className="res-stat">
                    <span className="res-label">Total Steps</span>
                    <span className="res-value">{resolution_summary.total_steps}</span>
                  </div>
                  <div className="res-stat resolved">
                    <span className="res-label">Fully Resolved</span>
                    <span className="res-value">{resolution_summary.fully_resolved || 0}</span>
                  </div>
                  <div className="res-stat partial">
                    <span className="res-label">Partial</span>
                    <span className="res-value">{resolution_summary.partially_resolved || 0}</span>
                  </div>
                  <div className="res-stat unresolved">
                    <span className="res-label">Unresolved</span>
                    <span className="res-value">{resolution_summary.unresolved || 0}</span>
                  </div>
                </div>
              </div>
            )}

            {/* Parameter Tables (Cucumber Examples format) */}
            {parameter_tables && parameter_tables.length > 0 && (
              <div className="analysis-section parameter-tables-section">
                <h4>Parameters (Examples Table)</h4>
                {parameter_tables.map((table, tableIndex) => (
                  <div key={tableIndex} className="parameter-table-container">
                    {table.title && <div className="table-title">{table.title}</div>}
                    <table className="parameter-table">
                      <thead>
                        <tr>
                          {table.headers.map((header, hIndex) => (
                            <th key={hIndex}>{header}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {table.rows.map((row, rIndex) => (
                          <tr key={rIndex}>
                            {row.map((cell, cIndex) => (
                              <td key={cIndex}>{cell}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ))}
              </div>
            )}

            {/* Confidence Summary Section */}
            {confidence_summary.distribution && (
              <div className="analysis-section confidence-section">
                <h4>Confidence Summary</h4>
                <div className="confidence-stats">
                  <div className="stat">
                    <span className="stat-label">High (80-100%)</span>
                    <span className="stat-value high">
                      {confidence_summary.distribution['high (80-100)'] || 0}
                    </span>
                  </div>
                  <div className="stat">
                    <span className="stat-label">Medium (50-79%)</span>
                    <span className="stat-value medium">
                      {confidence_summary.distribution['medium (50-79)'] || 0}
                    </span>
                  </div>
                  <div className="stat">
                    <span className="stat-label">Low (0-49%)</span>
                    <span className="stat-value low">
                      {confidence_summary.distribution['low (0-49)'] || 0}
                    </span>
                  </div>
                </div>
              </div>
            )}

            {/* Deep Resolution Mappings Section */}
            <div className="analysis-section mappings-section">
              <h4>Method Resolution & BDD Mappings</h4>
              {mappings.length === 0 ? (
                <p className="no-data">No mappings available</p>
              ) : (
                <div className="mappings-list">
                  {mappings.map((mapping, index) => (
                    <div key={index} className="mapping-card">
                      {/* Mapping Header */}
                      <div
                        className="mapping-header clickable"
                        onClick={() => toggleStepExpansion(mapping.step_id || index)}
                      >
                        <span className="expand-icon">
                          {expandedSteps[mapping.step_id || index] ? '▼' : '▶'}
                        </span>
                        <span className="step-id">{mapping.step_id}</span>
                        <span className="method-name">{mapping.method_name}</span>
                        <span className={`confidence-indicator ${getConfidenceClass(mapping.confidence)}`}>
                          {mapping.confidence}%
                        </span>
                        {mapping.resolution_status && (
                          <span className={`resolution-badge ${mapping.resolution_status}`}>
                            {mapping.resolution_status === 'fully_resolved' ? '✓' :
                             mapping.resolution_status === 'partially_resolved' ? '◐' : '○'}
                          </span>
                        )}
                      </div>

                      {/* Expanded Content */}
                      {expandedSteps[mapping.step_id || index] && (
                        <div className="mapping-details">
                          {/* Resolution Tree */}
                          {mapping.resolution_tree && (
                            <div className="resolution-tree">
                              <div className="tree-header">Resolution Tree:</div>
                              <ResolutionTreeView tree={mapping.resolution_tree} depth={0} />
                            </div>
                          )}

                          {/* Atomic Actions */}
                          {mapping.atomic_actions && mapping.atomic_actions.length > 0 && (
                            <div className="atomic-actions-section">
                              <div className="section-label">Atomic Actions:</div>
                              <div className="atomic-actions-list">
                                {mapping.atomic_actions.map((action, aIndex) => (
                                  <span key={aIndex} className="atomic-action-tag">
                                    {action}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Parameters */}
                          {mapping.parameters && mapping.parameters.length > 0 && (
                            <div className="parameters-section">
                              <div className="section-label">Parameters:</div>
                              <div className="parameters-list">
                                {mapping.parameters.map((param, pIndex) => (
                                  <div key={pIndex} className="parameter-item">
                                    <span className="param-index">{pIndex + 1}</span>
                                    <span className="param-value">{formatParameter(param)}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* BDD Statements */}
                          <div className="bdd-statements">
                            <div className="section-label">Generated BDD:</div>
                            {(mapping.bdd_statements || []).map((stmt, stmtIndex) => (
                              <div key={stmtIndex} className="bdd-statement">
                                <span className={`step-type ${stmt.type?.toLowerCase()}`}>
                                  {stmt.type}
                                </span>
                                <span className="step-text">{stmt.statement}</span>
                              </div>
                            ))}
                          </div>

                          {/* Nested Calls */}
                          {mapping.nested_calls && mapping.nested_calls.length > 0 && (
                            <div className="nested-calls">
                              <span className="nested-label">Nested calls:</span>
                              <div className="nested-calls-list">
                                {mapping.nested_calls.map((call, callIndex) => (
                                  <span
                                    key={callIndex}
                                    className={`nested-call ${call.resolved ? 'resolved' : 'unresolved'}`}
                                    title={call.source || (call.resolved ? 'Resolved' : 'Unresolved')}
                                  >
                                    {call.prefix ? `${call.prefix}.` : ''}{call.method_name}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>
                      )}

                      {/* Collapsed BDD Preview */}
                      {!expandedSteps[mapping.step_id || index] && mapping.bdd_statements && mapping.bdd_statements.length > 0 && (
                        <div className="bdd-preview">
                          <span className={`step-type ${mapping.bdd_statements[0].type?.toLowerCase()}`}>
                            {mapping.bdd_statements[0].type}
                          </span>
                          <span className="step-text">{mapping.bdd_statements[0].statement}</span>
                          {mapping.bdd_statements.length > 1 && (
                            <span className="more-steps">+{mapping.bdd_statements.length - 1} more</span>
                          )}
                        </div>
                      )}

                      {/* RAG Actions for Shared Functions */}
                      {isSharedFunction(mapping) && (
                        <div className="rag-actions">
                          <span className="shared-indicator">
                            ⚡ Shared Function
                          </span>
                          {!ragEntries[mapping.method_name] ? (
                            <button
                              className="btn btn-rag-add"
                              onClick={() => handleAddToRag(mapping)}
                              disabled={ragLoading[mapping.method_name]}
                            >
                              {ragLoading[mapping.method_name] ? 'Adding...' : 'Add to RAG'}
                            </button>
                          ) : (
                            <button
                              className="btn btn-rag-revert"
                              onClick={() => handleRevertFromRag(mapping)}
                              disabled={ragLoading[mapping.method_name]}
                            >
                              {ragLoading[mapping.method_name] ? 'Reverting...' : 'Revert'}
                            </button>
                          )}
                        </div>
                      )}

                      {/* Source Location */}
                      <div className="source-location">
                        <span className="source-file">{mapping.source_file}</span>
                        {mapping.line_number && (
                          <span className="line-number">Line {mapping.line_number}</span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Parsing Trace Section */}
            {trace.length > 0 && (
              <div className="analysis-section trace-section">
                <h4>Parsing Trace</h4>
                <div className="trace-list">
                  {trace.map((step, index) => (
                    <div key={index} className="trace-item">
                      <span className="trace-step">{step.step}.</span>
                      <div className="trace-info">
                        <span className="trace-action">{step.action}</span>
                        <span className="trace-details">{step.details}</span>
                      </div>
                      <span className={`trace-status ${step.status}`}>
                        {step.status === 'completed' ? '✓' : '○'}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

/**
 * Resolution Tree View Component
 * Renders the hierarchical resolution tree with BDD statements and parameter values
 */
function ResolutionTreeView({ tree, depth }) {
  if (!tree) return null

  const indent = depth * 16

  // Get BDD statement for this method
  const bddAction = tree.bdd_action
  const parameters = tree.parameters || []

  // Extract parameter placeholders from BDD statement
  const parameterTable = bddAction ? extractParameterTable(bddAction, parameters) : null

  return (
    <div className="tree-node" style={{ marginLeft: `${indent}px` }}>
      <div className={`tree-item ${tree.type || ''} ${tree.resolved === false ? 'unresolved' : ''}`}>
        <div className="tree-method-row">
          {tree.prefix && <span className="tree-prefix">{tree.prefix}.</span>}
          <span className="tree-method">{tree.method_name}</span>
          {tree.type === 'atomic' && <span className="tree-badge atomic">atomic</span>}
          {tree.source && <span className="tree-source">{tree.source}</span>}
          {tree.resolved === false && tree.reason && (
            <span className="tree-reason">({tree.reason})</span>
          )}
        </div>
        {/* Show BDD statement for this method */}
        {bddAction && bddAction.statement && (
          <div className="tree-bdd-container">
            <div className="tree-bdd-statement">
              <span className={`tree-bdd-type ${bddAction.type?.toLowerCase()}`}>
                {bddAction.type}
              </span>
              <span className="tree-bdd-text">{bddAction.statement}</span>
            </div>
            {/* Show parameter values table if there are placeholders */}
            {parameterTable && parameterTable.rows.length > 0 && (
              <div className="tree-param-table">
                <table>
                  <thead>
                    <tr>
                      {parameterTable.headers.map((header, idx) => (
                        <th key={idx}>{header}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {parameterTable.rows.map((row, rowIdx) => (
                      <tr key={rowIdx}>
                        {row.map((cell, cellIdx) => (
                          <td key={cellIdx}>{cell}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
      {tree.nested_calls && tree.nested_calls.length > 0 && (
        <div className="tree-children">
          {tree.nested_calls.map((child, index) => (
            <ResolutionTreeView key={index} tree={child} depth={depth + 1} />
          ))}
        </div>
      )}
    </div>
  )
}

/**
 * Extract parameter table from BDD action
 * Finds placeholders like {value}, {element} and maps them to actual values
 */
function extractParameterTable(bddAction, parameters) {
  if (!bddAction || !bddAction.statement) return null

  const statement = bddAction.statement

  // Find all placeholders in the statement like {value}, {element}, etc.
  const placeholderRegex = /\{(\w+)\}/g
  const placeholders = []
  let match

  while ((match = placeholderRegex.exec(statement)) !== null) {
    placeholders.push(match[1])
  }

  if (placeholders.length === 0) return null

  // Also check for quoted values that might be parameters
  const quotedValues = statement.match(/"([^"]+)"/g) || []

  // Build headers from placeholders
  const headers = [...placeholders]

  // If we have actual parameters from bdd_action
  const actionParams = bddAction.parameters || parameters || []

  // Build the row with actual values
  const row = []

  for (let i = 0; i < placeholders.length; i++) {
    if (i < actionParams.length) {
      // Clean up the parameter value
      let value = actionParams[i]
      if (typeof value === 'string') {
        value = value.replace(/^["']|["']$/g, '') // Remove quotes
      }
      row.push(value)
    } else if (i < quotedValues.length) {
      // Use quoted value from statement as fallback
      row.push(quotedValues[i].replace(/"/g, ''))
    } else {
      row.push('-')
    }
  }

  return {
    headers: headers,
    rows: row.length > 0 ? [row] : []
  }
}

/**
 * Format parameter for display
 */
function formatParameter(param) {
  if (typeof param === 'string') {
    // Remove quotes from string literals
    if (param.startsWith('"') || param.startsWith("'")) {
      return param.slice(1, -1)
    }
    // Format locator references
    if (param.includes('locator.') || param.includes('locators.')) {
      const match = param.match(/locator[s]?\.(\w+)/)
      if (match) {
        return `[${match[1]}]`
      }
    }
    return param
  }
  return String(param)
}

/**
 * Get CSS class based on confidence level
 */
function getConfidenceClass(confidence) {
  if (confidence >= 80) return 'high'
  if (confidence >= 50) return 'medium'
  return 'low'
}

export default AnalysisPanel
