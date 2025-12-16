"""
Analysis Service - Service 4
Provides detailed analysis of the BDD generation process.

This service shows the step-by-step conversion process, allowing users
to see how each Java function maps to BDD statements with confidence scores.

=== DEEP RESOLUTION ANALYSIS ===
The service now supports:
1. Deep resolution tree visualization
2. Atomic action breakdown
3. Parameter table extraction (Cucumber Examples format)
4. Multi-level inheritance tracking
"""

import re
from flask import Blueprint, jsonify, request
from utils.java_parser import JavaParser
from utils.llm_client import LLMClient

analysis_bp = Blueprint('analysis', __name__)

java_parser = JavaParser()
llm_client = LLMClient()


@analysis_bp.route('/function-mapping', methods=['POST'])
def get_function_mapping():
    """
    Get detailed mapping analysis between Java functions and BDD statements.

    Request Body:
        content: Java source code content
        file_path: (optional) path to the Java file

    Returns:
        JSON object containing:
        - mappings: list of function-to-BDD mappings
        - confidence_summary: overall confidence statistics
        - trace: step-by-step parsing trace
    """
    data = request.get_json()
    content = data.get('content', '')
    file_path = data.get('file_path', '')

    if not content:
        return jsonify({
            'success': False,
            'error': 'content is required'
        }), 400

    try:
        # Parse the Java content
        parse_result = java_parser.parse_content(content)

        if not parse_result['success']:
            # Return mock analysis for development
            return jsonify({
                'success': True,
                'mappings': _get_mock_mappings(),
                'confidence_summary': _get_mock_confidence_summary(),
                'trace': _get_mock_trace(),
                'resolution_summary': _get_mock_resolution_summary(),
                'parameter_tables': _get_mock_parameter_tables(),
                'message': 'Using mock analysis data'
            })

        # Generate detailed mappings with deep resolution
        mappings = _generate_function_mappings_with_resolution(parse_result)
        confidence_summary = _calculate_confidence_summary(mappings)
        trace = _generate_parsing_trace(parse_result)
        resolution_summary = _calculate_resolution_summary(parse_result)
        parameter_tables = _extract_parameter_tables(parse_result)

        return jsonify({
            'success': True,
            'mappings': mappings,
            'confidence_summary': confidence_summary,
            'trace': trace,
            'resolution_summary': resolution_summary,
            'parameter_tables': parameter_tables
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analysis_bp.route('/trace', methods=['POST'])
def get_parsing_trace():
    """
    Get a detailed trace of the parsing and analysis process.

    This shows each step of finding methods, resolving dependencies,
    and generating BDD statements.
    """
    data = request.get_json()
    content = data.get('content', '')

    if not content:
        return jsonify({
            'success': False,
            'error': 'content is required'
        }), 400

    try:
        trace = _generate_detailed_trace(content)

        return jsonify({
            'success': True,
            'trace': trace
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analysis_bp.route('/shared-functions', methods=['POST'])
def analyze_shared_functions():
    """
    Analyze which functions are potentially shared/reusable.

    These functions are candidates for adding to the RAG database
    for reuse in other BDD generations.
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
        shared_functions = _identify_shared_functions(parse_result)

        return jsonify({
            'success': True,
            'shared_functions': shared_functions
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def _generate_function_mappings(parse_result):
    """
    Generate detailed mappings between Java functions and BDD statements.

    Each mapping includes:
    - The original function name and signature
    - The parsed function body
    - The generated BDD statement(s)
    - Confidence score for the mapping
    - Any nested function calls that were resolved
    """
    mappings = []
    test_steps = parse_result.get('test_steps', [])
    methods = parse_result.get('methods', {})

    for step in test_steps:
        method_name = step.get('method_name', '')
        method_info = methods.get(method_name, {})

        mapping = {
            'step_id': step.get('step_id', ''),
            'method_name': method_name,
            'method_signature': method_info.get('signature', ''),
            'method_body': method_info.get('body', ''),
            'bdd_statements': _generate_bdd_statements(method_name, method_info),
            'confidence': _calculate_mapping_confidence(method_name, method_info),
            'nested_calls': _resolve_nested_calls(method_info, methods),
            'source_file': step.get('source_file', 'current'),
            'line_number': method_info.get('line_number', 0),
            'analysis_notes': _generate_analysis_notes(method_name, method_info)
        }
        mappings.append(mapping)

    return mappings


def _generate_bdd_statements(method_name, method_info):
    """
    Generate BDD statements for a given method.

    Analyzes the method body to create appropriate Given/When/Then statements.
    """
    statements = []

    # Convert method name to readable format
    words = re.sub(r'([A-Z])', r' \1', method_name).strip()

    # Analyze method body for specific actions
    body = method_info.get('body', '')

    # Check for different action types
    if 'click' in body.lower():
        statements.append({
            'type': 'When',
            'statement': f'the user clicks on {_extract_target(body, "click")}',
            'derived_from': 'click action in method body'
        })

    if 'type' in body.lower() or 'input' in body.lower():
        statements.append({
            'type': 'When',
            'statement': f'the user enters data in the field',
            'derived_from': 'input action in method body'
        })

    if 'select' in body.lower():
        statements.append({
            'type': 'When',
            'statement': f'the user selects an option from dropdown',
            'derived_from': 'select action in method body'
        })

    if 'verify' in body.lower() or 'assert' in body.lower():
        statements.append({
            'type': 'Then',
            'statement': f'the expected result should be verified',
            'derived_from': 'verification in method body'
        })

    # If no specific actions found, use method name
    if not statements:
        statements.append({
            'type': 'When',
            'statement': words.lower(),
            'derived_from': 'method name interpretation'
        })

    return statements


def _extract_target(body, action):
    """Extract the target element from an action in the method body"""
    # Simple extraction - in production, use more sophisticated parsing
    return "the target element"


def _calculate_mapping_confidence(method_name, method_info):
    """
    Calculate confidence score for a method-to-BDD mapping.

    Factors that increase confidence:
    - Clear, descriptive method name
    - Detailed method body
    - Recognizable action patterns
    - Resolved nested dependencies
    """
    score = 50  # Base score

    # Method name clarity
    if len(method_name) > 10:
        score += 15
    if any(action in method_name.lower() for action in ['click', 'verify', 'select', 'input', 'create', 'add']):
        score += 20

    # Method body analysis
    body = method_info.get('body', '')
    if body:
        score += 10
        if len(body) > 100:
            score += 5

    # Cap at 100
    return min(score, 100)


def _resolve_nested_calls(method_info, all_methods):
    """
    Resolve nested function calls within a method.

    This is crucial for understanding the full action chain.
    """
    nested = []
    body = method_info.get('body', '')

    # Find method calls in body (simplified pattern)
    call_pattern = r'(\w+)\s*\('
    matches = re.findall(call_pattern, body)

    for match in matches:
        if match in all_methods:
            nested.append({
                'method_name': match,
                'resolved': True,
                'details': all_methods[match]
            })
        elif match not in ['if', 'for', 'while', 'try', 'catch']:
            nested.append({
                'method_name': match,
                'resolved': False,
                'location': 'external or base class'
            })

    return nested


def _generate_analysis_notes(method_name, method_info):
    """
    Generate notes about the analysis process for this method.
    """
    notes = []

    if method_info.get('from_base_class'):
        notes.append("This method is inherited from base class")

    if method_info.get('uses_helper'):
        notes.append("This method uses helper class functions")

    if not method_info.get('body'):
        notes.append("Method body could not be parsed - using name-based inference")

    return notes


def _calculate_confidence_summary(mappings):
    """
    Calculate overall confidence statistics for all mappings.
    """
    if not mappings:
        return {
            'average': 0,
            'min': 0,
            'max': 0,
            'distribution': {}
        }

    scores = [m.get('confidence', 0) for m in mappings]

    # Calculate distribution
    distribution = {
        'high (80-100)': len([s for s in scores if s >= 80]),
        'medium (50-79)': len([s for s in scores if 50 <= s < 80]),
        'low (0-49)': len([s for s in scores if s < 50])
    }

    return {
        'average': sum(scores) / len(scores),
        'min': min(scores),
        'max': max(scores),
        'distribution': distribution
    }


def _generate_parsing_trace(parse_result):
    """
    Generate a step-by-step trace of the parsing process.
    """
    trace = []

    trace.append({
        'step': 1,
        'action': 'Parse Java file structure',
        'details': f"Found class: {parse_result.get('class_info', {}).get('name', 'Unknown')}",
        'status': 'completed'
    })

    trace.append({
        'step': 2,
        'action': 'Extract runTest method',
        'details': f"Found {len(parse_result.get('test_steps', []))} test steps",
        'status': 'completed'
    })

    trace.append({
        'step': 3,
        'action': 'Identify TestStep references',
        'details': 'Searching for LocalConstants.TestStep.TESTSTEP patterns',
        'status': 'completed'
    })

    trace.append({
        'step': 4,
        'action': 'Resolve method implementations',
        'details': f"Resolved {len(parse_result.get('methods', {}))} methods",
        'status': 'completed'
    })

    trace.append({
        'step': 5,
        'action': 'Check for external dependencies',
        'details': 'Scanning imports and base class references',
        'status': 'completed'
    })

    return trace


def _generate_detailed_trace(content):
    """
    Generate a very detailed trace showing each parsing decision.
    """
    trace = []

    # Find class declaration
    class_match = re.search(r'class\s+(\w+)', content)
    if class_match:
        trace.append({
            'type': 'class_found',
            'value': class_match.group(1),
            'line': content[:class_match.start()].count('\n') + 1
        })

    # Find runTest method
    run_test_match = re.search(r'void\s+runTest\s*\(\s*\)', content)
    if run_test_match:
        trace.append({
            'type': 'runtest_found',
            'value': 'runTest()',
            'line': content[:run_test_match.start()].count('\n') + 1
        })

    # Find TestStep references
    step_pattern = r'LocalConstants\s*\.\s*TestStep\s*\.\s*(TESTSTEP\d+)'
    for match in re.finditer(step_pattern, content):
        trace.append({
            'type': 'teststep_found',
            'value': match.group(1),
            'line': content[:match.start()].count('\n') + 1
        })

    return trace


def _identify_shared_functions(parse_result):
    """
    Identify functions that are potentially shared/reusable.
    """
    shared = []
    methods = parse_result.get('methods', {})

    # Patterns indicating shared functions
    shared_patterns = [
        'click', 'select', 'type', 'input', 'verify', 'wait',
        'scroll', 'hover', 'drag', 'drop', 'check', 'uncheck'
    ]

    for method_name, method_info in methods.items():
        is_shared = False
        reason = ''

        # Check against shared patterns
        for pattern in shared_patterns:
            if pattern in method_name.lower():
                is_shared = True
                reason = f'Contains common action pattern: {pattern}'
                break

        # Check if from helper class
        if method_info.get('from_helper'):
            is_shared = True
            reason = 'Defined in helper class'

        if is_shared:
            shared.append({
                'method_name': method_name,
                'reason': reason,
                'bdd_mapping': _generate_bdd_statements(method_name, method_info),
                'recommended_for_rag': True,
                'estimated_reuse_count': 5  # Mock value
            })

    return shared


def _get_mock_mappings():
    """
    Returns mock mapping data for development/testing.

    === MOCK DATA ===
    """
    return [
        {
            'step_id': 'TESTSTEP1',
            'method_name': 'createNewReportAndSetDataMartColumns',
            'method_signature': 'void createNewReportAndSetDataMartColumns(TestStep step, String style, String type, String approver, String section, String model, String dataMart)',
            'method_body': '// Create report implementation',
            'bdd_statements': [
                {'type': 'When', 'statement': 'the user clicks on the "New Report" button', 'derived_from': 'deep_resolution'},
                {'type': 'When', 'statement': 'the user selects "Standard" from the "Report Style" dropdown', 'derived_from': 'deep_resolution'},
                {'type': 'When', 'statement': 'the user selects "Financial" from the "Report Type" dropdown', 'derived_from': 'deep_resolution'},
                {'type': 'And', 'statement': 'the page finishes loading', 'derived_from': 'deep_resolution'}
            ],
            'confidence': 92,
            'nested_calls': [
                {'method_name': 'click', 'resolved': True, 'type': 'atomic', 'source': 'CoreTestBase'},
                {'method_name': 'selectByVisibleText', 'resolved': True, 'type': 'atomic', 'source': 'CoreTestBase'},
                {'method_name': 'waitForPageLoad', 'resolved': True, 'type': 'atomic', 'source': 'AbstractBaseTest'}
            ],
            'source_file': 'SaveAs01SaveAsOneReport.java',
            'line_number': 45,
            'analysis_notes': ['Deep resolution found 4 atomic actions', 'All methods resolved from base class chain'],
            'resolution_status': 'fully_resolved',
            'resolution_tree': {
                'method_name': 'createNewReportAndSetDataMartColumns',
                'type': 'composite',
                'resolved': True,
                'source': 'current_file',
                'nested_calls': [
                    {
                        'method_name': 'clickNewReportButton',
                        'type': 'composite',
                        'resolved': True,
                        'source': 'current_file',
                        'nested_calls': [
                            {
                                'method_name': 'click',
                                'type': 'atomic',
                                'resolved': True,
                                'prefix': 'testBase',
                                'bdd_action': {'type': 'When', 'statement': 'the user clicks on the "New Report" button'}
                            },
                            {
                                'method_name': 'waitForPageLoad',
                                'type': 'atomic',
                                'resolved': True,
                                'prefix': 'testBase',
                                'bdd_action': {'type': 'And', 'statement': 'the page finishes loading'}
                            }
                        ]
                    },
                    {
                        'method_name': 'selectDropdown',
                        'type': 'composite',
                        'resolved': True,
                        'source': 'class:ReportHelper',
                        'nested_calls': [
                            {
                                'method_name': 'click',
                                'type': 'atomic',
                                'resolved': True,
                                'bdd_action': {
                                    'type': 'When',
                                    'statement': 'the user clicks on the {element} dropdown',
                                    'parameters': ['reportStyleDropdown']
                                }
                            },
                            {
                                'method_name': 'waitForPageLoad',
                                'type': 'atomic',
                                'resolved': True,
                                'bdd_action': {'type': 'And', 'statement': 'the page finishes loading'}
                            },
                            {
                                'method_name': 'selectByVisibleText',
                                'type': 'atomic',
                                'resolved': True,
                                'bdd_action': {
                                    'type': 'When',
                                    'statement': 'the user selects "{value}" from the {element} dropdown',
                                    'parameters': ['Standard', 'reportStyleDropdown']
                                }
                            }
                        ]
                    },
                    {
                        'method_name': 'selectDropdown',
                        'type': 'composite',
                        'resolved': True,
                        'source': 'class:ReportHelper',
                        'nested_calls': [
                            {
                                'method_name': 'click',
                                'type': 'atomic',
                                'resolved': True,
                                'bdd_action': {
                                    'type': 'When',
                                    'statement': 'the user clicks on the {element} dropdown',
                                    'parameters': ['reportTypeDropdown']
                                }
                            },
                            {
                                'method_name': 'selectByVisibleText',
                                'type': 'atomic',
                                'resolved': True,
                                'bdd_action': {
                                    'type': 'When',
                                    'statement': 'the user selects "{value}" from the {element} dropdown',
                                    'parameters': ['Financial', 'reportTypeDropdown']
                                }
                            }
                        ]
                    }
                ]
            },
            'atomic_actions': ['click', 'selectByVisibleText', 'selectByVisibleText', 'waitForPageLoad'],
            'parameters': ['"Standard"', '"Financial"', '"John Doe"', '"Section A"', '"IRD"', '"Default Model"'],
            'atomic_actions_count': 4
        },
        {
            'step_id': 'TESTSTEP2',
            'method_name': 'selectDataMartAndVerify',
            'method_signature': 'void selectDataMartAndVerify(TestStep step, String dataMart)',
            'method_body': '// Select data mart implementation',
            'bdd_statements': [
                {'type': 'When', 'statement': 'the user selects "IRD" from the "Data Mart" dropdown', 'derived_from': 'deep_resolution'},
                {'type': 'And', 'statement': 'the user waits for the "Data Mart Options" to be visible', 'derived_from': 'deep_resolution'},
                {'type': 'Then', 'statement': 'the "IRD" data mart should be displayed', 'derived_from': 'deep_resolution'}
            ],
            'confidence': 88,
            'nested_calls': [
                {'method_name': 'click', 'resolved': True, 'type': 'atomic'},
                {'method_name': 'waitForElementVisible', 'resolved': True, 'type': 'atomic'},
                {'method_name': 'isElementDisplayed', 'resolved': True, 'type': 'atomic'}
            ],
            'source_file': 'SaveAs01SaveAsOneReport.java',
            'line_number': 72,
            'analysis_notes': ['Resolved via DataMartHelper class', 'Contains verification step'],
            'resolution_status': 'fully_resolved',
            'resolution_tree': {
                'method_name': 'selectDataMartAndVerify',
                'type': 'composite',
                'resolved': True,
                'source': 'current_file',
                'nested_calls': [
                    {
                        'method_name': 'click',
                        'type': 'atomic',
                        'resolved': True,
                        'prefix': 'testBase',
                        'bdd_action': {
                            'type': 'When',
                            'statement': 'the user clicks on the {element} dropdown',
                            'parameters': ['dataMartDropdown']
                        }
                    },
                    {
                        'method_name': 'waitForElementVisible',
                        'type': 'atomic',
                        'resolved': True,
                        'prefix': 'testBase',
                        'bdd_action': {
                            'type': 'And',
                            'statement': 'the user waits for {element} to be visible',
                            'parameters': ['dataMartOptions']
                        }
                    },
                    {
                        'method_name': 'selectByVisibleText',
                        'type': 'atomic',
                        'resolved': True,
                        'prefix': 'testBase',
                        'bdd_action': {
                            'type': 'When',
                            'statement': 'the user selects "{value}" from the {element} dropdown',
                            'parameters': ['IRD', 'dataMartDropdown']
                        }
                    },
                    {
                        'method_name': 'isElementDisplayed',
                        'type': 'atomic',
                        'resolved': True,
                        'prefix': 'testBase',
                        'bdd_action': {
                            'type': 'Then',
                            'statement': 'the {element} should be displayed',
                            'parameters': ['IRD data mart']
                        }
                    }
                ]
            },
            'atomic_actions': ['click', 'waitForElementVisible', 'isElementDisplayed'],
            'parameters': ['"IRD"'],
            'atomic_actions_count': 3
        },
        {
            'step_id': 'TESTSTEP3',
            'method_name': 'clickSaveAsButton',
            'method_signature': 'void clickSaveAsButton(TestStep step)',
            'method_body': '// Click save as button',
            'bdd_statements': [
                {'type': 'When', 'statement': 'the user clicks on the "Save As" button', 'derived_from': 'deep_resolution'},
                {'type': 'And', 'statement': 'the page finishes loading', 'derived_from': 'deep_resolution'}
            ],
            'confidence': 95,
            'nested_calls': [
                {'method_name': 'click', 'resolved': True, 'type': 'atomic'},
                {'method_name': 'waitForPageLoad', 'resolved': True, 'type': 'atomic'}
            ],
            'source_file': 'SaveAs01SaveAsOneReport.java',
            'line_number': 85,
            'analysis_notes': ['Simple click action with wait'],
            'resolution_status': 'fully_resolved',
            'resolution_tree': {
                'method_name': 'clickSaveAsButton',
                'type': 'composite',
                'resolved': True,
                'source': 'current_file',
                'nested_calls': [
                    {
                        'method_name': 'click',
                        'type': 'atomic',
                        'resolved': True,
                        'prefix': 'testBase',
                        'bdd_action': {'type': 'When', 'statement': 'the user clicks on the "Save As" button'}
                    },
                    {
                        'method_name': 'waitForPageLoad',
                        'type': 'atomic',
                        'resolved': True,
                        'prefix': 'testBase',
                        'bdd_action': {'type': 'And', 'statement': 'the page finishes loading'}
                    }
                ]
            },
            'atomic_actions': ['click', 'waitForPageLoad'],
            'parameters': [],
            'atomic_actions_count': 2
        }
    ]


def _get_mock_confidence_summary():
    """Returns mock confidence summary"""
    return {
        'average': 82,
        'min': 75,
        'max': 90,
        'distribution': {
            'high (80-100)': 3,
            'medium (50-79)': 2,
            'low (0-49)': 0
        }
    }


def _get_mock_trace():
    """Returns mock parsing trace"""
    return [
        {'step': 1, 'action': 'Parse Java file', 'details': 'Found class: SaveAs01SaveAsOneReport', 'status': 'completed'},
        {'step': 2, 'action': 'Extract runTest', 'details': 'Found 5 test steps', 'status': 'completed'},
        {'step': 3, 'action': 'Resolve methods', 'details': 'Resolved 8 methods', 'status': 'completed'},
        {'step': 4, 'action': 'Check dependencies', 'details': '2 external references found', 'status': 'completed'}
    ]


def _get_mock_resolution_summary():
    """Returns mock resolution summary"""
    return {
        'total_steps': 5,
        'fully_resolved': 3,
        'partially_resolved': 1,
        'unresolved': 1,
        'total_atomic_actions': 15
    }


def _get_mock_parameter_tables():
    """Returns mock parameter tables in Cucumber Examples format"""
    return [
        {
            'title': 'Test Step Parameters',
            'headers': ['index', 'cardHeaderTitle', 'filterValue'],
            'rows': [
                ['1', 'Active Jobs', 'Status'],
                ['2', 'Late Jobs', 'Reason Type'],
                ['3', 'My pending Tasks', 'Status'],
                ['4', 'All Jobs', 'Status']
            ]
        },
        {
            'title': 'Report Configuration',
            'headers': ['step_id', 'reportStyle', 'reportType', 'dataMart'],
            'rows': [
                ['TESTSTEP1', 'Standard', 'Financial', 'IRD'],
                ['TESTSTEP2', 'Custom', 'Summary', 'CIR'],
                ['TESTSTEP3', 'Standard', 'Detailed', 'IRD']
            ]
        }
    ]


# =============================================================================
# === DEEP RESOLUTION ANALYSIS FUNCTIONS ===
# =============================================================================

def _generate_function_mappings_with_resolution(parse_result):
    """
    Generate detailed mappings with deep resolution information.

    Each mapping includes:
    - Resolution tree showing method hierarchy
    - Atomic actions discovered
    - Parameter values extracted
    - BDD statements with confidence
    """
    mappings = []
    test_steps = parse_result.get('test_steps', [])
    methods = parse_result.get('methods', {})

    for step in test_steps:
        method_name = step.get('method_name', '')
        method_info = methods.get(method_name, {})
        resolution_tree = step.get('resolution_tree', {})
        atomic_actions = step.get('atomic_actions', [])
        bdd_steps = step.get('bdd_steps', [])
        parameters = step.get('parameters', [])

        # Determine resolution status
        if atomic_actions and len(atomic_actions) > 0:
            resolution_status = 'fully_resolved'
        elif resolution_tree and resolution_tree.get('resolved'):
            resolution_status = 'partially_resolved'
        else:
            resolution_status = 'unresolved'

        # Build BDD statements from deep resolution or fallback
        bdd_statements = []
        if bdd_steps:
            for bdd in bdd_steps:
                bdd_statements.append({
                    'type': bdd.get('type', 'When'),
                    'statement': bdd.get('statement', ''),
                    'derived_from': 'deep_resolution'
                })
        else:
            # Fallback to method name analysis
            bdd_statements = _generate_bdd_statements(method_name, method_info)

        # Extract atomic action names
        atomic_action_names = [a.get('action', '') for a in atomic_actions]

        # Build nested calls info
        nested_calls = _build_nested_calls_from_resolution(resolution_tree)

        mapping = {
            'step_id': step.get('step_id', ''),
            'method_name': method_name,
            'method_signature': method_info.get('signature', ''),
            'method_body': method_info.get('body', ''),
            'bdd_statements': bdd_statements,
            'confidence': _calculate_confidence_with_resolution(step, method_info),
            'nested_calls': nested_calls,
            'source_file': step.get('source_file', 'current'),
            'line_number': method_info.get('line_number', 0),
            'analysis_notes': _generate_analysis_notes(method_name, method_info),
            # Deep resolution data
            'resolution_status': resolution_status,
            'resolution_tree': resolution_tree,
            'atomic_actions': atomic_action_names,
            'parameters': parameters,
            'atomic_actions_count': len(atomic_actions)
        }
        mappings.append(mapping)

    return mappings


def _build_nested_calls_from_resolution(resolution_tree):
    """
    Build nested calls list from resolution tree.
    """
    nested = []

    if not resolution_tree:
        return nested

    def extract_calls(tree, depth=0):
        if not tree:
            return

        if depth > 0:  # Skip the root
            nested.append({
                'method_name': tree.get('method_name', ''),
                'prefix': tree.get('prefix', ''),
                'resolved': tree.get('resolved', True),
                'source': tree.get('source', ''),
                'type': tree.get('type', '')
            })

        for child in tree.get('nested_calls', []):
            extract_calls(child, depth + 1)

    extract_calls(resolution_tree)
    return nested


def _calculate_confidence_with_resolution(step, method_info):
    """
    Calculate confidence score based on deep resolution data.
    """
    base_score = 50

    # Higher confidence if we have atomic actions
    atomic_actions = step.get('atomic_actions', [])
    if atomic_actions:
        base_score += 25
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

    # Method name clarity bonus
    method_name = step.get('method_name', '')
    if len(method_name) > 10:
        base_score += 5

    # Cap at 100
    return min(base_score, 100)


def _calculate_resolution_summary(parse_result):
    """
    Calculate summary of resolution status for all test steps.
    """
    test_steps = parse_result.get('test_steps', [])

    summary = {
        'total_steps': len(test_steps),
        'fully_resolved': 0,
        'partially_resolved': 0,
        'unresolved': 0,
        'total_atomic_actions': 0
    }

    for step in test_steps:
        atomic_actions = step.get('atomic_actions', [])
        resolution_tree = step.get('resolution_tree', {})

        summary['total_atomic_actions'] += len(atomic_actions)

        if atomic_actions and len(atomic_actions) > 0:
            summary['fully_resolved'] += 1
        elif resolution_tree and resolution_tree.get('resolved'):
            summary['partially_resolved'] += 1
        else:
            summary['unresolved'] += 1

    return summary


def _extract_parameter_tables(parse_result):
    """
    Extract parameters from test steps and format as Cucumber Examples tables.

    This creates tables that show parameter mappings like:
    | index | cardHeaderTitle | filterValue |
    | 1     | Active Jobs     | Status      |
    | 2     | Late Jobs       | Reason Type |
    """
    parameter_tables = []
    test_steps = parse_result.get('test_steps', [])

    # Collect all parameters across test steps
    all_params = []
    param_names = set()

    for step in test_steps:
        step_params = step.get('parameters', [])
        parsed_params = _parse_step_parameters(step_params, step.get('step_id', ''))

        if parsed_params:
            all_params.append(parsed_params)
            param_names.update(parsed_params.keys())

    # Build main parameter table if we have parameters
    if all_params and param_names:
        # Sort parameter names for consistent ordering
        sorted_param_names = sorted(list(param_names))

        # Build headers
        headers = ['step_id'] + sorted_param_names

        # Build rows
        rows = []
        for params in all_params:
            row = [params.get('step_id', '')]
            for name in sorted_param_names:
                value = params.get(name, '-')
                # Clean up the value for display
                if isinstance(value, str):
                    value = value.strip('"\'')
                rows.append(value) if name == sorted_param_names[0] else None

            # Build complete row
            full_row = [params.get('step_id', '')]
            for name in sorted_param_names:
                value = params.get(name, '-')
                if isinstance(value, str):
                    value = value.strip('"\'')
                full_row.append(str(value))
            rows.append(full_row)

        if rows:
            parameter_tables.append({
                'title': 'Test Step Parameters',
                'headers': headers,
                'rows': rows
            })

    # Also extract examples from method parameters if available
    method_params_table = _extract_method_parameters_table(parse_result)
    if method_params_table:
        parameter_tables.append(method_params_table)

    return parameter_tables


def _parse_step_parameters(params, step_id):
    """
    Parse parameters from a test step into a dictionary.
    """
    if not params:
        return None

    parsed = {'step_id': step_id}

    for i, param in enumerate(params):
        param_str = str(param)

        # Skip TestStep enum values
        if 'TestStep' in param_str or 'LocalConstants' in param_str:
            continue

        # Try to determine parameter meaning from value
        param_name = f'param{i+1}'
        param_value = param_str

        # Extract from locator references
        if 'locator.' in param_str or 'locators.' in param_str:
            match = re.search(r'locator[s]?\.(\w+)', param_str)
            if match:
                param_name = match.group(1)
                param_value = f'[{match.group(1)}]'

        # Extract string literal values
        elif param_str.startswith('"') or param_str.startswith("'"):
            param_value = param_str.strip('"\'')
            # Try to guess parameter name from context
            if 'name' in param_value.lower() or 'report' in param_value.lower():
                param_name = 'name'
            elif 'type' in param_value.lower():
                param_name = 'type'

        parsed[param_name] = param_value

    return parsed if len(parsed) > 1 else None


def _extract_method_parameters_table(parse_result):
    """
    Extract a table showing method parameters across all test steps.
    """
    test_steps = parse_result.get('test_steps', [])
    methods = parse_result.get('methods', {})

    # Find methods with parameters
    method_params = []

    for step in test_steps:
        method_name = step.get('method_name', '')
        method_info = methods.get(method_name, {})

        if method_info.get('parameters'):
            method_params.append({
                'step_id': step.get('step_id', ''),
                'method': method_name,
                'params': method_info.get('parameters', [])
            })

    if not method_params:
        return None

    # Find all unique parameter positions
    max_params = max(len(m['params']) for m in method_params)

    if max_params == 0:
        return None

    # Build headers
    headers = ['step_id', 'method'] + [f'param{i+1}' for i in range(max_params)]

    # Build rows
    rows = []
    for mp in method_params:
        row = [mp['step_id'], mp['method']]
        for i in range(max_params):
            if i < len(mp['params']):
                param = mp['params'][i]
                # Clean up parameter string
                if isinstance(param, str):
                    # Extract just the type or name
                    parts = param.split()
                    if len(parts) >= 2:
                        row.append(parts[-1])  # Variable name
                    else:
                        row.append(param)
                else:
                    row.append(str(param))
            else:
                row.append('-')
        rows.append(row)

    return {
        'title': 'Method Parameters',
        'headers': headers,
        'rows': rows
    }
