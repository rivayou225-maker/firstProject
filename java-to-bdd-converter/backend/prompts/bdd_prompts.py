"""
BDD Generation Prompts
Contains all prompts used for LLM-based BDD generation.

=== PROMPT CUSTOMIZATION ===
These prompts can be modified to improve BDD generation quality.
Each prompt is designed for a specific task:
1. BDD_GENERATION_PROMPT - Main feature file generation
2. FUNCTION_ANALYSIS_PROMPT - Individual function to BDD step mapping
3. SHARED_FUNCTION_DETECTION_PROMPT - Detecting reusable functions
4. CYPRESS_CONVERSION_PROMPT - Converting BDD to Cypress scripts
"""

# =============================================================================
# === MAIN BDD GENERATION PROMPT ===
# =============================================================================
BDD_GENERATION_PROMPT = """You are an expert in converting Java test automation code to BDD (Behavior-Driven Development) Cucumber feature files.

Your task is to analyze the provided Java test case and generate a well-structured Cucumber feature file.

## Input Information

**Test Class Name:** {class_name}
**Description:** {description}

**Test Steps Found:**
{test_steps}

**Java Source Code:**
```java
{java_content}
```

## Requirements

1. Generate a complete Cucumber feature file with proper structure
2. Use clear, business-readable language in Given/When/Then steps
3. Include appropriate tags for categorization
4. Add comments mapping back to the original test steps (TESTSTEP1, TESTSTEP2, etc.)
5. Include a Background section if there are common setup steps
6. Use Scenario Outline with Examples table if the test has parameterized data

## BDD Step Guidelines

- **Given** steps: Describe the initial context or preconditions
- **When** steps: Describe actions the user performs
- **Then** steps: Describe expected outcomes and verifications
- Use **And** to continue the same step type
- Keep steps atomic and focused on single actions

## Output Format

Generate ONLY the feature file content, starting with "Feature:" and ending with the last step.
Use proper indentation (2 spaces for each level).

Example structure:
```gherkin
Feature: Feature Title
  Description of what this feature tests

  Background:
    Given common setup steps

  @Tag1 @Tag2
  Scenario: Scenario Title
    # TESTSTEP1: Method name
    Given precondition
    When user action
    Then expected result
```

Generate the feature file now:"""


# =============================================================================
# === FUNCTION ANALYSIS PROMPT ===
# =============================================================================
FUNCTION_ANALYSIS_PROMPT = """You are an expert at analyzing Java test automation functions and converting them to BDD steps.

Analyze the following Java function and generate the corresponding BDD Cucumber steps.

## Function Information

**Function Name:** {function_name}

**Function Body:**
```java
{function_body}
```

**Additional Context:**
```json
{context}
```

## Analysis Tasks

1. Identify what action(s) this function performs
2. Determine the appropriate BDD step type (Given/When/Then)
3. Generate human-readable step descriptions
4. Note any nested function calls that need resolution
5. Assess confidence level in the mapping

## Output Format

Provide your analysis in the following format:

### Action Summary
Brief description of what this function does

### BDD Steps
- Given/When/Then step 1
- And step 2 (if applicable)
- Then verification step (if applicable)

### Nested Calls
- List any function calls that need further resolution

### Confidence
Score out of 100 with brief explanation

Generate the analysis now:"""


# =============================================================================
# === SHARED FUNCTION DETECTION PROMPT ===
# =============================================================================
SHARED_FUNCTION_DETECTION_PROMPT = """You are an expert at identifying reusable test automation functions.

Analyze the following function to determine if it should be added to a shared function library (RAG database) for reuse across multiple test cases.

## Function Information

**Function Name:** {function_name}

**Function Body:**
```java
{function_body}
```

## Criteria for Shared Functions

A function should be marked as shared if it:
1. Performs common UI interactions (click, select, type, verify)
2. Has a generic, reusable implementation
3. Does not contain test-specific logic or data
4. Could be useful across multiple test scenarios
5. Follows a common pattern in test automation

## Analysis Required

1. Is this function likely to be reused? (Yes/No)
2. Confidence level (High/Medium/Low)
3. Reasoning for your decision
4. Suggested BDD step if it were to be reused

## Output Format

Provide your analysis as:

**Recommendation:** [SHARED/NOT_SHARED]
**Confidence:** [HIGH/MEDIUM/LOW] ([percentage]%)
**Reasoning:** [Your explanation]
**Suggested BDD Step:** [The BDD step if shared]

Analyze now:"""


