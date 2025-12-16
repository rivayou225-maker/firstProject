package com.test.utils;

import com.test.base.CoreTestBase;
import com.test.constants.Locators;

/**
 * DataMartHelper - Helper class for Data Mart operations
 *
 * Provides methods for interacting with Data Mart components in the UI.
 * This class uses CoreTestBase methods for actual UI interactions.
 */
public class DataMartHelper {

    private CoreTestBase testBase;
    private Locators locators;

    public DataMartHelper(CoreTestBase testBase) {
        this.testBase = testBase;
        this.locators = new Locators();
    }

    /**
     * Select a Data Mart from the Data Mart dropdown
     *
     * @param dataMartName The name of the data mart to select
     *
     * Actions:
     * 1. Click on Data Mart dropdown to open it
     * 2. Wait for options to load
     * 3. Click on the option matching the data mart name
     */
    public void selectDataMart(String dataMartName) {
        // Click to open the data mart dropdown
        testBase.click(locators.dataMartDropdown);

        // Wait for dropdown options to load
        testBase.waitForElementVisible(locators.dataMartDropdownOptions);

        // Select the specific data mart option
        String optionLocator = "//div[@class='datamart-option' and text()='" + dataMartName + "']";
        testBase.click(optionLocator);

        // Wait for selection to be applied
        testBase.waitForPageLoad();
    }

    /**
     * Select a Model from the Model dropdown
     *
     * @param modelName The name of the model to select
     *
     * Actions:
     * 1. Click on Model dropdown to open it
     * 2. Wait for options to load
     * 3. Click on the option matching the model name
     */
    public void selectModel(String modelName) {
        // Click to open the model dropdown
        testBase.click(locators.modelDropdown);

        // Wait for dropdown options to load
        testBase.waitForElementVisible(locators.modelDropdownOptions);

        // Select the specific model option
        String optionLocator = "//div[@class='model-option' and text()='" + modelName + "']";
        testBase.click(optionLocator);

        // Wait for selection to be applied
        testBase.waitForPageLoad();
    }

    /**
     * Configure columns for a data mart
     *
     * @param columnNames Array of column names to select
     */
    public void selectColumns(String[] columnNames) {
        // Open column configuration panel
        testBase.click(locators.columnConfigButton);
        testBase.waitForElementVisible(locators.columnConfigPanel);

        // Select each column
        for (String columnName : columnNames) {
            String columnCheckbox = "//input[@type='checkbox' and @data-column='" + columnName + "']";
            testBase.click(columnCheckbox);
        }

        // Confirm selection
        testBase.click(locators.columnConfigConfirmButton);
        testBase.waitForPageLoad();
    }

    /**
     * Apply column configuration
     */
    public void applyColumnConfiguration() {
        testBase.click(locators.applyColumnsButton);
        testBase.waitForPageLoad();
    }

    /**
     * Verify data mart is selected
     *
     * @param expectedDataMart The expected data mart name
     */
    public void verifyDataMartSelected(String expectedDataMart) {
        String actualValue = testBase.getText(locators.dataMartDropdown);
        if (!actualValue.contains(expectedDataMart)) {
            throw new AssertionError("Data mart mismatch. Expected: " + expectedDataMart + ", Actual: " + actualValue);
        }
    }

    /**
     * Verify model is selected
     *
     * @param expectedModel The expected model name
     */
    public void verifyModelSelected(String expectedModel) {
        String actualValue = testBase.getText(locators.modelDropdown);
        if (!actualValue.contains(expectedModel)) {
            throw new AssertionError("Model mismatch. Expected: " + expectedModel + ", Actual: " + actualValue);
        }
    }
}
