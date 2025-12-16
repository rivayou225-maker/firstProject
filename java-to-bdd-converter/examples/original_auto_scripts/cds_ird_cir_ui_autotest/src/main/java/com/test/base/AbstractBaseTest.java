package com.test.base;

import com.test.core.WebDriverWrapper;
import com.test.core.ElementLocator;

/**
 * AbstractBaseTest - Level 3 Base Class (Root)
 *
 * This is the root base class that provides the most fundamental
 * web driver operations. All test classes ultimately inherit from this.
 *
 * Inheritance Chain:
 * AbstractBaseTest -> CoreTestBase -> BaseTestCase -> Actual Test
 */
public abstract class AbstractBaseTest {

    // Core web driver wrapper
    protected WebDriverWrapper driver;

    // Element locator utility
    protected ElementLocator elementLocator;

    /**
     * Initialize the test environment
     */
    protected void initializeTest() {
        driver = new WebDriverWrapper();
        elementLocator = new ElementLocator(driver);
    }

    // =========================================================================
    // FUNDAMENTAL WEB ACTIONS - Lowest level operations
    // These are the atomic actions that all other methods ultimately call
    // =========================================================================

    /**
     * Click on an element - ATOMIC ACTION
     * @param locator The element locator (xpath, css, id)
     */
    protected void click(String locator) {
        driver.waitForElementVisible(locator);
        driver.click(locator);
        logAction("CLICK", locator);
    }

    /**
     * Type text into an element - ATOMIC ACTION
     * @param locator The element locator
     * @param text The text to type
     */
    protected void type(String locator, String text) {
        driver.waitForElementVisible(locator);
        driver.clear(locator);
        driver.sendKeys(locator, text);
        logAction("TYPE", locator + " -> " + text);
    }

    /**
     * Clear and type text - ATOMIC ACTION
     * @param locator The element locator
     * @param text The text to type
     */
    protected void clearAndType(String locator, String text) {
        driver.waitForElementVisible(locator);
        driver.clear(locator);
        driver.sendKeys(locator, text);
        logAction("CLEAR_AND_TYPE", locator + " -> " + text);
    }

    /**
     * Get text from an element - ATOMIC ACTION
     * @param locator The element locator
     * @return The element's text content
     */
    protected String getText(String locator) {
        driver.waitForElementVisible(locator);
        String text = driver.getText(locator);
        logAction("GET_TEXT", locator + " = " + text);
        return text;
    }

    /**
     * Get attribute value from an element - ATOMIC ACTION
     * @param locator The element locator
     * @param attribute The attribute name
     * @return The attribute value
     */
    protected String getAttribute(String locator, String attribute) {
        driver.waitForElementVisible(locator);
        return driver.getAttribute(locator, attribute);
    }

    /**
     * Check if element is displayed - ATOMIC ACTION
     * @param locator The element locator
     * @return true if element is displayed
     */
    protected boolean isElementDisplayed(String locator) {
        return driver.isDisplayed(locator);
    }

    /**
     * Check if element is enabled - ATOMIC ACTION
     * @param locator The element locator
     * @return true if element is enabled
     */
    protected boolean isElementEnabled(String locator) {
        return driver.isEnabled(locator);
    }

    /**
     * Select option from dropdown by visible text - ATOMIC ACTION
     * @param locator The dropdown locator
     * @param visibleText The option text to select
     */
    protected void selectByVisibleText(String locator, String visibleText) {
        driver.waitForElementVisible(locator);
        driver.selectByVisibleText(locator, visibleText);
        logAction("SELECT", locator + " -> " + visibleText);
    }

    /**
     * Select option from dropdown by value - ATOMIC ACTION
     * @param locator The dropdown locator
     * @param value The option value to select
     */
    protected void selectByValue(String locator, String value) {
        driver.waitForElementVisible(locator);
        driver.selectByValue(locator, value);
        logAction("SELECT_BY_VALUE", locator + " -> " + value);
    }

    /**
     * Wait for element to be visible - ATOMIC ACTION
     * @param locator The element locator
     */
    protected void waitForElementVisible(String locator) {
        driver.waitForElementVisible(locator);
        logAction("WAIT_VISIBLE", locator);
    }

    /**
     * Wait for element to disappear - ATOMIC ACTION
     * @param locator The element locator
     */
    protected void waitForElementToDisappear(String locator) {
        driver.waitForElementToDisappear(locator);
        logAction("WAIT_DISAPPEAR", locator);
    }

    /**
     * Wait for page to fully load - ATOMIC ACTION
     */
    protected void waitForPageLoad() {
        driver.waitForPageLoad();
        logAction("WAIT_PAGE_LOAD", "");
    }

    /**
     * Scroll to element - ATOMIC ACTION
     * @param locator The element locator
     */
    protected void scrollToElement(String locator) {
        driver.scrollToElement(locator);
        logAction("SCROLL_TO", locator);
    }

    /**
     * Hover over element - ATOMIC ACTION
     * @param locator The element locator
     */
    protected void hoverOverElement(String locator) {
        driver.hoverOver(locator);
        logAction("HOVER", locator);
    }

    /**
     * Double click on element - ATOMIC ACTION
     * @param locator The element locator
     */
    protected void doubleClick(String locator) {
        driver.doubleClick(locator);
        logAction("DOUBLE_CLICK", locator);
    }

    /**
     * Right click on element - ATOMIC ACTION
     * @param locator The element locator
     */
    protected void rightClick(String locator) {
        driver.rightClick(locator);
        logAction("RIGHT_CLICK", locator);
    }

    /**
     * Drag and drop - ATOMIC ACTION
     * @param sourceLocator The source element locator
     * @param targetLocator The target element locator
     */
    protected void dragAndDrop(String sourceLocator, String targetLocator) {
        driver.dragAndDrop(sourceLocator, targetLocator);
        logAction("DRAG_AND_DROP", sourceLocator + " -> " + targetLocator);
    }

    /**
     * Switch to frame - ATOMIC ACTION
     * @param frameLocator The frame locator
     */
    protected void switchToFrame(String frameLocator) {
        driver.switchToFrame(frameLocator);
        logAction("SWITCH_FRAME", frameLocator);
    }

    /**
     * Switch to default content - ATOMIC ACTION
     */
    protected void switchToDefaultContent() {
        driver.switchToDefaultContent();
        logAction("SWITCH_DEFAULT_CONTENT", "");
    }

    /**
     * Accept alert - ATOMIC ACTION
     */
    protected void acceptAlert() {
        driver.acceptAlert();
        logAction("ACCEPT_ALERT", "");
    }

    /**
     * Dismiss alert - ATOMIC ACTION
     */
    protected void dismissAlert() {
        driver.dismissAlert();
        logAction("DISMISS_ALERT", "");
    }

    /**
     * Get alert text - ATOMIC ACTION
     * @return The alert text
     */
    protected String getAlertText() {
        return driver.getAlertText();
    }

    // =========================================================================
    // LOGGING
    // =========================================================================

    /**
     * Log an action for debugging and BDD generation
     */
    protected void logAction(String actionType, String details) {
        System.out.println("[ACTION] " + actionType + ": " + details);
    }

    /**
     * Abstract method that all test classes must implement
     */
    public abstract void runTest();
}
