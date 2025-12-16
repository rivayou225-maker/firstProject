package com.test.base;

import com.test.constants.LocalConstants;
import com.test.constants.Locators;
import com.test.utils.ReportHelper;
import com.test.utils.DataMartHelper;
import com.test.utils.NavigationHelper;

/**
 * BaseTestCase - Level 1 Base Class (Direct parent of test cases)
 *
 * This class extends CoreTestBase and provides business-specific operations
 * for the report management application.
 *
 * Inheritance Chain:
 * AbstractBaseTest -> CoreTestBase -> BaseTestCase -> Actual Test
 *
 * === FRAMEWORK STRUCTURE ===
 * All test cases should extend this class and implement the runTest() method.
 * Test steps should use LocalConstants.TestStep.TESTSTEP1, TESTSTEP2, etc.
 */
public abstract class BaseTestCase extends CoreTestBase {

    // Locator helper - provides element locators
    protected Locators locator = new Locators();

    // Report helper for report-specific operations
    protected ReportHelper reportHelper;

    // DataMart helper for data mart operations
    protected DataMartHelper dataMartHelper;

    // Navigation helper
    protected NavigationHelper navigationHelper;

    /**
     * Initialize all helpers
     */
    @Override
    protected void initializeTest() {
        super.initializeTest();
        reportHelper = new ReportHelper(this);
        dataMartHelper = new DataMartHelper(this);
        navigationHelper = new NavigationHelper(this);
    }

    // =========================================================================
    // REPORT-SPECIFIC OPERATIONS
    // These are business-level operations built on CoreTestBase methods
    // =========================================================================

    /**
     * Create a new report with the given parameters
     *
     * @param reportName The name of the report
     * @param reportStyle The style (Standard, Detailed, etc.)
     * @param reportType The type (Financial, Operational, etc.)
     */
    protected void createNewReport(String reportName, String reportStyle, String reportType) {
        // Click New Report button
        clickButtonAndWait(locator.newReportButton);

        // Fill in report name
        fillFormField(locator.reportNameField, reportName);

        // Select report style from dropdown
        selectFromDropdown(locator.reportStyleDropdown, reportStyle);

        // Select report type from dropdown
        selectFromDropdown(locator.reportTypeDropdown, reportType);

        logAction("CREATE_REPORT", reportName + " [" + reportStyle + ", " + reportType + "]");
    }

    /**
     * Set the approver for a report using search and select
     *
     * @param approverName The approver's name
     */
    protected void setReportApprover(String approverName) {
        // Use the searchable dropdown for approver
        searchAndSelectFromDropdown(
            locator.approverDropdown,
            approverName,
            "//div[@class='approver-option' and contains(text(),'" + approverName + "')]"
        );

        logAction("SET_APPROVER", approverName);
    }

    /**
     * Add a section to the report
     *
     * @param sectionName The section name
     */
    protected void addReportSection(String sectionName) {
        // Click Add Section button
        click(locator.addSectionButton);

        // Wait for section dialog
        waitForModalToAppear(locator.addSectionModal);

        // Enter section name
        fillFormField(locator.sectionNameInput, sectionName);

        // Confirm
        clickModalButton(locator.addSectionModal, "Confirm");

        // Wait for modal to close
        waitForModalToClose(locator.addSectionModal);

        logAction("ADD_SECTION", sectionName);
    }

    /**
     * Configure data mart columns for the report
     *
     * @param dataMartName The data mart name
     * @param modelName The model name
     */
    protected void configureDataMartColumns(String dataMartName, String modelName) {
        // Select data mart from dropdown
        dataMartHelper.selectDataMart(dataMartName);

        // Select model from dropdown
        dataMartHelper.selectModel(modelName);

        // Apply the column configuration
        clickButtonAndWait(locator.applyColumnsButton);

        logAction("CONFIGURE_DATAMART", dataMartName + " / " + modelName);
    }

    /**
     * Open the Save As dialog
     */
    protected void openSaveAsDialog() {
        clickButtonAndWait(locator.saveAsButton);
        waitForModalToAppear(locator.saveAsModal);
        logAction("OPEN_SAVE_AS_DIALOG", "");
    }

