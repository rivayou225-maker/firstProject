"""
BDD Generator Service - Service 3
Converts Java test case code to BDD (Cucumber) feature files.

This service uses LLM to analyze Java code and generate corresponding
BDD feature files with Given-When-Then syntax.

=== DEEP RESOLUTION SUPPORT ===
The service now supports deep resolution of Java test cases:
1. Multi-level class inheritance parsing
2. Helper class method resolution
3. Atomic action detection (click, type, select, etc.)
4. Parameter extraction for specific BDD generation
"""

import re
import json
from flask import Blueprint, jsonify, request
from utils.java_parser import JavaParser
from utils.llm_client import LLMClient
from prompts.bdd_prompts import (
    BDD_GENERATION_PROMPT,
    FUNCTION_ANALYSIS_PROMPT,
    JAVA_DEEP_RESOLUTION_PROMPT,
    JAVA_COMPOSITE_BDD_PROMPT,
    ATOMIC_ACTION_TO_BDD_PROMPT
)

bdd_bp = Blueprint('bdd', __name__)

# Initialize components
java_parser = JavaParser()
llm_client = LLMClient()


@bdd_bp.route('/generate', methods=['POST'])
def generate_bdd():
    """
    Generate BDD feature file from Java test case code.

    Request Body:
        file_path: path to the Java file
        content: (optional) Java source code content

    Returns:
        JSON object containing:
        - feature_content: the generated BDD feature file content
        - analysis: detailed analysis of the conversion process
        - test_steps: list of identified test steps
    """
    data = request.get_json()
    file_path = data.get('file_path')
    content = data.get('content')

    if not file_path and not content:
        return jsonify({
            'success': False,
            'error': 'file_path or content is required'
        }), 400

    try:
        # Parse the Java file
        if content:
            parse_result = java_parser.parse_content(content)
        else:
            parse_result = java_parser.parse_file(file_path)

        if not parse_result['success']:
            return jsonify({
                'success': False,
                'error': parse_result.get('error', 'Failed to parse Java file')
            }), 400

        # Extract test steps from runTest method (now with deep resolution)
        test_steps = parse_result.get('test_steps', [])
        methods = parse_result.get('methods', {})
        class_info = parse_result.get('class_info', {})

        # Generate BDD feature using deep resolution data
        feature_content = _generate_feature_with_deep_resolution(
            class_info,
            test_steps,
            methods,
            content or parse_result.get('content', '')
        )

        # Generate analysis data with deep resolution info
        analysis = _generate_analysis_with_resolution(test_steps, methods)

        return jsonify({
            'success': True,
            'feature_content': feature_content,
            'analysis': analysis,
            'test_steps': test_steps,
            'class_info': class_info,
            'deep_resolution': True
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bdd_bp.route('/preview', methods=['POST'])
def preview_bdd():
    """
    Preview BDD generation without saving - for quick review.

    Returns a simplified BDD structure based on the parsed Java code.
    """
    data = request.get_json()
    content = data.get('content', '')

    if not content:
        return jsonify({
            'success': False,
            'error': 'content is required'
        }), 400

    try:
        parse_result = java_parser.parse_content(content)

        if not parse_result['success']:
            # Return mock preview for development
            return jsonify({
                'success': True,
                'preview': _get_mock_bdd_preview(),
                'message': 'Using mock preview data'
            })

        # Generate a quick preview
        preview = _generate_quick_preview(parse_result)

        return jsonify({
            'success': True,
            'preview': preview
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def _generate_feature_with_llm(class_info, test_steps, methods, java_content):
    """
    Use LLM to generate BDD feature content from parsed Java code.

    This function sends the parsed Java structure to the LLM along with
    the BDD generation prompt to create a proper Cucumber feature file.
    """
    try:
        # Prepare context for LLM
        context = {
            'class_name': class_info.get('name', 'UnknownTest'),
            'class_description': class_info.get('description', ''),
            'test_steps': test_steps,
            'methods': methods,
            'java_content': java_content
        }

        # Call LLM with the prepared context
        response = llm_client.generate_bdd(context)

        if response.get('success'):
            return response.get('content', _get_mock_feature_content())
        else:
            # Fallback to mock content if LLM fails
            return _get_mock_feature_content()

    except Exception as e:
        print(f"LLM generation failed: {e}")
        return _get_mock_feature_content()


def _generate_analysis(test_steps, methods):
    """
    Generate analysis data showing the mapping between Java methods
    and generated BDD steps.

    Returns a structured analysis for display in the UI.
    """
    analysis = {
        'steps': [],
        'shared_functions': [],
        'confidence_scores': {}
    }

    for step in test_steps:
        step_analysis = {
            'step_id': step.get('step_id', ''),
            'method_name': step.get('method_name', ''),
            'description': step.get('description', ''),
            'bdd_mapping': _map_method_to_bdd(step.get('method_name', '')),
            'nested_calls': step.get('nested_calls', []),
            'confidence': _calculate_confidence(step),
            'source_location': step.get('source_location', {})
        }
        analysis['steps'].append(step_analysis)

        # Check if this function might be shared/reusable
        if _is_potentially_shared_function(step, methods):
            analysis['shared_functions'].append({
                'method_name': step.get('method_name', ''),
                'usage_count': _estimate_usage_count(step.get('method_name', '')),
                'suggested_for_rag': True
            })

    return analysis


def _map_method_to_bdd(method_name):
    """
    Map a Java method name to a BDD step description.

    Converts camelCase method names to readable Given/When/Then format.
    """
    if not method_name:
        return ''

    # Convert camelCase to words
    words = re.sub(r'([A-Z])', r' \1', method_name).strip().lower()

    # Determine step type based on method name patterns
    if any(kw in words.lower() for kw in ['verify', 'assert', 'check', 'should', 'expect']):
        return f"Then {words}"
    elif any(kw in words.lower() for kw in ['click', 'type', 'select', 'input', 'submit', 'add', 'create', 'set']):
        return f"When {words}"
    else:
        return f"Given {words}"


def _calculate_confidence(step):
    """
    Calculate confidence score for the BDD mapping.

    Higher scores indicate more reliable mappings.
    """
    base_score = 70

    # Increase score if method name is descriptive
    method_name = step.get('method_name', '')
    if len(method_name) > 15:
        base_score += 10

    # Increase score if we found nested implementation details
    if step.get('nested_calls'):
        base_score += 15

    # Cap at 100
    return min(base_score, 100)


def _is_potentially_shared_function(step, methods):
    """
    Determine if a function is potentially shared across multiple test cases.

    Functions are considered shared if:
    1. They have generic names (e.g., click, select, verify)
    2. They are defined in base classes
    3. They are utility functions
    """
    method_name = step.get('method_name', '')

    # Check for common shared function patterns
    shared_patterns = ['click', 'select', 'verify', 'wait', 'scroll', 'type', 'check', 'validate']
    for pattern in shared_patterns:
        if pattern in method_name.lower():
            return True

    # Check if method is from a helper class
    if step.get('from_helper', False):
        return True

    return False


def _estimate_usage_count(method_name):
    """
    Estimate how many times a method might be used across the codebase.

    === MOCK IMPLEMENTATION ===
    In production, this would scan the actual codebase.
    """
    # Mock usage counts for development
    return 5


def _get_mock_feature_content():
    """
    Returns mock BDD feature content for development/testing.

    === MOCK DATA ===
    This provides sample feature file content to demonstrate the output format.
    """
    return '''Feature: Save As One Report
  As a user
  I want to save a report with the Save As function
  So that I can create copies of reports with different configurations

  Background:
    Given the user is logged into the application
    And the user has access to the Reports module

  @SaveAs @Regression
  Scenario: Save As One Report - Standard Financial Report
    # TESTSTEP1: Create new report and set data mart columns
    Given the user is on the Reports page
    When the user clicks on the "New Report" button
    And the user selects "Standard" as the report style
    And the user selects "Financial" as the report type
    And the user sets "John Doe" as the approver
    And the user adds a section named "Section A"
    And the user configures the data mart columns with "DataMart1" and "Default Model"
    Then the report should be created successfully

    # TESTSTEP2: Add more sections and verify Save As popup
    When the user adds additional sections to the report
    And the user clicks on the "Save As" button
    Then the Save As popup should be displayed
    And the popup should show the correct report information

    # TESTSTEP3: Verify existing report name change
    When the user modifies the report name in the Save As dialog
    Then the system should verify the name change
    And the settings should be updated accordingly

    # TESTSTEP4: Input existing external ID and verify banner
    When the user enters an existing external ID "EXT001"
    Then a warning banner should be displayed
    And the banner should indicate the ID already exists

    # TESTSTEP5: Verify save as report
    When the user confirms the Save As operation
    Then the report should be saved successfully
    And the user should see a confirmation message
'''


def _get_mock_bdd_preview():
    """Returns a simplified mock BDD preview"""
    return '''Feature: Test Case Preview
  Scenario: Preview Test Steps
    Given user starts the test
    When user performs actions
    Then results are verified
'''


def _generate_quick_preview(parse_result):
    """Generate a quick preview based on parsed content"""
    test_steps = parse_result.get('test_steps', [])
    class_info = parse_result.get('class_info', {})

    preview = f"Feature: {class_info.get('name', 'Unknown Test')}\n\n"
    preview += "  Scenario: Test Steps Preview\n"

    for step in test_steps:
        method_name = step.get('method_name', 'unknown')
        bdd_step = _map_method_to_bdd(method_name)
        preview += f"    {bdd_step}\n"

    return preview


# =============================================================================
# === DEEP RESOLUTION BDD GENERATION ===
# =============================================================================

def _generate_feature_with_deep_resolution(class_info, test_steps, methods, java_content):
    """
    Generate BDD feature content using deep resolution data.

    This function uses the resolution tree and atomic actions from the Java parser
    to generate specific, parameter-aware BDD steps.
    """
    try:
        class_name = class_info.get('name', 'UnknownTest')
        description = class_info.get('description', '')

        # Check if we have deep resolution data
        has_deep_resolution = any(
            step.get('resolution_tree') or step.get('atomic_actions') or step.get('bdd_steps')
            for step in test_steps
        )

        if has_deep_resolution:
            # Use deep resolution to generate specific BDD
            feature_content = _build_feature_from_resolution(
                class_name, description, test_steps
            )
        else:
            # Fall back to LLM-based generation
            feature_content = _generate_feature_with_llm(
                class_info, test_steps, methods, java_content
            )

        return feature_content

    except Exception as e:
        print(f"Deep resolution generation failed: {e}")
        return _get_mock_feature_content()


def _build_feature_from_resolution(class_name, description, test_steps):
    """
    Build a BDD feature file from deep resolution data.

    Uses the atomic actions and BDD steps extracted during parsing
    to create specific, detailed feature file content.
    """
    # Convert class name to readable feature name
    feature_name = _convert_class_name_to_feature(class_name)

    # Start building the feature file
    lines = []
    lines.append(f"Feature: {feature_name}")

    if description:
        lines.append(f"  {description}")
    else:
        lines.append(f"  Test case for {feature_name}")

    lines.append("")

    # Add background section for common setup
    lines.append("  Background:")
    lines.append("    Given the user is logged into the application")
    lines.append("    And the user has appropriate access permissions")
    lines.append("")

    # Generate scenario from test steps
    scenario_name = _generate_scenario_name(class_name)
    tags = _generate_tags(class_name)

    lines.append(f"  {tags}")
    lines.append(f"  Scenario: {scenario_name}")

    # Process each test step
    for step in test_steps:
        step_id = step.get('step_id', '')
        method_name = step.get('method_name', '')
        bdd_steps = step.get('bdd_steps', [])
        atomic_actions = step.get('atomic_actions', [])
        parameters = step.get('parameters', [])

        # Add comment for step tracking
        if step_id:
            lines.append(f"    # {step_id}: {method_name}")

        # If we have pre-generated BDD steps, use them
        if bdd_steps:
            for bdd in bdd_steps:
                step_type = bdd.get('type', 'When')
                statement = bdd.get('statement', '')
                if statement:
                    lines.append(f"    {step_type} {statement}")
                    # Add parameter table if the BDD step uses parameters (has <param> placeholders)
                    param_table = bdd.get('parameter_table')
                    if param_table and '<' in statement:
                        table_lines = _format_parameter_table(param_table)
                        for table_line in table_lines:
                            lines.append(f"      {table_line}")

        # If no BDD steps but we have atomic actions, generate from them
        elif atomic_actions:
            generated_steps = _generate_bdd_from_atomic_actions(
                atomic_actions, method_name, parameters
            )
            for gen_step in generated_steps:
                lines.append(f"    {gen_step}")

        # Fallback to method name mapping
        else:
            bdd_step = _map_method_to_bdd_with_params(method_name, parameters)
            lines.append(f"    {bdd_step}")

        lines.append("")

    return "\n".join(lines)


def _generate_bdd_from_atomic_actions(atomic_actions, method_name, parameters):
    """
    Generate BDD steps from a list of atomic actions.

    Groups related actions into logical steps and generates
    specific, parameter-aware BDD statements.
    """
    bdd_lines = []

    for action_info in atomic_actions:
        action = action_info.get('action', '')
        params = action_info.get('parameters', [])
        bdd = action_info.get('bdd', {})

        if bdd:
            step_type = bdd.get('type', 'When')
            statement = bdd.get('statement', '')
            if statement:
                bdd_lines.append(f"{step_type} {statement}")
        else:
            # Generate BDD from the action directly
            bdd_line = _atomic_action_to_bdd_step(action, params)
            if bdd_line:
                bdd_lines.append(bdd_line)

    # If no BDD lines were generated, create one from method name
    if not bdd_lines:
        bdd_line = _map_method_to_bdd_with_params(method_name, parameters)
        bdd_lines.append(bdd_line)

    return bdd_lines


def _atomic_action_to_bdd_step(action, params):
    """
    Convert a single atomic action to a BDD step.
    """
    # Mapping of atomic actions to BDD patterns
    action_patterns = {
        'click': ('When', 'the user clicks on {element}'),
        'type': ('When', 'the user enters "{value}" in the {element} field'),
        'clearAndType': ('When', 'the user clears and enters "{value}" in the {element} field'),
        'selectByVisibleText': ('When', 'the user selects "{value}" from the {element} dropdown'),
        'selectFromDropdown': ('When', 'the user selects "{value}" from the {element} dropdown'),
        'waitForElementVisible': ('And', 'the user waits for {element} to be visible'),
        'waitForPageLoad': ('And', 'the page finishes loading'),
        'getText': ('When', 'the user reads the text from {element}'),
        'isElementDisplayed': ('Then', 'the {element} should be displayed'),
        'getAttribute': ('When', 'the user retrieves the attribute from {element}'),
        'scrollToElement': ('When', 'the user scrolls to {element}'),
        'hoverOverElement': ('When', 'the user hovers over {element}'),
    }

    if action not in action_patterns:
        return f"When the user performs {action}"

    step_type, template = action_patterns[action]

    # Fill in parameters
    if params:
        element = _extract_element_name_from_param(params[0]) if len(params) >= 1 else 'element'
        value = _extract_value_from_param(params[1]) if len(params) >= 2 else ''

        statement = template.replace('{element}', element).replace('{value}', value)
        return f"{step_type} {statement}"

    return f"{step_type} {template.replace('{element}', 'the element').replace('{value}', '')}"


def _extract_element_name_from_param(param):
    """
    Extract a readable element name from a locator parameter.
    """
    if not param:
        return 'the element'

    param = str(param)

    # Handle locator references (locator.fieldName)
    if 'locator.' in param or 'locators.' in param:
        match = re.search(r'locator[s]?\.([\w]+)', param)
        if match:
            name = match.group(1)
            # Convert camelCase to readable format
            readable = re.sub(r'([A-Z])', r' \1', name).strip()
            # Clean up common suffixes
            readable = re.sub(r'\s*(Field|Button|Dropdown|Input|Element)$', '', readable, flags=re.IGNORECASE)
            return f"the '{readable}'"

    # Handle XPath strings
    if '//' in param:
        # Try to extract id or text
        id_match = re.search(r"@id='([^']+)'", param)
        if id_match:
            name = id_match.group(1).replace('-', ' ').replace('_', ' ')
            return f"the '{name.title()}'"

        text_match = re.search(r"text\(\)='([^']+)'", param)
        if text_match:
            return f"the '{text_match.group(1)}'"

    # Handle string literals
    if param.startswith('"') or param.startswith("'"):
        return param.strip('"\'')

    # Convert variable name to readable format
    readable = re.sub(r'([A-Z])', r' \1', param).strip().lower()
    return f"the '{readable}'"


def _extract_value_from_param(param):
    """
    Extract a value from a parameter for BDD.
    """
    if not param:
        return ''

    param = str(param)

    # Handle string literals
    if param.startswith('"') or param.startswith("'"):
        return param.strip('"\'')

    # Handle variable references - keep as placeholder
    return f"{{{param}}}"


def _map_method_to_bdd_with_params(method_name, parameters):
    """
    Map a Java method name to a BDD step, including parameter values.
    """
    if not method_name:
        return 'When the user performs an action'

    # Convert camelCase to words
    words = re.sub(r'([A-Z])', r' \1', method_name).strip().lower()

    # Determine step type
    if any(kw in words.lower() for kw in ['verify', 'assert', 'check', 'should', 'expect']):
        step_type = 'Then'
    elif any(kw in words.lower() for kw in ['click', 'type', 'select', 'input', 'submit', 'add', 'create', 'set', 'enter']):
        step_type = 'When'
    else:
        step_type = 'Given'

    # Build statement with parameters
    statement = words
    if parameters:
        # Try to include parameter values in the statement
        param_values = []
        for p in parameters[:3]:  # Limit to first 3 parameters
            if isinstance(p, str):
                if p.startswith('"') or p.startswith("'"):
                    param_values.append(p.strip('"\''))
                elif 'TestStep' not in p and 'LocalConstants' not in p:
                    # Extract value from variable reference
                    val = _extract_value_from_param(p)
                    if val and not val.startswith('{'):
                        param_values.append(val)

        if param_values:
            statement += f" with '{', '.join(param_values)}'"

    return f"{step_type} {statement}"


def _convert_class_name_to_feature(class_name):
    """
    Convert a Java class name to a readable feature name.
    """
    # Remove common suffixes
    name = re.sub(r'(Test|Tests|TestCase)$', '', class_name)

    # Convert camelCase/PascalCase to spaces
    name = re.sub(r'([A-Z])', r' \1', name).strip()

    # Clean up multiple spaces
    name = re.sub(r'\s+', ' ', name)

    return name


def _generate_scenario_name(class_name):
    """
    Generate a scenario name from the class name.
    """
    feature_name = _convert_class_name_to_feature(class_name)
    return f"{feature_name} - Main Scenario"


def _generate_tags(class_name):
    """
    Generate appropriate tags based on class name.
    """
    tags = []

    # Add tags based on class name patterns
    name_lower = class_name.lower()

    if 'saveas' in name_lower or 'save_as' in name_lower:
        tags.append('@SaveAs')
    if 'create' in name_lower:
        tags.append('@Create')
    if 'edit' in name_lower:
        tags.append('@Edit')
    if 'delete' in name_lower:
        tags.append('@Delete')
    if 'report' in name_lower:
        tags.append('@Report')

    # Add default tags
    if not tags:
        tags.append('@Regression')

    tags.append('@Automated')

    return ' '.join(tags)


def _generate_analysis_with_resolution(test_steps, methods):
    """
    Generate analysis data including deep resolution information.

    Returns data in the format expected by the frontend:
    - mappings: list of step mappings with resolution trees
    - confidence_summary: overall confidence statistics
    - resolution_summary: resolution status counts
    - parameter_tables: extracted parameter tables
    - trace: parsing trace
    """
    # Initialize analysis structure matching frontend expectations
    analysis = {
        'mappings': [],  # Changed from 'steps' to 'mappings' for frontend
        'shared_functions': [],
        'confidence_summary': {
            'average': 0,
            'min': 100,
            'max': 0,
            'distribution': {
                'high (80-100)': 0,
                'medium (50-79)': 0,
                'low (0-49)': 0
            }
        },
        'resolution_summary': {
            'total_steps': len(test_steps),
            'fully_resolved': 0,
            'partially_resolved': 0,
            'unresolved': 0,
            'total_atomic_actions': 0
        },
        'parameter_tables': [],
        'trace': []
    }

    confidence_scores = []

    for step in test_steps:
        resolution_tree = step.get('resolution_tree', {})
        atomic_actions = step.get('atomic_actions', [])
        bdd_steps = step.get('bdd_steps', [])
        parameters = step.get('parameters', [])

        # Count atomic actions
        analysis['resolution_summary']['total_atomic_actions'] += len(atomic_actions)

        # Determine resolution status
        if atomic_actions and len(atomic_actions) > 0:
            resolution_status = 'fully_resolved'
            analysis['resolution_summary']['fully_resolved'] += 1
        elif resolution_tree and resolution_tree.get('resolved'):
            resolution_status = 'partially_resolved'
            analysis['resolution_summary']['partially_resolved'] += 1
        else:
            resolution_status = 'unresolved'
            analysis['resolution_summary']['unresolved'] += 1

        # Calculate confidence
        confidence = _calculate_confidence_with_resolution(step)
        confidence_scores.append(confidence)

        # Update confidence distribution
        if confidence >= 80:
            analysis['confidence_summary']['distribution']['high (80-100)'] += 1
        elif confidence >= 50:
            analysis['confidence_summary']['distribution']['medium (50-79)'] += 1
        else:
            analysis['confidence_summary']['distribution']['low (0-49)'] += 1

        # Build BDD statements from bdd_steps
        bdd_statements = []
        for bdd in bdd_steps:
            bdd_statements.append({
                'type': bdd.get('type', 'When'),
                'statement': bdd.get('statement', ''),
                'derived_from': 'deep_resolution'
            })

        # If no bdd_steps, generate from method name
        if not bdd_statements:
            bdd_statements.append({
                'type': 'When',
                'statement': _map_method_to_bdd(step.get('method_name', '')),
                'derived_from': 'method_name'
            })

        # Build mapping object matching frontend expectations
        mapping = {
            'step_id': step.get('step_id', ''),
            'method_name': step.get('method_name', ''),
            'method_signature': methods.get(step.get('method_name', ''), {}).get('signature', ''),
            'method_body': methods.get(step.get('method_name', ''), {}).get('body', ''),
            'bdd_statements': bdd_statements,
            'confidence': confidence,
            'nested_calls': _build_nested_calls(resolution_tree),
            'source_file': step.get('source_file', 'current'),
            'line_number': methods.get(step.get('method_name', ''), {}).get('line_number', 0),
            'analysis_notes': [],
            # Deep resolution data
            'resolution_status': resolution_status,
            'resolution_tree': resolution_tree,
            'atomic_actions': [a.get('action', '') for a in atomic_actions],
            'parameters': parameters,
            'atomic_actions_count': len(atomic_actions)
        }
        analysis['mappings'].append(mapping)

        # Check if this function might be shared/reusable
        if _is_potentially_shared_function(step, methods):
            analysis['shared_functions'].append({
                'method_name': step.get('method_name', ''),
                'usage_count': _estimate_usage_count(step.get('method_name', '')),
                'suggested_for_rag': True,
                'atomic_actions': [a.get('action') for a in atomic_actions],
                'bdd_pattern': bdd_steps[0].get('statement') if bdd_steps else None
            })

    # Calculate confidence summary
    if confidence_scores:
        analysis['confidence_summary']['average'] = sum(confidence_scores) / len(confidence_scores)
        analysis['confidence_summary']['min'] = min(confidence_scores)
        analysis['confidence_summary']['max'] = max(confidence_scores)

    # Add parsing trace
    analysis['trace'] = [
        {'step': 1, 'action': 'Parse Java file', 'details': f'Found {len(test_steps)} test steps', 'status': 'completed'},
        {'step': 2, 'action': 'Resolve methods', 'details': f'Resolved {len(methods)} methods', 'status': 'completed'},
        {'step': 3, 'action': 'Deep resolution', 'details': f'Found {analysis["resolution_summary"]["total_atomic_actions"]} atomic actions', 'status': 'completed'},
        {'step': 4, 'action': 'Generate BDD', 'details': f'{analysis["resolution_summary"]["fully_resolved"]} fully resolved', 'status': 'completed'}
    ]

    return analysis


def _build_nested_calls(resolution_tree):
    """
    Build nested calls list from resolution tree for display.
    """
    nested = []
    if not resolution_tree:
        return nested

    def extract_calls(tree, depth=0):
        if not tree or depth > 10:
            return
        if depth > 0:  # Skip root
            nested.append({
                'method_name': tree.get('method_name', ''),
                'prefix': tree.get('prefix', ''),
                'resolved': tree.get('resolved', False),
                'source': tree.get('source', ''),
                'type': tree.get('type', '')
            })
        for child in tree.get('nested_calls', []):
            extract_calls(child, depth + 1)

    extract_calls(resolution_tree)
    return nested


def _calculate_confidence_with_resolution(step):
    """
    Calculate confidence score based on resolution depth.
    """
    base_score = 50

    # Higher confidence if we have atomic actions
    atomic_actions = step.get('atomic_actions', [])
    if atomic_actions:
        base_score += 30
        # Bonus for each atomic action (up to 15 points)
        base_score += min(len(atomic_actions) * 3, 15)

    # Higher confidence if we have BDD steps
    bdd_steps = step.get('bdd_steps', [])
    if bdd_steps:
        base_score += 10

    # Higher confidence if resolution tree is complete
    resolution_tree = step.get('resolution_tree', {})
    if resolution_tree.get('resolved'):
        base_score += 5

    # Cap at 100
    return min(base_score, 100)


def _format_parameter_table(param_table):
    """
    Format a parameter table into Cucumber table format.

    Input format:
    {
        'headers': ['index', 'url'],
        'rows': [['1', 'https://www.google.com']]
    }

    Output format:
    ['| index | url |', '| 1 | https://www.google.com |']
    """
    if not param_table:
        return []

    headers = param_table.get('headers', [])
    rows = param_table.get('rows', [])

    if not headers:
        return []

    lines = []

    # Calculate column widths for alignment
    col_widths = []
    for i, header in enumerate(headers):
        max_width = len(str(header))
        for row in rows:
            if i < len(row):
                max_width = max(max_width, len(str(row[i])))
        col_widths.append(max_width)

    # Format header row
    header_cells = []
    for i, header in enumerate(headers):
        header_cells.append(str(header).ljust(col_widths[i]))
    lines.append('| ' + ' | '.join(header_cells) + ' |')

    # Format data rows
    for row in rows:
        row_cells = []
        for i, cell in enumerate(row):
            if i < len(col_widths):
                row_cells.append(str(cell).ljust(col_widths[i]))
            else:
                row_cells.append(str(cell))
        lines.append('| ' + ' | '.join(row_cells) + ' |')

    return lines
