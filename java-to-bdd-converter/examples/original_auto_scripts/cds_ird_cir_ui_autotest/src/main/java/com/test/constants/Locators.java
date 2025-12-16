package com.test.constants;

/**
 * Locators - Centralized element locators for the application
 *
 * Contains all XPath/CSS locators used throughout the test framework.
 * Organized by page/component for easier maintenance.
 */
public class Locators {

    // =========================================================================
    // MAIN NAVIGATION
    // =========================================================================
    public String mainMenuReports = "//a[@id='nav-reports']";
    public String mainMenuDashboard = "//a[@id='nav-dashboard']";
    public String mainMenuSettings = "//a[@id='nav-settings']";
    public String homeLink = "//a[@id='home-link']";
    public String backButton = "//button[@id='back-button']";

    // =========================================================================
    // REPORTS PAGE
    // =========================================================================
    public String createReportButton = "//button[@id='create-report']";
    public String reportSearchField = "//input[@id='report-search']";
    public String reportListTable = "//table[@id='report-list']";

    // =========================================================================
    // REPORT FORM - Buttons
    // =========================================================================
    public String newReportButton = "//button[@id='new-report']";
    public String saveButton = "//button[@id='save-report']";
    public String saveAsButton = "//button[@id='save-as-report']";
    public String cancelButton = "//button[@id='cancel']";
    public String deleteButton = "//button[@id='delete-report']";
    public String addSectionButton = "//button[@id='add-section']";
    public String applyColumnsButton = "//button[@id='apply-columns']";

    // =========================================================================
    // REPORT FORM - Input Fields
    // =========================================================================
    public String reportNameField = "//input[@id='report-name']";
    public String reportDescriptionField = "//textarea[@id='report-description']";
    public String externalIdField = "//input[@id='external-id']";
    public String sectionNameInput = "//input[@id='section-name']";

    // =========================================================================
    // REPORT FORM - Dropdowns
    // =========================================================================
    public String reportStyleDropdown = "//select[@id='report-style']";
    public String reportTypeDropdown = "//select[@id='report-type']";
    public String approverDropdown = "//div[@id='approver-dropdown']";
    public String externalIdTypeDropdown = "//select[@id='external-id-type']";

    // =========================================================================
    // DATA MART SECTION
    // =========================================================================
    public String dataMartDropdown = "//select[@id='datamart-select']";
    public String dataMartDropdownOptions = "//select[@id='datamart-select']//option";
    public String modelDropdown = "//select[@id='model-select']";
    public String modelDropdownOptions = "//select[@id='model-select']//option";
    public String columnConfigButton = "//button[@id='configure-columns']";
    public String columnConfigPanel = "//div[@id='column-config-panel']";
    public String columnConfigConfirmButton = "//button[@id='confirm-columns']";

    // =========================================================================
    // MODALS
    // =========================================================================
    public String saveAsModal = "//div[@id='save-as-modal']";
    public String saveAsReportNameField = "//div[@id='save-as-modal']//input[@id='new-report-name']";
    public String addSectionModal = "//div[@id='add-section-modal']";
    public String confirmationModal = "//div[@id='confirmation-modal']";
    public String deleteConfirmModal = "//div[@id='delete-confirm-modal']";

    // =========================================================================
    // MESSAGES AND BANNERS
    // =========================================================================
    public String reportCreatedMessage = "//div[@class='alert-success' and contains(text(),'created')]";
    public String saveSuccessMessage = "//div[@class='alert-success' and contains(text(),'saved')]";
    public String errorMessage = "//div[@class='alert-error']";
    public String warningMessage = "//div[@class='alert-warning']";
    public String externalIdBanner = "//div[@class='external-id-warning']";

    // =========================================================================
    // DYNAMIC LOCATORS
    // =========================================================================

    /**
     * Get locator for a specific section by name
     */
    public String getSectionLocator(String sectionName) {
        return "//div[@class='report-section' and contains(@data-name,'" + sectionName + "')]";
    }

    /**
     * Get locator for a specific report in the list
     */
    public String getReportLocator(String reportName) {
        return "//tr[@class='report-row' and contains(.,'" + reportName + "')]";
    }

    /**
     * Get locator for a modal button by text
     */
    public String getModalButton(String modalId, String buttonText) {
        return "//div[@id='" + modalId + "']//button[contains(text(),'" + buttonText + "')]";
    }

    /**
     * Get locator for a dropdown option
     */
    public String getDropdownOption(String dropdownId, String optionText) {
        return "//select[@id='" + dropdownId + "']//option[text()='" + optionText + "']";
    }
}
