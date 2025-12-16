package com.test.cases;

import com.test.base.BaseTestCase;
import com.test.utils.ReportHelper;
import com.test.constants.LocalConstants;

/**
 * Test Case: Save As One Report
 * This test verifies the Save As functionality for a single report.
 *
 * Test Steps:
 * 1. Create new report and set data mart columns
 * 2. Add more sections and verify Save As popup display
 * 3. Verify existing report name change setting
 * 4. Input existing external ID and verify banner
 * 5. Verify save as report functionality
 */
public class SaveAs01SaveAsOneReport extends BaseTestCase {

    // Test data configuration
    // === TODO: Update these values based on your test environment ===
    private String reportStyle = "Standard";
    private String reportType = "Financial";
    private String approver = "John Doe";
    private String sectionName = "Section A";
    private String model = "Default Model";
    private String dataMart = "DataMart1";
    private String existingExternalIDValue = "EXT001";
    private String externalType = "external";

    // Helper instance for report operations
    private ReportHelper reportHelper = new ReportHelper();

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

            // TESTSTEP2: Add more sections and verify Save As popup display
            addMoreSectionsAndSetDataMartColumnsVerifySaveAsPopupDisplay(
                LocalConstants.TestStep.TESTSTEP2
            );

            // TESTSTEP3: Verify existing report name change setting then verify change
            VerifyExistingReportNameChangeSettingThenVerifyChange(
                LocalConstants.TestStep.TESTSTEP3
            );

            // TESTSTEP4: Input existing external ID and verify banner
            inputExistingExternalIDAndVerifyBanner(
                LocalConstants.TestStep.TESTSTEP4,
                existingExternalIDValue,
                externalType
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
     * TESTSTEP1: Creates a new report and sets the data mart columns
     *
     * Actions:
     * - Click New Report button
     * - Select report style from dropdown
     * - Select report type from dropdown
     * - Set approver
     * - Add section
     * - Configure data mart columns
     */
    private void createNewReportAndSetDataMartColumns(
        LocalConstants.TestStep step,
        String style,
        String type,
        String approverName,
        String section,
        String modelName,
        String dataMartName
    ) {
        reportStep(step, "Create new report and set data mart columns");

        // Click on New Report button
        clickNewReportButton();

        // Select report style from dropdown
        reportHelper.selectDropdown("reportStyle", style);

        // Select report type
        reportHelper.selectDropdown("reportType", type);

        // Set approver
        setApprover(approverName);

        // Add section
        addSection(section);

        // Set data mart columns
        setDataMartColumns(dataMartName, modelName);

        // Verify report created successfully
        verifyReportCreated();
    }

    /**
     * TESTSTEP2: Add more sections and verify Save As popup display
     */
    private void addMoreSectionsAndSetDataMartColumnsVerifySaveAsPopupDisplay(
        LocalConstants.TestStep step
    ) {
        reportStep(step, "Add more sections and verify Save As popup");

        // Add additional section
        addSection("Section B");

        // Configure additional data mart columns
        setDataMartColumns(dataMart, model);

        // Click Save As button
        clickSaveAsButton();

        // Verify Save As popup is displayed
        verifySaveAsPopupDisplayed();
    }

    /**
     * TESTSTEP3: Verify existing report name change and verify the change
     */
    private void VerifyExistingReportNameChangeSettingThenVerifyChange(
        LocalConstants.TestStep step
    ) {
        reportStep(step, "Verify report name change setting");

        // Get current report name
        String currentName = getCurrentReportName();

        // Modify report name
        String newName = currentName + "_Modified";
        modifyReportName(newName);

        // Verify name change
        verifyReportNameChanged(newName);
    }

    /**
     * TESTSTEP4: Input existing external ID and verify banner display
     */
    private void inputExistingExternalIDAndVerifyBanner(
        LocalConstants.TestStep step,
        String externalID,
        String idType
    ) {
        reportStep(step, "Input existing external ID and verify banner");

        // Input external ID
        inputExternalID(externalID);

        // Select external ID type
        reportHelper.selectDropdown("externalIDType", idType);

        // Verify warning banner is displayed
        verifyExternalIDBanner(externalID);
    }

    /**
     * TESTSTEP5: Verify save as report functionality
     */
    private void verifySaveAsReport(
        LocalConstants.TestStep step,
        String section
    ) {
        reportStep(step, "Verify save as report");

        // Click confirm save
        clickConfirmSave();

        // Verify report saved successfully
        verifyReportSaved();

        // Verify section exists in saved report
        verifySectionInReport(section);
    }

    // =========================================================================
    // Helper Methods - These interact with UI elements
    // =========================================================================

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
    private void setApprover(String approverName) {
        reportHelper.searchAndSelect("approverField", approverName);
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
    private void setDataMartColumns(String dataMartName, String modelName) {
        reportHelper.selectDropdown("dataMartSelector", dataMartName);
        reportHelper.selectDropdown("modelSelector", modelName);
        click(locator.applyColumnsButton);
    }

    /**
     * Clicks the Save As button
     */
    private void clickSaveAsButton() {
        click(locator.saveAsButton);
        waitForPageLoad();
    }

    /**
     * Gets the current report name
     */
    private String getCurrentReportName() {
        return getText(locator.reportNameField);
    }

    /**
     * Modifies the report name
     */
    private void modifyReportName(String newName) {
        clearAndType(locator.reportNameField, newName);
    }

    /**
     * Inputs the external ID
     */
    private void inputExternalID(String externalID) {
        type(locator.externalIDField, externalID);
    }

    /**
     * Clicks the confirm save button
     */
    private void clickConfirmSave() {
        click(locator.confirmSaveButton);
        waitForPageLoad();
    }

    // =========================================================================
    // Verification Methods
    // =========================================================================

    private void verifyReportCreated() {
        verifyElementDisplayed(locator.reportCreatedMessage);
    }

    private void verifySaveAsPopupDisplayed() {
        verifyElementDisplayed(locator.saveAsPopup);
    }

    private void verifyReportNameChanged(String expectedName) {
        String actualName = getText(locator.reportNameField);
        assertEqual(expectedName, actualName, "Report name should be updated");
    }

    private void verifyExternalIDBanner(String externalID) {
        verifyElementDisplayed(locator.externalIDBanner);
        verifyTextContains(locator.externalIDBanner, externalID);
    }

    private void verifyReportSaved() {
        verifyElementDisplayed(locator.saveSuccessMessage);
    }

    private void verifySectionInReport(String sectionName) {
        verifyElementDisplayed(locator.sectionElement(sectionName));
    }
}
