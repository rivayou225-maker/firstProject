package com.test.cases.CreateReport;

import com.test.base.BaseTestCase;
import com.test.utils.ReportHelper;
import com.test.constants.LocalConstants;

/**
 * Test Case: Create New Report
 * This test verifies the creation of a new report.
 */
public class Create01NewReport extends BaseTestCase {

    private String reportName = "Test Report";
    private String reportType = "Financial";
    private ReportHelper reportHelper = new ReportHelper();

    @Override
    public void runTest() {
        try {
            // TESTSTEP1: Navigate to create report page
            navigateToCreateReportPage(LocalConstants.TestStep.TESTSTEP1);

            // TESTSTEP2: Fill report details
            fillReportDetails(LocalConstants.TestStep.TESTSTEP2, reportName, reportType);

            // TESTSTEP3: Save and verify report created
            saveAndVerifyReport(LocalConstants.TestStep.TESTSTEP3);

        } catch (Exception e) {
            handleTestError(e);
        }
    }

    private void navigateToCreateReportPage(LocalConstants.TestStep step) {
        reportStep(step, "Navigate to create report page");
        click(locator.newReportButton);
        waitForPageLoad();
    }

    private void fillReportDetails(LocalConstants.TestStep step, String name, String type) {
        reportStep(step, "Fill report details");
        type(locator.reportNameField, name);
        reportHelper.selectDropdown("reportType", type);
    }

    private void saveAndVerifyReport(LocalConstants.TestStep step) {
        reportStep(step, "Save and verify report");
        click(locator.confirmSaveButton);
        waitForPageLoad();
        verifyElementDisplayed(locator.saveSuccessMessage);
    }
}