# =============================================================================
# === CYPRESS CONVERSION PROMPT ===
# =============================================================================
CYPRESS_CONVERSION_PROMPT = """You are an expert at converting BDD Cucumber feature files to Cypress test scripts.

Convert the following BDD feature file to a Cypress test script using the provided test wrapper utilities.

## BDD Feature Content
```gherkin
{feature_content}
```

## Available Test Wrapper Methods

The following utility methods are available from the test wrapper:
```javascript
// Navigation
testWrapper.navigateTo(url)
testWrapper.waitForPageLoad()

// Element interactions
testWrapper.click(selector)
testWrapper.type(selector, text)
testWrapper.selectDropdown(selector, value)
testWrapper.checkCheckbox(selector)
testWrapper.uncheckCheckbox(selector)

// Assertions
testWrapper.shouldBeVisible(selector)
testWrapper.shouldContainText(selector, text)
testWrapper.shouldHaveValue(selector, value)

// Waits
testWrapper.waitForElement(selector)
testWrapper.waitForElementToDisappear(selector)

// Custom actions
testWrapper.searchAndSelect(selector, searchText)
testWrapper.dragAndDrop(sourceSelector, targetSelector)
```

## Requirements

1. Use the describe/it structure for test organization
2. Implement each BDD step using the test wrapper methods
3. Add comments linking to original BDD steps
4. Handle any setup/teardown in before/after hooks
5. Use proper assertions for Then steps

## Output Format

Generate a complete Cypress test file:

```javascript
// Test file generated from BDD feature
describe('Feature Name', () => {{
  before(() => {{
    // Setup
  }});

  it('Scenario Name', () => {{
    // Step implementations
  }});
}});
```

Generate the Cypress test now:"""


# =============================================================================
# === STEP DEFINITION GENERATION PROMPT ===
# =============================================================================
STEP_DEFINITION_PROMPT = """Generate Cucumber step definitions for the following BDD steps.

## BDD Steps
{bdd_steps}

## Requirements
1. Use JavaScript/TypeScript syntax compatible with Cypress-Cucumber
2. Include proper regex patterns for parameterized steps
3. Map to appropriate test wrapper methods
4. Include JSDoc comments for documentation

## Output Format
```javascript
import {{ Given, When, Then }} from '@badeball/cypress-cucumber-preprocessor';

Given('step pattern', () => {{
  // Implementation
}});
```

Generate step definitions now:"""


# =============================================================================
# === CONTEXT ENHANCEMENT PROMPT ===
# =============================================================================
CONTEXT_ENHANCEMENT_PROMPT = """Enhance the BDD generation context with additional information from the RAG database.

## Current Context
{current_context}

## RAG Retrieved Functions
{rag_functions}

## Task
1. Identify which retrieved functions are relevant to the current generation
2. Incorporate their BDD mappings into the context
3. Ensure consistency with existing patterns
4. Flag any conflicts or ambiguities

Provide enhanced context as JSON:"""


# =============================================================================
# === JAVA DEEP RESOLUTION PARSING PROMPTS ===
# =============================================================================

JAVA_DEEP_RESOLUTION_PROMPT = """You are an expert at analyzing Java test automation code with multi-level class inheritance.

Your task is to analyze the provided resolution tree and generate precise, specific BDD steps.

## Resolution Tree
The resolution tree shows how a high-level test step resolves through multiple class levels to atomic UI actions.

```json
{resolution_tree}
```

## Atomic Actions Found
These are the lowest-level UI actions discovered through deep resolution:
{atomic_actions}

## Original Test Step Parameters
{step_parameters}

## Requirements for BDD Generation

1. **Be Specific**: Always include actual parameter values in BDD steps
   - WRONG: "the user selects from the dropdown"
   - CORRECT: "the user selects '{actual_value}' from the '{dropdown_name}' dropdown"

2. **Preserve Business Context**: Use the original method name to understand intent
   - Method `selectDataMart("IRD")` → "the user selects 'IRD' from the Data Mart dropdown"
   - Method `enterReportName("Q1 Report")` → "the user enters 'Q1 Report' in the Report Name field"

3. **Combine Related Actions**: Group sequential atomic actions into meaningful steps
   - click → waitForPageLoad → click → "the user opens the dropdown and selects the option"

4. **Use Proper Step Types**:
   - Given: Setup and navigation steps
   - When: User interaction steps (click, type, select)
   - Then: Verification and assertion steps
   - And: Continuation of the same step type

## Output Format

Generate BDD steps as JSON array:
```json
[
  {{
    "type": "When",
    "step": "the user selects 'IRD' from the 'Data Mart' dropdown",
    "atomic_actions": ["click", "waitForElementVisible", "click"],
    "confidence": 95
  }}
]
```

Analyze and generate BDD steps now:"""


