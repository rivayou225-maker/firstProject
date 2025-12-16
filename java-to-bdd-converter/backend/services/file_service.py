"""
File Service - Service 2
Handles querying Java test case files within a selected folder.

This service returns the list of Java files in a specified folder
and can also retrieve the source code content of a specific file.
"""

import os
from flask import Blueprint, jsonify, request
from config import EXAMPLE_FOLDER_PATH

file_bp = Blueprint('file', __name__)


@file_bp.route('/', methods=['GET'])
def get_files():
    """
    Get all Java files from a specified folder.

    Query Parameters:
        folder_path: The path to the folder to scan
        folder_name: The name of the folder (used with EXAMPLE_FOLDER_PATH)

    Returns:
        JSON list of file objects containing:
        - name: file name
        - path: full path to the file
        - size: file size in bytes
    """
    folder_path = request.args.get('folder_path')
    folder_name = request.args.get('folder_name')

    try:
        # Determine the actual path to scan
        if folder_path and os.path.exists(folder_path):
            target_path = folder_path
        elif folder_name:
            target_path = os.path.join(EXAMPLE_FOLDER_PATH, folder_name)
        else:
            return jsonify({
                'success': False,
                'error': 'folder_path or folder_name is required',
                'files': []
            }), 400

        # Check if path exists
        if not os.path.exists(target_path):
            # Return mock data if path doesn't exist
            return jsonify({
                'success': True,
                'files': _get_mock_files(folder_name),
                'message': 'Using mock data - folder not found'
            })

        # Scan for Java files
        files = []
        for item in os.listdir(target_path):
            if item.endswith('.java'):
                item_path = os.path.join(target_path, item)
                files.append({
                    'name': item,
                    'path': item_path,
                    'size': os.path.getsize(item_path)
                })

        return jsonify({
            'success': True,
            'files': files,
            'folder_path': target_path
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'files': []
        }), 500


@file_bp.route('/content', methods=['GET'])
def get_file_content():
    """
    Get the source code content of a specific Java file.

    Query Parameters:
        file_path: The full path to the Java file

    Returns:
        JSON object containing:
        - content: the source code content
        - file_name: name of the file
        - line_count: number of lines in the file
    """
    file_path = request.args.get('file_path')

    if not file_path:
        return jsonify({
            'success': False,
            'error': 'file_path is required'
        }), 400

    try:
        # Check if file exists
        if not os.path.exists(file_path):
            # Return mock content if file doesn't exist
            return jsonify({
                'success': True,
                'content': _get_mock_file_content(os.path.basename(file_path)),
                'file_name': os.path.basename(file_path),
                'line_count': 100,
                'message': 'Using mock data - file not found'
            })

        # Read file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        return jsonify({
            'success': True,
            'content': content,
            'file_name': os.path.basename(file_path),
            'line_count': len(content.split('\n'))
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def _get_mock_files(folder_name):
    """
    Returns mock file data for development/testing purposes.

    === MOCK DATA ===
    This function provides sample file data when the actual folder
    is not accessible. Replace with actual file scanning logic.
    """
    mock_files = {
        'SaveAsReport': [
            {'name': 'SaveAs01SaveAsOneReport.java', 'path': '/mock/path/SaveAs01SaveAsOneReport.java', 'size': 5000},
            {'name': 'SaveAs02SaveAsMultipleReports.java', 'path': '/mock/path/SaveAs02SaveAsMultipleReports.java', 'size': 6000},
            {'name': 'SaveAs03VerifyExistingReport.java', 'path': '/mock/path/SaveAs03VerifyExistingReport.java', 'size': 4500},
        ],
        'CreateReport': [
            {'name': 'Create01NewReport.java', 'path': '/mock/path/Create01NewReport.java', 'size': 4000},
            {'name': 'Create02ReportWithSections.java', 'path': '/mock/path/Create02ReportWithSections.java', 'size': 5500},
        ],
        'default': [
            {'name': 'TestCase01.java', 'path': '/mock/path/TestCase01.java', 'size': 3000},
            {'name': 'TestCase02.java', 'path': '/mock/path/TestCase02.java', 'size': 3500},
        ]
    }
    return mock_files.get(folder_name, mock_files['default'])


def _get_mock_file_content(file_name):
    """
    Returns mock Java file content for development/testing purposes.

    === MOCK DATA ===
    This provides sample Java test case content to demonstrate
    the structure expected by the BDD generator.
    """
    return '''package com.test.cases.saveas;

import com.test.base.BaseTestCase;
import com.test.utils.ReportHelper;
import com.test.constants.LocalConstants;

/**
 * Test Case: Save As One Report
 * This test verifies the Save As functionality for a single report.
 */
public class SaveAs01SaveAsOneReport extends BaseTestCase {

    private String reportStyle = "Standard";
    private String reportType = "Financial";
    private String approver = "John Doe";
    private String sectionName = "Section A";
    private String model = "Default Model";
    private String dataMart = "DataMart1";
    private String existingExternalIDValue = "EXT001";

    @Override
    public void runTest() {
        try {
            // TESTSTEP1: Create new report and set data mart columns
            createNewReportAndSetDataMartColumns(
                LocalConstants.TestStep.TESTSTEP1,
                reportStyle,
                reportType,
                approver,
                sectionName,
                model,
                dataMart
            );

            // TESTSTEP2: Add more sections and verify Save As popup
            addMoreSectionsAndSetDataMartColumnsVerifySaveAsPopupDisplay(
                LocalConstants.TestStep.TESTSTEP2
            );

            // TESTSTEP3: Verify existing report name change
            VerifyExistingReportNameChangeSettingThenVerifyChange(
                LocalConstants.TestStep.TESTSTEP3
            );

            // TESTSTEP4: Input existing external ID and verify banner
            inputExistingExternalIDAndVerifyBanner(
                LocalConstants.TestStep.TESTSTEP4,
                existingExternalIDValue,
                "external"
            );

            // TESTSTEP5: Verify save as report
            verifySaveAsReport(
                LocalConstants.TestStep.TESTSTEP5,
                sectionName
            );

        } catch (Exception e) {
            handleTestError(e);
        }
    }

    /**
     * Creates a new report and sets the data mart columns
     */
    private void createNewReportAndSetDataMartColumns(
        LocalConstants.TestStep step,
        String style,
        String type,
        String approver,
        String section,
        String model,
        String dataMart
    ) {
        reportStep(step, "Create new report and set data mart columns");

        // Click on New Report button
        clickNewReportButton();

        // Select report style from dropdown
        reportHelper.selectDropdown("reportStyle", style);

        // Select report type
        reportHelper.selectDropdown("reportType", type);

        // Set approver
        setApprover(approver);

        // Add section
        addSection(section);

        // Set data mart columns
        setDataMartColumns(dataMart, model);
    }

    /**
     * Clicks the New Report button
     */
    private void clickNewReportButton() {
        click(locator.newReportButton);
        waitForPageLoad();
    }

    /**
     * Sets the approver for the report
     */
    private void setApprover(String approver) {
        reportHelper.searchAndSelect("approverField", approver);
    }

    /**
     * Adds a section to the report
     */
    private void addSection(String sectionName) {
        click(locator.addSectionButton);
        type(locator.sectionNameInput, sectionName);
        click(locator.confirmButton);
    }

    /**
     * Sets the data mart columns configuration
     */
    private void setDataMartColumns(String dataMart, String model) {
        reportHelper.selectDropdown("dataMartSelector", dataMart);
        reportHelper.selectDropdown("modelSelector", model);
        click(locator.applyColumnsButton);
    }
}
'''
