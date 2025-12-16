package com.test.base;

import com.test.utils.UIComponentHelper;
import com.test.utils.ValidationHelper;
import com.test.constants.LocalConstants;
import com.test.constants.Locators;

/**
 * CoreTestBase - Level 2 Base Class
 *
 * This class extends AbstractBaseTest and provides composite UI operations
 * that combine multiple atomic actions. It also introduces helper utilities.
 *
 * Inheritance Chain:
 * AbstractBaseTest -> CoreTestBase -> BaseTestCase -> Actual Test
 */
public abstract class CoreTestBase extends AbstractBaseTest {

    // UI Component helper for complex UI operations
    protected UIComponentHelper uiHelper;

    // Validation helper for assertions
    protected ValidationHelper validationHelper;

    // Locators reference
    protected Locators locators;

    @Override
    protected void initializeTest() {
        super.initializeTest();
        uiHelper = new UIComponentHelper(this);
        validationHelper = new ValidationHelper(this);
        locators = new Locators();
    }

    // =========================================================================
    // COMPOSITE UI OPERATIONS - Built on atomic actions
    // =========================================================================

    /**
     * Select value from a standard dropdown component
     * Combines: click dropdown -> wait for options -> click option
     *
     * @param dropdownLocator The dropdown element locator
     * @param optionValue The value to select
     */
    protected void selectFromDropdown(String dropdownLocator, String optionValue) {
        // Click to open dropdown
        click(dropdownLocator);
        waitForPageLoad();

        // Build option locator and click
        String optionLocator = dropdownLocator + "//option[text()='" + optionValue + "']";
        click(optionLocator);

        logAction("SELECT_DROPDOWN", dropdownLocator + " -> " + optionValue);
    }

    /**
     * Select value from a searchable dropdown/autocomplete
     * Combines: click -> type search text -> wait -> select from results
     *
     * @param dropdownLocator The dropdown/input locator
     * @param searchText The text to search
     * @param resultItemLocator The locator for result item (optional)
     */
    protected void searchAndSelectFromDropdown(String dropdownLocator, String searchText, String resultItemLocator) {
        // Click to activate the dropdown
        click(dropdownLocator);

        // Type the search text
        type(dropdownLocator + "//input", searchText);

        // Wait for search results
        waitForPageLoad();

        // Click on the matching result
        if (resultItemLocator != null && !resultItemLocator.isEmpty()) {
            click(resultItemLocator);
        } else {
            // Default: click first matching result
            String defaultResultLocator = "//div[contains(@class,'dropdown-item') and contains(text(),'" + searchText + "')]";
            click(defaultResultLocator);
        }

        logAction("SEARCH_SELECT_DROPDOWN", dropdownLocator + " -> search: " + searchText);
    }

    /**
     * Fill a form field with validation
     * Combines: clear -> type -> verify value
     *
     * @param fieldLocator The input field locator
     * @param value The value to enter
     */
    protected void fillFormField(String fieldLocator, String value) {
        clearAndType(fieldLocator, value);

        // Verify the value was entered correctly
        String actualValue = getAttribute(fieldLocator, "value");
        if (!value.equals(actualValue)) {
            logAction("WARNING", "Field value mismatch: expected " + value + ", got " + actualValue);
        }

        logAction("FILL_FIELD", fieldLocator + " = " + value);
    }

    /**
     * Click a button and wait for result
     * Combines: scroll to button -> click -> wait for page load
     *
     * @param buttonLocator The button locator
     */
    protected void clickButtonAndWait(String buttonLocator) {
        scrollToElement(buttonLocator);
        click(buttonLocator);
        waitForPageLoad();

        logAction("CLICK_BUTTON_WAIT", buttonLocator);
    }

    /**
     * Submit a form
     * Combines: find submit button -> click -> wait -> handle any alerts
     *
     * @param formLocator The form locator
     */
    protected void submitForm(String formLocator) {
        String submitButtonLocator = formLocator + "//button[@type='submit']";
        clickButtonAndWait(submitButtonLocator);

        logAction("SUBMIT_FORM", formLocator);
    }

    /**
     * Check a checkbox if not already checked
     *
     * @param checkboxLocator The checkbox locator
     */
    protected void checkCheckbox(String checkboxLocator) {
        if (!isElementSelected(checkboxLocator)) {
            click(checkboxLocator);
        }
        logAction("CHECK_CHECKBOX", checkboxLocator);
    }

