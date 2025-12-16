package com.test.constants;

/**
 * Local Constants Class
 *
 * Contains constants used throughout the test framework.
 * Most importantly, defines the TestStep enum for test step identification.
 *
 * === TEST STEP PATTERN ===
 * Test cases use LocalConstants.TestStep.TESTSTEP1, TESTSTEP2, etc.
 * to mark and identify individual test steps within the runTest() method.
 *
 * The BDD generator looks for these patterns to identify and map test steps.
 */
public class LocalConstants {

    /**
     * Test Step Enum
     *
     * Used to identify and log individual test steps.
     * Each TESTSTEP corresponds to a major action or verification in the test.
     *
     * === BDD MAPPING ===
     * Each TESTSTEP typically maps to a Scenario step or a group of steps
     * in the generated BDD feature file.
     */
    public enum TestStep {
        TESTSTEP1("Step 1"),
        TESTSTEP2("Step 2"),
        TESTSTEP3("Step 3"),
        TESTSTEP4("Step 4"),
        TESTSTEP5("Step 5"),
        TESTSTEP6("Step 6"),
        TESTSTEP7("Step 7"),
        TESTSTEP8("Step 8"),
        TESTSTEP9("Step 9"),
        TESTSTEP10("Step 10");

        private final String description;

        TestStep(String description) {
            this.description = description;
        }

        public String getDescription() {
            return description;
        }

        @Override
        public String toString() {
            return this.name() + ": " + description;
        }
    }

    /**
     * Environment Constants
     * === TODO: Replace with your environment-specific values ===
     */
    public static final String BASE_URL = "http://localhost:8080";
    public static final int DEFAULT_TIMEOUT = 30;
    public static final int LONG_TIMEOUT = 60;

    /**
     * Common Messages
     */
    public static final String SUCCESS_MESSAGE = "Operation completed successfully";
    public static final String ERROR_MESSAGE = "An error occurred";
    public static final String LOADING_MESSAGE = "Loading...";

    /**
     * Report Types
     */
    public enum ReportType {
        FINANCIAL("Financial"),
        OPERATIONAL("Operational"),
        REGULATORY("Regulatory"),
        CUSTOM("Custom");

        private final String displayName;

        ReportType(String displayName) {
            this.displayName = displayName;
        }

        public String getDisplayName() {
            return displayName;
        }
    }

    /**
     * Report Styles
     */
    public enum ReportStyle {
        STANDARD("Standard"),
        DETAILED("Detailed"),
        SUMMARY("Summary"),
        EXECUTIVE("Executive");

        private final String displayName;

        ReportStyle(String displayName) {
            this.displayName = displayName;
        }

        public String getDisplayName() {
            return displayName;
        }
    }
}