JAVA_METHOD_RESOLUTION_PROMPT = """Analyze this Java method call and determine the correct BDD step mapping.

## Method Call Information
**Method Name:** {method_name}
**Prefix/Object:** {prefix}
**Parameters:** {parameters}

## Method Body (if resolved)
```java
{method_body}
```

## Nested Calls Found
{nested_calls}

## Class Context
**Current Class:** {current_class}
**Base Classes:** {base_classes}
**Helper Classes:** {helper_classes}

## Task
1. Determine what business action this method represents
2. Identify all UI element interactions
3. Map parameters to their semantic meaning (dropdown name, value, etc.)
4. Generate a specific, readable BDD step

## Output
Provide the mapping as:
```json
{{
  "business_action": "Description of what this method does",
  "ui_elements": ["element1", "element2"],
  "bdd_step_type": "When",
  "bdd_step": "the user performs specific action with specific parameters",
  "parameters_mapped": {{
    "param1": "semantic meaning",
    "param2": "semantic meaning"
  }}
}}
```

Analyze now:"""


ATOMIC_ACTION_TO_BDD_PROMPT = """Convert the following atomic UI action to a specific BDD step.

## Atomic Action
**Action:** {action}
**Element Locator:** {locator}
**Value (if any):** {value}
**Additional Parameters:** {additional_params}

## Locator Analysis
The locator is: {locator}

Analyze the locator to determine:
1. Element type (button, input, dropdown, checkbox, etc.)
2. Element identifier/name (from id, data-* attributes, text content)
3. Page/section context if available

## BDD Mapping Rules

| Action | BDD Pattern |
|--------|-------------|
| click | When the user clicks on the '{element_name}' {element_type} |
| type | When the user enters '{value}' in the '{field_name}' field |
| clearAndType | When the user clears and enters '{value}' in the '{field_name}' field |
| selectByVisibleText | When the user selects '{value}' from the '{dropdown_name}' dropdown |
| selectFromDropdown | When the user selects '{value}' from the '{dropdown_name}' dropdown |
| waitForElementVisible | And the user waits for the '{element_name}' to be visible |
| waitForPageLoad | And the page finishes loading |
| getText | When the user reads the text from '{element_name}' |
| isElementDisplayed | Then the '{element_name}' should be displayed |
| getAttribute | When the user gets the '{attribute}' attribute from '{element_name}' |

## Output
Generate a single, specific BDD step:
```json
{{
  "type": "When|Then|And",
  "step": "the specific BDD step with actual values",
  "element_info": {{
    "type": "button|input|dropdown|etc",
    "name": "readable element name"
  }}
}}
```

Convert now:"""


JAVA_PARAMETER_EXTRACTION_PROMPT = """Extract and interpret parameters from a Java method call for BDD generation.

## Method Call
```java
{method_call}
```

## Parameter List
{parameters}

## Known Locator Mappings
{locator_mappings}

## Task
For each parameter, determine:
1. Its type (string literal, variable reference, locator reference, enum value)
2. Its semantic meaning (element name, value to enter, dropdown option, etc.)
3. Its display value for BDD (human-readable form)

## Rules
- String literals: Extract the value directly
- Locator references (locator.xxx): Extract element name from locator name
  - locator.reportNameField → "Report Name field"
  - locator.dataMartDropdown → "Data Mart dropdown"
- Enum values (TestStep.TESTSTEP1): Note for step tracking
- Variable references: Keep as placeholder {variable_name}

## Output
```json
{{
  "parameters": [
    {{
      "original": "the original parameter string",
      "type": "literal|locator|variable|enum",
      "semantic_role": "element|value|option|etc",
      "bdd_display": "human readable value for BDD step"
    }}
  ]
}}
```

Extract now:"""