    /**
     * Uncheck a checkbox if currently checked
     *
     * @param checkboxLocator The checkbox locator
     */
    protected void uncheckCheckbox(String checkboxLocator) {
        if (isElementSelected(checkboxLocator)) {
            click(checkboxLocator);
        }
        logAction("UNCHECK_CHECKBOX", checkboxLocator);
    }

    /**
     * Check if an element is selected (checkbox/radio)
     *
     * @param locator The element locator
     * @return true if selected
     */
    protected boolean isElementSelected(String locator) {
        return driver.isSelected(locator);
    }

    /**
     * Navigate to a URL
     *
     * @param url The URL to navigate to
     */
    protected void navigateTo(String url) {
        driver.navigateTo(url);
        waitForPageLoad();
        logAction("NAVIGATE", url);
    }

    /**
     * Refresh the current page
     */
    protected void refreshPage() {
        driver.refresh();
        waitForPageLoad();
        logAction("REFRESH_PAGE", "");
    }

    // =========================================================================
    // TABLE OPERATIONS
    // =========================================================================

    /**
     * Click on a cell in a table
     *
     * @param tableLocator The table locator
     * @param rowIndex The row index (1-based)
     * @param columnIndex The column index (1-based)
     */
    protected void clickTableCell(String tableLocator, int rowIndex, int columnIndex) {
        String cellLocator = tableLocator + "//tr[" + rowIndex + "]//td[" + columnIndex + "]";
        click(cellLocator);
        logAction("CLICK_TABLE_CELL", tableLocator + " [" + rowIndex + "," + columnIndex + "]");
    }

    /**
     * Get text from a table cell
     *
     * @param tableLocator The table locator
     * @param rowIndex The row index (1-based)
     * @param columnIndex The column index (1-based)
     * @return The cell text
     */
    protected String getTableCellText(String tableLocator, int rowIndex, int columnIndex) {
        String cellLocator = tableLocator + "//tr[" + rowIndex + "]//td[" + columnIndex + "]";
        return getText(cellLocator);
    }

    /**
     * Find row in table by cell content
     *
     * @param tableLocator The table locator
     * @param searchText The text to search for
     * @return The row index (1-based), or -1 if not found
     */
    protected int findTableRowByText(String tableLocator, String searchText) {
        // Implementation would search through table rows
        String rowLocator = tableLocator + "//tr[contains(., '" + searchText + "')]";
        if (isElementDisplayed(rowLocator)) {
            // Return the row index
            return 1; // Simplified - actual implementation would calculate index
        }
        return -1;
    }

    // =========================================================================
    // MODAL/DIALOG OPERATIONS
    // =========================================================================

    /**
     * Wait for a modal dialog to appear
     *
     * @param modalLocator The modal locator
     */
    protected void waitForModalToAppear(String modalLocator) {
        waitForElementVisible(modalLocator);
        logAction("WAIT_MODAL_APPEAR", modalLocator);
    }

    /**
     * Wait for a modal dialog to close
     *
     * @param modalLocator The modal locator
     */
    protected void waitForModalToClose(String modalLocator) {
        waitForElementToDisappear(modalLocator);
        logAction("WAIT_MODAL_CLOSE", modalLocator);
    }

    /**
     * Click a button inside a modal
     *
     * @param modalLocator The modal locator
     * @param buttonText The button text
     */
    protected void clickModalButton(String modalLocator, String buttonText) {
        String buttonLocator = modalLocator + "//button[contains(text(),'" + buttonText + "')]";
        click(buttonLocator);
        logAction("CLICK_MODAL_BUTTON", modalLocator + " -> " + buttonText);
    }

    // =========================================================================
    // TEST STEP REPORTING
    // =========================================================================

    /**
     * Log a test step with description
     *
     * @param step The test step enum
     * @param description The step description
     */
    protected void reportStep(LocalConstants.TestStep step, String description) {
        System.out.println("==============================================");
        System.out.println("[" + step.name() + "] " + description);
        System.out.println("==============================================");
    }

    /**
     * Handle test errors
     *
     * @param e The exception
     */
    protected void handleTestError(Exception e) {
        System.err.println("[ERROR] Test failed: " + e.getMessage());
        e.printStackTrace();
        throw new RuntimeException("Test execution failed", e);
    }
}
