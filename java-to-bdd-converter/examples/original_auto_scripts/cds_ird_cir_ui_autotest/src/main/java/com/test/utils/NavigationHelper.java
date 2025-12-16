package com.test.utils;

import com.test.base.CoreTestBase;
import com.test.constants.Locators;

/**
 * NavigationHelper - Helper class for navigation operations
 *
 * Provides methods for navigating through the application.
 */
public class NavigationHelper {

    private CoreTestBase testBase;
    private Locators locators;

    public NavigationHelper(CoreTestBase testBase) {
        this.testBase = testBase;
        this.locators = new Locators();
    }

    /**
     * Navigate to the Reports page
     */
    public void goToReportsPage() {
        testBase.click(locators.mainMenuReports);
        testBase.waitForPageLoad();
    }

    /**
     * Navigate to Create Report page
     */
    public void goToCreateReportPage() {
        goToReportsPage();
        testBase.click(locators.createReportButton);
        testBase.waitForPageLoad();
    }

    /**
     * Navigate to a specific report by name
     *
     * @param reportName The report name
     */
    public void openReport(String reportName) {
        goToReportsPage();

        // Search for the report
        testBase.fillFormField(locators.reportSearchField, reportName);
        testBase.waitForPageLoad();

        // Click on the report in search results
        String reportLocator = "//div[@class='report-item' and contains(text(),'" + reportName + "')]";
        testBase.click(reportLocator);
        testBase.waitForPageLoad();
    }

    /**
     * Navigate back to previous page
     */
    public void goBack() {
        testBase.click(locators.backButton);
        testBase.waitForPageLoad();
    }

    /**
     * Navigate to home page
     */
    public void goToHomePage() {
        testBase.click(locators.homeLink);
        testBase.waitForPageLoad();
    }
}
