package com.test.cases.EditReport;

import com.test.base.BaseTestCase;
import com.test.utils.ReportHelper;
import com.test.constants.LocalConstants;

/**
 * Test Case: Edit/Modify Report
 * This test verifies the editing functionality of an existing report.
 */
public class Edit01ModifyReport extends BaseTestCase {

    private String existingReportName = "Existing Report";
    private String newReportName = "Modified Report";
    private ReportHelper reportHelper = new ReportHelper();

    @Override
    public void runTest() {
        try {
            // TESTSTEP1: Open existing report
            openExistingReport(LocalConstants.TestStep.TESTSTEP1, existingReportName);

            // TESTSTEP2: Modify report name
            modifyReportName(LocalConstants.TestStep.TESTSTEP2, newReportName);

            // TESTSTEP3: Save changes and verify
            saveChangesAndVerify(LocalConstants.TestStep.TESTSTEP3, newReportName);

        } catch (Exception e) {
            handleTestError(e);
        }
    }

    private void openExistingReport(LocalConstants.TestStep step, String reportName) {
        reportStep(step, "Open existing report");
        reportHelper.searchAndSelect("reportSearch", reportName);
        click(locator.confirmButton);
        waitForPageLoad();
    }

    private void modifyReportName(LocalConstants.TestStep step, String newName) {
        reportStep(step, "Modify report name");
        clearAndType(locator.reportNameField, newName);
    }

    private void saveChangesAndVerify(LocalConstants.TestStep step, String expectedName) {
        reportStep(step, "Save changes and verify");
        click(locator.confirmSaveButton);
        waitForPageLoad();
        verifyElementDisplayed(locator.saveSuccessMessage);
    }
}
