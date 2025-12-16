package com.test.utils;

import com.test.base.CoreTestBase;
import com.test.constants.Locators;

/**
 * ReportHelper - Helper class for report-related operations
 *
 * Provides utility methods for report operations.
 * These are common actions that can be reused across multiple test cases.
 *
 * === SHARED FUNCTIONS ===
 * Methods in this class are good candidates for RAG storage as they are:
 * 1. Generic and reusable
 * 2. Not tied to specific test data
 * 3. Represent common UI patterns
 */
public class ReportHelper {

    private CoreTestBase testBase;
    private Locators locators;

    /**
     * Constructor with CoreTestBase reference
     */
    public ReportHelper(CoreTestBase testBase) {
        this.testBase = testBase;
        this.locators = new Locators();
    }

    /**
     * Default constructor for standalone usage
     */
    public ReportHelper() {
        this.locators = new Locators();
    }

    /**
     * Select a value from a dropdown
     *
     * @param dropdownId The dropdown element identifier
     * @param value The value to select
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: When the user selects "{value}" from the "{dropdownId}" dropdown
     *
     * Actions:
     * 1. Click on dropdown to open it
     * 2. Wait for options to appear
     * 3. Click on the option with matching text
     */
    public void selectDropdown(String dropdownId, String value) {
        // Build the dropdown locator
        String dropdownLocator = "//select[@id='" + dropdownId + "']";

        // Click to open dropdown
        testBase.click(dropdownLocator);

        // Wait for options to be visible
        testBase.waitForPageLoad();

        // Select the value using the select element
        testBase.selectByVisibleText(dropdownLocator, value);
    }

    /**
     * Search and select from an autocomplete field
     *
     * @param fieldId The autocomplete field identifier
     * @param searchText The text to search for
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: When the user searches for "{searchText}" and selects it from "{fieldId}"
     *
     * Actions:
     * 1. Click on the search field to activate it
     * 2. Type the search text
     * 3. Wait for autocomplete suggestions to appear
     * 4. Click on the matching suggestion
     */
    public void searchAndSelect(String fieldId, String searchText) {
        // Build the field locator
        String fieldLocator = "//input[@id='" + fieldId + "']";

        // Click to activate the field
        testBase.click(fieldLocator);

        // Type the search text
        testBase.clearAndType(fieldLocator, searchText);

        // Wait for suggestions
        testBase.waitForPageLoad();

        // Click on the first matching suggestion
        String suggestionLocator = "//div[@class='suggestion-item' and contains(text(),'" + searchText + "')]";
        testBase.click(suggestionLocator);
    }

    /**
     * Clear and type in a field
     *
     * @param fieldId The field identifier
     * @param text The text to type
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: When the user enters "{text}" in the "{fieldId}" field
     */
    public void clearAndType(String fieldId, String text) {
        String fieldLocator = "//input[@id='" + fieldId + "']";
        testBase.clearAndType(fieldLocator, text);
    }

    /**
     * Click a button by its text
     *
     * @param buttonText The button text
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: When the user clicks the "{buttonText}" button
     */
    public void clickButtonByText(String buttonText) {
        String buttonLocator = "//button[contains(text(),'" + buttonText + "')]";
        testBase.click(buttonLocator);
        testBase.waitForPageLoad();
    }

    /**
     * Verify element is visible
     *
     * @param elementId The element identifier
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: Then the "{elementId}" should be visible
     */
    public void verifyElementVisible(String elementId) {
        String locator = "//*[@id='" + elementId + "']";
        if (!testBase.isElementDisplayed(locator)) {
            throw new AssertionError("Element not visible: " + elementId);
        }
    }

    /**
     * Verify field value
     *
     * @param fieldId The field identifier
     * @param expectedValue The expected value
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: Then the "{fieldId}" field should contain "{expectedValue}"
     */
    public void verifyFieldValue(String fieldId, String expectedValue) {
        String fieldLocator = "//input[@id='" + fieldId + "']";
        String actualValue = testBase.getAttribute(fieldLocator, "value");
        if (!expectedValue.equals(actualValue)) {
            throw new AssertionError("Field value mismatch. Expected: " + expectedValue + ", Actual: " + actualValue);
        }
    }

    /**
     * Verify dropdown selected value
     *
     * @param dropdownId The dropdown identifier
     * @param expectedValue The expected selected value
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: Then the "{dropdownId}" dropdown should have "{expectedValue}" selected
     */
    public void verifyDropdownValue(String dropdownId, String expectedValue) {
        String dropdownLocator = "//select[@id='" + dropdownId + "']";
        String selectedOption = testBase.getText(dropdownLocator + "/option[@selected]");
        if (!expectedValue.equals(selectedOption)) {
            throw new AssertionError("Dropdown value mismatch. Expected: " + expectedValue + ", Actual: " + selectedOption);
        }
    }

    /**
     * Wait for loading indicator to disappear
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: And the user waits for the page to finish loading
     */
    public void waitForLoadingComplete() {
        String loadingIndicator = "//div[@class='loading-spinner']";
        testBase.waitForElementToDisappear(loadingIndicator);
    }

    /**
     * Upload a file
     *
     * @param uploadFieldId The file upload field identifier
     * @param filePath Path to the file to upload
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: When the user uploads a file "{filePath}" to the "{uploadFieldId}" field
     */
    public void uploadFile(String uploadFieldId, String filePath) {
        String uploadLocator = "//input[@type='file' and @id='" + uploadFieldId + "']";
        testBase.type(uploadLocator, filePath);
    }

    /**
     * Select multiple values from a multi-select dropdown
     *
     * @param dropdownId The multi-select dropdown identifier
     * @param values Array of values to select
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: When the user selects multiple values from the "{dropdownId}" dropdown
     */
    public void selectMultiple(String dropdownId, String[] values) {
        String dropdownLocator = "//select[@id='" + dropdownId + "']";

        // Click to open
        testBase.click(dropdownLocator);

        // Select each value
        for (String value : values) {
            String optionLocator = dropdownLocator + "//option[text()='" + value + "']";
            testBase.click(optionLocator);
        }
    }

    /**
     * Expand a collapsible section
     *
     * @param sectionName The section name
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: When the user expands the "{sectionName}" section
     */
    public void expandSection(String sectionName) {
        String sectionHeader = "//div[@class='section-header' and contains(text(),'" + sectionName + "')]";
        String expandedClass = testBase.getAttribute(sectionHeader, "class");

        if (!expandedClass.contains("expanded")) {
            testBase.click(sectionHeader);
            testBase.waitForPageLoad();
        }
    }

    /**
     * Collapse a collapsible section
     *
     * @param sectionName The section name
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: When the user collapses the "{sectionName}" section
     */
    public void collapseSection(String sectionName) {
        String sectionHeader = "//div[@class='section-header' and contains(text(),'" + sectionName + "')]";
        String expandedClass = testBase.getAttribute(sectionHeader, "class");

        if (expandedClass.contains("expanded")) {
            testBase.click(sectionHeader);
            testBase.waitForPageLoad();
        }
    }

    /**
     * Navigate to a specific page
     *
     * @param pageName The page to navigate to
     *
     * === RAG CANDIDATE ===
     * BDD Mapping: Given the user navigates to the "{pageName}" page
     */
    public void navigateToPage(String pageName) {
        String navLink = "//a[@data-page='" + pageName + "']";
        testBase.click(navLink);
        testBase.waitForPageLoad();
    }
}