    /**
     * Save the report
     */
    protected void saveReport() {
        clickButtonAndWait(locator.saveButton);

        // Wait for success message
        waitForElementVisible(locator.saveSuccessMessage);

        logAction("SAVE_REPORT", "");
    }

    /**
     * Save report with Save As
     *
     * @param newReportName The new report name
     */
    protected void saveReportAs(String newReportName) {
        // Open Save As dialog
        openSaveAsDialog();

        // Enter new report name
        fillFormField(locator.saveAsReportNameField, newReportName);

        // Click Save button in dialog
        clickModalButton(locator.saveAsModal, "Save");

        // Wait for success
        waitForModalToClose(locator.saveAsModal);
        waitForElementVisible(locator.saveSuccessMessage);

        logAction("SAVE_REPORT_AS", newReportName);
    }

    /**
     * Set external ID for the report
     *
     * @param externalId The external ID value
     * @param idType The ID type
     */
    protected void setExternalId(String externalId, String idType) {
        // Enter external ID
        fillFormField(locator.externalIdField, externalId);

        // Select ID type
        selectFromDropdown(locator.externalIdTypeDropdown, idType);

        logAction("SET_EXTERNAL_ID", externalId + " [" + idType + "]");
    }

    // =========================================================================
    // VERIFICATION METHODS
    // =========================================================================

    /**
     * Verify report was created successfully
     */
    protected void verifyReportCreated() {
        verifyElementDisplayed(locator.reportCreatedMessage);
        logAction("VERIFY", "Report created successfully");
    }

    /**
     * Verify Save As popup is displayed
     */
    protected void verifySaveAsPopupDisplayed() {
        verifyElementDisplayed(locator.saveAsModal);
        logAction("VERIFY", "Save As popup is displayed");
    }

    /**
     * Verify report name
     *
     * @param expectedName The expected report name
     */
    protected void verifyReportName(String expectedName) {
        String actualName = getText(locator.reportNameField);
        assertEqual(expectedName, actualName, "Report name verification");
        logAction("VERIFY", "Report name is: " + expectedName);
    }

    /**
     * Verify external ID banner is displayed
     *
     * @param externalId The external ID
     */
    protected void verifyExternalIdBanner(String externalId) {
        verifyElementDisplayed(locator.externalIdBanner);
        verifyTextContains(locator.externalIdBanner, externalId);
        logAction("VERIFY", "External ID banner displayed for: " + externalId);
    }

    /**
     * Verify report saved successfully
     */
    protected void verifyReportSaved() {
        verifyElementDisplayed(locator.saveSuccessMessage);
        logAction("VERIFY", "Report saved successfully");
    }

    /**
     * Verify section exists in report
     *
     * @param sectionName The section name
     */
    protected void verifySectionExists(String sectionName) {
        String sectionLocator = locator.getSectionLocator(sectionName);
        verifyElementDisplayed(sectionLocator);
        logAction("VERIFY", "Section exists: " + sectionName);
    }

    /**
     * Verify element is displayed
     *
     * @param locatorString The element locator
     */
    protected void verifyElementDisplayed(String locatorString) {
        if (!isElementDisplayed(locatorString)) {
            throw new AssertionError("Element not displayed: " + locatorString);
        }
    }

    /**
     * Verify text contains expected value
     *
     * @param locatorString The element locator
     * @param expectedText The expected text
     */
    protected void verifyTextContains(String locatorString, String expectedText) {
        String actualText = getText(locatorString);
        if (!actualText.contains(expectedText)) {
            throw new AssertionError("Text does not contain expected value. Expected: " + expectedText + ", Actual: " + actualText);
        }
    }

    /**
     * Assert two values are equal
     */
    protected void assertEqual(Object expected, Object actual, String message) {
        if (!expected.equals(actual)) {
            throw new AssertionError(message + " - Expected: " + expected + ", Actual: " + actual);
        }
    }
}
