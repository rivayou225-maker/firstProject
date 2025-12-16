/**
 * Navigation Panel Component
 *
 * Left sidebar with two tabs:
 * 1. Folders - Lists available Java test case folders
 * 2. Files - Lists Java files in the selected folder
 */

import React, { useState, useEffect, useCallback } from 'react'
import { getFolders, getFiles, getFileContent } from '../services/api'
import '../styles/NavigationPanel.css'

function NavigationPanel({
  selectedFolder,
  selectedFile,
  onFolderSelect,
  onFileSelect,
  onError
}) {
  // Active tab state: 'folders' or 'files'
  const [activeTab, setActiveTab] = useState('folders')

  // Data states
  const [folders, setFolders] = useState([])
  const [files, setFiles] = useState([])

  // Loading states
  const [loadingFolders, setLoadingFolders] = useState(false)
  const [loadingFiles, setLoadingFiles] = useState(false)

  /**
   * Fetch folders on component mount
   */
  useEffect(() => {
    fetchFolders()
  }, [])

  /**
   * Fetch files when folder is selected
   */
  useEffect(() => {
    if (selectedFolder) {
      fetchFiles(selectedFolder)
      // Automatically switch to Files tab when folder is selected
      setActiveTab('files')
    }
  }, [selectedFolder])

  /**
   * Fetch available folders from API
   */
  const fetchFolders = async () => {
    setLoadingFolders(true)
    try {
      const response = await getFolders()
      if (response.success) {
        setFolders(response.folders)
      } else {
        onError(response.error || 'Failed to load folders')
      }
    } catch (err) {
      onError(err.message || 'Failed to load folders')
    } finally {
      setLoadingFolders(false)
    }
  }

  /**
   * Fetch files for selected folder
   */
  const fetchFiles = async (folder) => {
    setLoadingFiles(true)
    try {
      const response = await getFiles(folder.path, folder.name)
      if (response.success) {
        setFiles(response.files)
      } else {
        onError(response.error || 'Failed to load files')
      }
    } catch (err) {
      onError(err.message || 'Failed to load files')
    } finally {
      setLoadingFiles(false)
    }
  }

  /**
   * Handle folder click
   */
  const handleFolderClick = useCallback((folder) => {
    onFolderSelect(folder)
  }, [onFolderSelect])

  /**
   * Handle file click - fetch content and notify parent
   */
  const handleFileClick = useCallback(async (file) => {
    try {
      const response = await getFileContent(file.path)
      if (response.success) {
        onFileSelect(file, response.content)
      } else {
        onError(response.error || 'Failed to load file content')
      }
    } catch (err) {
      onError(err.message || 'Failed to load file content')
    }
  }, [onFileSelect, onError])

  /**
   * Handle tab switch
   */
  const handleTabClick = (tab) => {
    setActiveTab(tab)
  }

  return (
    <div className="navigation-panel">
      {/* Tab Headers */}
      <div className="tab-headers">
        <button
          className={`tab-header ${activeTab === 'folders' ? 'active' : ''}`}
          onClick={() => handleTabClick('folders')}
        >
          Folders
        </button>
        <button
          className={`tab-header ${activeTab === 'files' ? 'active' : ''}`}
          onClick={() => handleTabClick('files')}
          disabled={!selectedFolder}
        >
          Files
        </button>
      </div>

      {/* Tab Content */}
      <div className="tab-content">
        {/* Folders Tab */}
        {activeTab === 'folders' && (
          <div className="folders-list">
            {loadingFolders ? (
              <div className="loading">Loading folders...</div>
            ) : folders.length === 0 ? (
              <div className="empty-state">
                <p>No folders found</p>
                <small>Configure EXAMPLE_FOLDER_PATH in config.py</small>
              </div>
            ) : (
              folders.map((folder, index) => (
                <div
                  key={index}
                  className={`folder-item ${selectedFolder?.name === folder.name ? 'selected' : ''}`}
                  onClick={() => handleFolderClick(folder)}
                >
                  <span className="folder-icon">📁</span>
                  <div className="folder-info">
                    <span className="folder-name">{folder.name}</span>
                    <span className="folder-count">{folder.file_count} files</span>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {/* Files Tab */}
        {activeTab === 'files' && (
          <div className="files-list">
            {!selectedFolder ? (
              <div className="empty-state">
                <p>Select a folder first</p>
              </div>
            ) : loadingFiles ? (
              <div className="loading">Loading files...</div>
            ) : files.length === 0 ? (
              <div className="empty-state">
                <p>No Java files in this folder</p>
              </div>
            ) : (
              files.map((file, index) => (
                <div
                  key={index}
                  className={`file-item ${selectedFile?.name === file.name ? 'selected' : ''}`}
                  onClick={() => handleFileClick(file)}
                >
                  <span className="file-icon">☕</span>
                  <div className="file-info">
                    <span className="file-name">{file.name}</span>
                    <span className="file-size">{formatFileSize(file.size)}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>

      {/* Selected Info Footer */}
      <div className="selection-info">
        {selectedFolder && (
          <div className="selected-folder">
            <small>Folder: {selectedFolder.name}</small>
          </div>
        )}
        {selectedFile && (
          <div className="selected-file">
            <small>File: {selectedFile.name}</small>
          </div>
        )}
      </div>
    </div>
  )
}

/**
 * Format file size to human-readable format
 */
function formatFileSize(bytes) {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i]
}

export default NavigationPanel