JAVA_COMPOSITE_BDD_PROMPT = """Generate a comprehensive BDD scenario from a fully resolved Java test method.

## Test Method Information
**Test Class:** {test_class}
**Test Method:** {test_method}
**Description:** {description}

## Resolved Test Steps
Each step has been deep-resolved to atomic actions:

{resolved_steps}

## Requirements

1. **Feature File Structure**:
   - Feature title derived from test class name
   - Feature description from class JavaDoc
   - Scenario title from test method name
   - Tags based on test type/category

2. **Step Organization**:
   - Group related atomic actions into logical BDD steps
   - Use Given for setup/preconditions
   - Use When for user actions
   - Use Then for verifications
   - Include # comments mapping to original TESTSTEP IDs

3. **Specificity Requirements**:
   - ALWAYS include actual values: "selects 'IRD'" not "selects a value"
   - ALWAYS include element names: "from the 'Data Mart' dropdown" not "from a dropdown"
   - ALWAYS include field names: "in the 'Report Name' field" not "in a field"

4. **Example Output**:
```gherkin
Feature: Save As Report Functionality
  As a user, I want to save a report with a new name
  so that I can create copies of existing reports.

  Background:
    Given the user is logged into the system
    And the user navigates to the Reports page

  @SaveAs @Report @Smoke
  Scenario: Save report as new report with different name
    # TESTSTEP1: selectDataMart
    When the user selects 'IRD' from the 'Data Mart' dropdown
    And the page finishes loading

    # TESTSTEP2: enterReportDetails
    When the user enters 'Q1 Financial Report' in the 'Report Name' field
    And the user selects 'Standard' from the 'Report Type' dropdown

    # TESTSTEP3: clickSaveAs
    When the user clicks on the 'Save As' button

    # TESTSTEP4: verifyReportSaved
    Then the success message should be displayed
    And the report name should show 'Q1 Financial Report'
```

Generate the complete BDD feature file now:"""


# =============================================================================
# === HELPER CLASS ANALYSIS PROMPTS ===
# =============================================================================

HELPER_CLASS_ANALYSIS_PROMPT = """Analyze a Java helper class to understand its available methods and their BDD mappings.

## Helper Class
**Class Name:** {class_name}
**Package:** {package}

## Class Source Code
```java
{class_content}
```

## Task
1. List all public methods with their parameters
2. Identify which methods perform UI actions vs business logic
3. For each UI method, suggest the BDD step pattern
4. Note any dependencies on other classes

## Output
```json
{{
  "class_name": "{class_name}",
  "methods": [
    {{
      "name": "methodName",
      "parameters": ["param1: Type", "param2: Type"],
      "is_ui_action": true,
      "bdd_pattern": "When the user {action} '{param1}' in the '{param2}' field",
      "atomic_actions": ["click", "type", "waitForPageLoad"]
    }}
  ],
  "dependencies": ["CoreTestBase", "Locators"]
}}
```

Analyze now:"""


LOCATOR_TO_ELEMENT_NAME_PROMPT = """Convert a Java locator to a human-readable element name for BDD.

## Locator Information
**Variable Name:** {locator_name}
**Locator Value:** {locator_value}

## Examples
| Locator Name | Locator Value | Human-Readable Name |
|--------------|---------------|---------------------|
| reportNameField | //input[@id='report-name'] | Report Name field |
| dataMartDropdown | //select[@id='datamart-select'] | Data Mart dropdown |
| saveButton | //button[@id='save-report'] | Save button |
| newReportButton | //button[@id='new-report'] | New Report button |
| createReportButton | //button[contains(text(),'Create')] | Create button |

## Rules
1. CamelCase variable names → Space-separated words
2. Remove suffixes like "Field", "Button", "Dropdown" from variable, add as element type
3. Keep meaningful identifiers from XPath (id, text content)
4. Capitalize appropriately for readability

## Output
```json
{{
  "element_name": "Human Readable Name",
  "element_type": "field|button|dropdown|link|checkbox|etc",
  "full_bdd_reference": "the 'Human Readable Name' element_type"
}}
```

Convert now:"""
