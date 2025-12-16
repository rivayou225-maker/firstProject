"""
Folder Service - Service 1
Handles querying Java test case folders from the example directory.

This service scans the configured example folder path and returns
all available test case folders for the user to browse.
"""

import os
from flask import Blueprint, jsonify
from config import EXAMPLE_FOLDER_PATH

folder_bp = Blueprint('folder', __name__)


@folder_bp.route('/', methods=['GET'])
def get_folders():
    """
    Get all Java test case folders from the example directory.

    Returns:
        JSON list of folder objects containing:
        - name: folder name
        - path: full path to the folder
        - file_count: number of Java files in the folder

    === PATH CONFIGURATION ===
    The folder path is configured in config.py -> EXAMPLE_FOLDER_PATH
    TODO: Update EXAMPLE_FOLDER_PATH in config.py to point to your Java project
    """
    try:
        folders = []

        # Check if the example folder path exists
        if not os.path.exists(EXAMPLE_FOLDER_PATH):
            # Return mock data if path doesn't exist (for development)
            return jsonify({
                'success': True,
                'folders': _get_mock_folders(),
                'message': 'Using mock data - configure EXAMPLE_FOLDER_PATH in config.py'
            })

        # Scan the directory for folders
        for item in os.listdir(EXAMPLE_FOLDER_PATH):
            item_path = os.path.join(EXAMPLE_FOLDER_PATH, item)
            if os.path.isdir(item_path):
                # Count Java files in the folder
                java_files = [f for f in os.listdir(item_path)
                             if f.endswith('.java')]
                folders.append({
                    'name': item,
                    'path': item_path,
                    'file_count': len(java_files)
                })

        return jsonify({
            'success': True,
            'folders': folders,
            'base_path': EXAMPLE_FOLDER_PATH
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'folders': []
        }), 500


def _get_mock_folders():
    """
    Returns mock folder data for development/testing purposes.

    === MOCK DATA ===
    This function provides sample folder data when the actual Java project
    path is not configured. Replace with actual folder scanning logic.
    """
    return [
        {
            'name': 'SaveAsReport',
            'path': '/mock/path/SaveAsReport',
            'file_count': 5
        },
        {
            'name': 'CreateReport',
            'path': '/mock/path/CreateReport',
            'file_count': 3
        },
        {
            'name': 'EditReport',
            'path': '/mock/path/EditReport',
            'file_count': 4
        },
        {
            'name': 'DeleteReport',
            'path': '/mock/path/DeleteReport',
            'file_count': 2
        },
        {
            'name': 'DataMartOperations',
            'path': '/mock/path/DataMartOperations',
            'file_count': 6
        }
    ]
