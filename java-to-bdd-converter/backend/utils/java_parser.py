"""
Java Parser Utility - Deep Resolution Version
Handles parsing of Java test case files with multi-level inheritance resolution.

=== DEEP PARSING LOGIC ===
The parser follows this hierarchy for finding method implementations:
1. First, look in the current Java file
2. If not found and method has no prefix (xxx.), look in the base class chain
3. If method has prefix (xxx.), find the corresponding import and resolve path
4. Continue recursively for nested method calls until atomic actions are found

=== ATOMIC ACTIONS ===
The parser continues resolving until it finds atomic UI actions like:
- click, type, clearAndType, getText
- selectByVisibleText, selectByValue
- waitForElementVisible, waitForPageLoad
- scrollToElement, hoverOverElement
These are the lowest-level actions that map directly to BDD steps.

=== PATH RESOLUTION ===
For imported classes, the path is constructed as:
BASE_PATH + import_path_converted_to_directory_structure
Example: import com.test.utils.ReportHelper -> BASE_PATH/com/test/utils/ReportHelper.java
"""

import os
import re
from typing import Dict, List, Optional, Any, Set
from config import JAVA_PROJECT_BASE_PATH


class JavaParser:
    """
    Parser for Java test case files with deep resolution support.
    """

    # Atomic actions that don't need further resolution
    # These are the lowest-level UI interactions that map directly to BDD steps
    ATOMIC_ACTIONS = {
        # Click actions
        'click', 'doubleClick', 'rightClick',
        # Input/Type actions
        'type', 'clearAndType', 'sendKeys', 'clear', 'fillFormField',
        # Select/Dropdown actions
        'selectByVisibleText', 'selectByValue', 'selectByIndex', 'selectFromDropdown',
        # Wait actions
        'waitForElementVisible', 'waitForElementToDisappear', 'waitForPageLoad',
        'waitForElement', 'waitForText', 'sleep',
        # Get/Read actions
        'getText', 'getAttribute', 'getValue', 'getTitle', 'getCurrentUrl',
        # Scroll/Navigate actions
        'scrollToElement', 'scrollTo', 'scrollToTop', 'scrollToBottom',
        'hoverOverElement', 'hover', 'moveTo',
        # Drag and drop
        'dragAndDrop', 'drag', 'drop',
        # Frame/Window actions
        'switchToFrame', 'switchToDefaultContent', 'switchToWindow', 'switchToParentFrame',
        # Alert actions
        'acceptAlert', 'dismissAlert', 'getAlertText',
        # Verification/Assertion actions (these are also atomic)
        'isElementDisplayed', 'isElementEnabled', 'isElementSelected',
        'isDisplayed', 'isEnabled', 'isSelected', 'exists',
        'verifyText', 'verifyValue', 'verifyAttribute', 'verifyElementDisplayed',
        'verifyElementVisible', 'verifyElementPresent', 'verifyTrue', 'verifyFalse',
        'assertText', 'assertEqual', 'assertTrue', 'assertFalse',
        # Navigation
        'navigateTo', 'goTo', 'open', 'openUrl', 'openWebsite', 'navigate',
        'refreshPage', 'refresh', 'back', 'forward',
        # Screenshot
        'takeScreenshot', 'captureScreen',
        # Get elements (for list operations)
        'getWebElements', 'findElements', 'getElements'
    }

    # Methods to SKIP from BDD generation (logging, debugging, reporting methods)
    # These are resolved but should NOT generate BDD steps
    SKIP_BDD_GENERATION = {
        # Logging methods - should not generate BDD steps
        'log', 'logAction', 'logStep', 'logConsole', 'logInfo', 'logDebug',
        'logError', 'logWarning', 'logMessage', 'logger',
        # Print methods
        'print', 'println', 'printf',
        # Report methods
        'reportStep', 'report', 'addToReport',
        # Debug methods
        'debug', 'trace',
        # System output
        'out', 'err',
        # Low-level assertion methods (not meaningful for BDD)
        'verifyTrue', 'verifyFalse', 'assertTrue', 'assertFalse',
        'assertEqual', 'assertNotEqual', 'assertNull', 'assertNotNull',
        # Internal helper methods
        'name', 'toString', 'get', 'set', 'size', 'isEmpty',
        'min', 'max', 'Math',
        # Timing/sleep methods (not meaningful for BDD)
        'sleep', 'wait', 'Thread'
    }

    def __init__(self, base_path: str = None):
        """
        Initialize the Java parser.

        Args:
            base_path: Base path for the Java project (for cross-file resolution)
        """
        self.base_path = base_path or JAVA_PROJECT_BASE_PATH
        self._parsed_files_cache = {}  # Cache for parsed files
        self._resolution_stack = set()  # Track resolution to prevent infinite loops

    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a Java file and extract test structure.
        """
        try:
            if not os.path.exists(file_path):
                return {'success': False, 'error': f'File not found: {file_path}'}

            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            result = self.parse_content(content)
            result['file_path'] = file_path
            return result

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def parse_content(self, content: str) -> Dict[str, Any]:
        """
        Parse Java content string and extract test structure with deep resolution.
        """
        try:
            # Extract class information
            class_info = self._extract_class_info(content)

            # Extract imports
            imports = self._extract_imports(content)

            # Extract class fields (for parameter resolution)
            class_fields = self._extract_class_fields(content)

            # Extract runTest method and test steps
            test_steps = self._extract_test_steps(content)

            # Extract all method implementations
            methods = self._extract_methods(content)

            # Deep resolve each test step with class fields as initial context
            resolved_steps = []
            for step in test_steps:
                resolved_step = self._deep_resolve_step(
                    step, methods, imports, class_info, content, class_fields
                )
                resolved_steps.append(resolved_step)

            return {
                'success': True,
                'class_info': class_info,
                'imports': imports,
                'test_steps': resolved_steps,
                'methods': methods,
                'content': content
            }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _deep_resolve_step(self, step: Dict, methods: Dict, imports: List,
                           class_info: Dict, content: str,
                           class_fields: Dict = None) -> Dict:
        """
        Deep resolve a test step to find all atomic actions.

        This method recursively resolves method calls until it reaches
        atomic actions like click, type, select, etc.
        """
        method_name = step.get('method_name', '')
        parameters = step.get('parameters', [])

        # Use class fields as initial parameter context
        initial_context = class_fields.copy() if class_fields else {}

        # Start resolution with class fields as initial context
        resolution_tree = self._resolve_method_tree(
            method_name=method_name,
            parameters=parameters,
            methods=methods,
            imports=imports,
            class_info=class_info,
            current_file_content=content,
            depth=0,
            visited=set(),
            param_context=initial_context
        )

        step['resolution_tree'] = resolution_tree
        step['atomic_actions'] = self._extract_atomic_actions(resolution_tree)
        step['bdd_steps'] = self._generate_bdd_from_actions(
            resolution_tree, parameters
        )

        return step

    def _resolve_method_tree(self, method_name: str, parameters: List,
                             methods: Dict, imports: List, class_info: Dict,
                             current_file_content: str, depth: int,
                             visited: Set[str], param_context: Dict = None,
                             original_param_names: List[str] = None) -> Dict:
        """
        Recursively resolve a method to build a complete resolution tree.

        Resolution order:
        1. Skip logging/print methods (no need to resolve)
        2. Check if it's an atomic action (immediate resolution)
        3. Look in current file's methods
        4. Look in base class chain
        5. Look in imported helper classes
        """
        # Prevent infinite recursion
        if depth > 10 or method_name in visited:
            return {
                'method_name': method_name,
                'resolved': False,
                'reason': 'max_depth_or_circular',
                'depth': depth
            }

        visited.add(method_name)

        # FIRST: Skip logging/print methods - no need to resolve or include in tree
        if self._should_skip_bdd_generation(method_name):
            return {
                'method_name': method_name,
                'type': 'skipped',
                'reason': 'logging_or_debug_method',
                'resolved': True,
                'depth': depth,
                'skip_bdd': True
            }

        # SECOND: Check if this is an atomic action - most important check
        if method_name in self.ATOMIC_ACTIONS:
            # Use original param names if available, otherwise use resolved params
            param_names = original_param_names if original_param_names else parameters
            return {
                'method_name': method_name,
                'type': 'atomic',
                'parameters': parameters,
                'original_param_names': param_names,
                'depth': depth,
                'resolved': True,
                'source': 'atomic_action',
                'bdd_action': self._map_atomic_to_bdd(method_name, parameters, param_names)
            }

        # SECOND: Try to find the method in current file
        if method_name in methods:
            method_info = methods[method_name]
            return self._resolve_method_body(
                method_name, method_info, parameters, methods,
                imports, class_info, current_file_content, depth, visited,
                param_context=param_context
            )

        # THIRD: Try to find in base class chain
        base_resolution = self._resolve_in_base_class_chain(
            method_name, parameters, class_info, imports, depth, visited
        )
        if base_resolution and base_resolution.get('resolved'):
            return base_resolution

        # FOURTH: Try to find in helper/utility classes from imports
        for imp in imports:
            class_name = imp.get('class_name', '')
            if class_name and class_name.lower().endswith(('helper', 'utils', 'util')):
                helper_file = self._get_file_path_for_class(imp)
                if helper_file and os.path.exists(helper_file):
                    helper_result = self.parse_file(helper_file)
                    if helper_result.get('success'):
                        helper_methods = helper_result.get('methods', {})
                        if method_name in helper_methods:
                            result = self._resolve_method_body(
                                method_name, helper_methods[method_name], parameters,
                                helper_methods, helper_result.get('imports', []),
                                helper_result.get('class_info', {}),
                                helper_result.get('content', ''), depth, visited
                            )
                            result['source'] = f'helper:{class_name}'
                            return result

        # Method not found - might be external or framework method
        return {
            'method_name': method_name,
            'resolved': False,
            'reason': 'not_found',
            'depth': depth,
            'parameters': parameters
        }

    def _resolve_method_body(self, method_name: str, method_info: Dict,
                             parameters: List, methods: Dict, imports: List,
                             class_info: Dict, current_file_content: str,
                             depth: int, visited: Set[str],
                             param_context: Dict = None) -> Dict:
        """
        Resolve a method body to find all nested calls.

        Args:
            param_context: Dict mapping formal parameter names to actual values
        """
        body = method_info.get('body', '')
        nested_calls = self._extract_method_calls_from_body(body)

        # Build parameter mapping for this method (formal param -> actual value)
        method_params = method_info.get('parameters', [])
        local_param_context = param_context.copy() if param_context else {}

        # Map formal parameters to actual values passed to this method
        for i, formal_param in enumerate(method_params):
            # Extract just the parameter name (remove type)
            param_name = formal_param.split()[-1].strip() if formal_param else ''
            if param_name and i < len(parameters):
                actual_value = parameters[i]
                # Resolve through parent context if needed
                if param_context and actual_value in param_context:
                    actual_value = param_context[actual_value]
                local_param_context[param_name] = actual_value

        resolved_calls = []
        for call in nested_calls:
            call_name = call['method_name']
            call_params = call.get('parameters', [])
            prefix = call.get('prefix')

            # Substitute parameters with actual values from context
            # Returns list of dicts: [{'original': 'name', 'resolved': 'value'}, ...]
            resolved_params_info = self._substitute_params(call_params, local_param_context)
            # Extract just the resolved values for method resolution
            resolved_params = [p['resolved'] if isinstance(p, dict) else p for p in resolved_params_info]
            # Keep original names for BDD generation
            original_param_names = [p['original'] if isinstance(p, dict) else p for p in resolved_params_info]

            if prefix:
                # Method called on an object (e.g., reportHelper.selectDropdown)
                resolved_call = self._resolve_prefixed_method(
                    prefix, call_name, resolved_params, imports, depth + 1, visited,
                    param_context=local_param_context,
                    original_param_names=original_param_names
                )
            else:
                # Method without prefix - could be in current class or base
                resolved_call = self._resolve_method_tree(
                    call_name, resolved_params, methods, imports, class_info,
                    current_file_content, depth + 1, visited.copy(),
                    param_context=local_param_context,
                    original_param_names=original_param_names
                )

            resolved_calls.append(resolved_call)

        return {
            'method_name': method_name,
            'type': 'composite',
            'resolved': True,
            'depth': depth,
            'parameters': parameters,
            'method_body': body,
            'nested_calls': resolved_calls,
            'source': 'current_file'
        }

    def _resolve_prefixed_method(self, prefix: str, method_name: str,
                                  parameters: List, imports: List,
                                  depth: int, visited: Set[str],
                                  current_class_info: Dict = None,
                                  current_methods: Dict = None,
                                  param_context: Dict = None,
                                  original_param_names: List[str] = None) -> Dict:
        """
        Resolve a method called on an object (e.g., helper.method()).

        Resolution order (CHANGED: prioritize actual implementation over ATOMIC_ACTIONS):
        0. Skip logging/print methods (no need to resolve)
        1. Try to find the class from imports and resolve method implementation
        2. Try common member variable naming patterns
        3. Try common class locations based on prefix name
        4. ONLY if method implementation not found, fall back to ATOMIC_ACTIONS
        """
        # STEP 0: Skip logging/print methods - no need to resolve or include
        if self._should_skip_bdd_generation(method_name, prefix):
            return {
                'method_name': method_name,
                'prefix': prefix,
                'type': 'skipped',
                'reason': 'logging_or_debug_method',
                'resolved': True,
                'depth': depth,
                'skip_bdd': True
            }

        # STEP 1: Try to find the class for this prefix from imports
        helper_class = self._find_class_for_prefix(prefix, imports)

        # STEP 2: If not found in imports, try common member variable naming patterns
        if not helper_class:
            helper_class = self._find_class_for_member_variable(prefix, imports)

        # STEP 3: If class found, try to load and parse it
        if helper_class:
            helper_file = self._get_file_path_for_class(helper_class)
            if not helper_file or not os.path.exists(helper_file):
                # Try alternative locations
                helper_file = self._find_file_by_class_name(helper_class.get('class_name', ''))

            if helper_file and os.path.exists(helper_file):
                helper_result = self.parse_file(helper_file)
                if helper_result.get('success'):
                    resolution = self._resolve_in_parsed_file(
                        method_name, parameters, helper_result, prefix, depth, visited,
                        param_context=param_context
                    )
                    # If method was found and resolved, return it
                    if resolution.get('resolved'):
                        return resolution

        # STEP 4: Try to find in common locations based on prefix name
        if not helper_class:
            helper_file = self._find_file_by_prefix_name(prefix)
            if helper_file and os.path.exists(helper_file):
                helper_result = self.parse_file(helper_file)
                if helper_result.get('success'):
                    resolution = self._resolve_in_parsed_file(
                        method_name, parameters, helper_result, prefix, depth, visited,
                        param_context=param_context
                    )
                    # If method was found and resolved, return it
                    if resolution.get('resolved'):
                        return resolution

        # STEP 5: FALLBACK - Only check ATOMIC_ACTIONS if we couldn't find the actual implementation
        # This handles framework-level methods like click(), type(), etc. that may not have
        # source code available in the project
        if method_name in self.ATOMIC_ACTIONS:
            # Use original param names if available
            param_names = original_param_names if original_param_names else parameters
            return {
                'method_name': method_name,
                'type': 'atomic',
                'prefix': prefix,
                'parameters': parameters,
                'original_param_names': param_names,
                'depth': depth,
                'resolved': True,
                'source': 'atomic_action_fallback',
                'bdd_action': self._map_atomic_to_bdd(method_name, parameters, param_names)
            }

        # Method not found anywhere
        return {
            'method_name': method_name,
            'prefix': prefix,
            'resolved': False,
            'reason': 'method_not_found',
            'depth': depth,
            'parameters': parameters
        }

    def _resolve_in_parsed_file(self, method_name: str, parameters: List,
                                 parsed_result: Dict, prefix: str,
                                 depth: int, visited: Set[str],
                                 param_context: Dict = None) -> Dict:
        """
        Resolve a method within a parsed file, including its base class chain.
        """
        helper_methods = parsed_result.get('methods', {})
        helper_imports = parsed_result.get('imports', [])
        helper_class_info = parsed_result.get('class_info', {})
        helper_content = parsed_result.get('content', '')

        # Extract class fields from the helper class (including locators)
        helper_fields = self._extract_class_fields(helper_content)

        # Merge helper fields into param context
        merged_context = param_context.copy() if param_context else {}
        merged_context.update(helper_fields)

        # Check if method is in this class
        if method_name in helper_methods:
            result = self._resolve_method_body(
                method_name, helper_methods[method_name], parameters,
                helper_methods, helper_imports, helper_class_info,
                helper_content, depth, visited,
                param_context=merged_context
            )
            result['prefix'] = prefix
            result['source'] = f'class:{helper_class_info.get("name", prefix)}'
            return result

        # If not found, search in the base class chain of this helper
        base_resolution = self._resolve_in_base_class_chain(
            method_name, parameters, helper_class_info, helper_imports, depth, visited
        )
        if base_resolution and base_resolution.get('resolved'):
            base_resolution['prefix'] = prefix
            return base_resolution

        return {
            'method_name': method_name,
            'prefix': prefix,
            'resolved': False,
            'reason': 'method_not_in_class',
            'depth': depth
        }

    def _find_class_for_member_variable(self, prefix: str, imports: List[Dict]) -> Optional[Dict]:
        """
        Find class for common member variable naming patterns.

        Common patterns:
        - testBase -> CoreTestBase or BaseTestCase
        - reportHelper -> ReportHelper
        - dataMartHelper -> DataMartHelper
        - locators/locator -> Locators
        """
        # Common member variable to class mappings
        common_mappings = {
            'testbase': ['CoreTestBase', 'BaseTestCase', 'AbstractBaseTest'],
            'base': ['CoreTestBase', 'BaseTestCase', 'AbstractBaseTest'],
            'locators': ['Locators'],
            'locator': ['Locators'],
        }

        prefix_lower = prefix.lower()

        # Check common mappings
        if prefix_lower in common_mappings:
            for class_name in common_mappings[prefix_lower]:
                for imp in imports:
                    if imp.get('class_name') == class_name:
                        return imp

        # Try to match by removing common suffixes/prefixes
        # e.g., reportHelper -> ReportHelper
        potential_class_name = prefix[0].upper() + prefix[1:]
        for imp in imports:
            if imp.get('class_name') == potential_class_name:
                return imp

        # Try with "Helper" suffix
        if not prefix_lower.endswith('helper'):
            potential_class_name = prefix[0].upper() + prefix[1:] + 'Helper'
            for imp in imports:
                if imp.get('class_name') == potential_class_name:
                    return imp

        return None

    def _find_file_by_prefix_name(self, prefix: str) -> Optional[str]:
        """
        Find a Java file based on a prefix/variable name.

        Searches common locations for the class file.
        """
        # Convert prefix to potential class name
        class_name = prefix[0].upper() + prefix[1:]

        # Search for the file recursively in base_path
        found_file = self._recursive_find_java_file(class_name)
        if found_file:
            return found_file

        # Also try with "Helper" suffix
        if not class_name.endswith('Helper'):
            helper_name = class_name + 'Helper'
            found_file = self._recursive_find_java_file(helper_name)
            if found_file:
                return found_file

        return None

    def _recursive_find_java_file(self, class_name: str, max_depth: int = 10) -> Optional[str]:
        """
        Recursively search for a Java file by class name.
        """
        target_filename = f'{class_name}.java'

        for root, dirs, files in os.walk(self.base_path):
            # Limit search depth
            depth = root.replace(self.base_path, '').count(os.sep)
            if depth > max_depth:
                continue

            if target_filename in files:
                return os.path.join(root, target_filename)

        return None

    def _find_file_by_class_name(self, class_name: str) -> Optional[str]:
        """
        Find a Java file by class name using recursive search.
        """
        if not class_name:
            return None

        # Use recursive search
        return self._recursive_find_java_file(class_name)

    def _resolve_in_base_class_chain(self, method_name: str, parameters: List,
                                      class_info: Dict, imports: List,
                                      depth: int, visited: Set[str]) -> Optional[Dict]:
        """
        Resolve a method by searching the base class chain.

        Resolution order:
        1. First check if it's an atomic action (no need to search further)
        2. Look in the direct base class
        3. If not found, recursively search the base class's base class
        """
        # First check if it's an atomic action
        if method_name in self.ATOMIC_ACTIONS:
            return {
                'method_name': method_name,
                'type': 'atomic',
                'parameters': parameters,
                'depth': depth,
                'resolved': True,
                'source': 'atomic_action',
                'bdd_action': self._map_atomic_to_bdd(method_name, parameters)
            }

        base_class = class_info.get('extends', '')
        if not base_class:
            return None

        # Find and parse the base class - try multiple methods
        base_file = self._get_file_path_for_class_name(base_class, imports)

        # If not found via imports, try common locations
        if not base_file or not os.path.exists(base_file):
            base_file = self._find_file_by_class_name(base_class)

        if not base_file or not os.path.exists(base_file):
            # Log for debugging
            print(f"[DEBUG] Could not find base class file for: {base_class}")
            return None

        # Check cache first
        if base_file in self._parsed_files_cache:
            base_result = self._parsed_files_cache[base_file]
        else:
            base_result = self.parse_file(base_file)
            if base_result.get('success'):
                self._parsed_files_cache[base_file] = base_result

        if not base_result.get('success'):
            return None

        base_methods = base_result.get('methods', {})
        base_imports = base_result.get('imports', [])
        base_class_info = base_result.get('class_info', {})

        if method_name in base_methods:
            result = self._resolve_method_body(
                method_name, base_methods[method_name], parameters,
                base_methods, base_imports, base_class_info,
                base_result.get('content', ''), depth, visited
            )
            result['source'] = f'base_class:{base_class}'
            return result

        # Recursively check the base class's base class
        return self._resolve_in_base_class_chain(
            method_name, parameters, base_class_info, base_imports, depth, visited
        )

    def _extract_method_calls_from_body(self, body: str) -> List[Dict]:
        """
        Extract all method calls from a method body.
        """
        calls = []

        # Pattern to match method calls: optional_prefix.methodName(params)
        pattern = r'(?:(\w+)\.)?(\w+)\s*\(([^)]*)\)'

        for match in re.finditer(pattern, body):
            prefix = match.group(1)
            method_name = match.group(2)
            params_str = match.group(3)

            # Skip keywords and common patterns
            if method_name in ['if', 'for', 'while', 'switch', 'try', 'catch',
                               'new', 'return', 'throw', 'super', 'this']:
                continue

            # Parse parameters
            params = self._parse_parameters(params_str)

            calls.append({
                'method_name': method_name,
                'prefix': prefix,
                'parameters': params,
                'raw': match.group(0)
            })

        return calls

    def _parse_parameters(self, params_str: str) -> List[str]:
        """
        Parse parameter string into list of parameter values.
        """
        if not params_str.strip():
            return []

        params = []
        current_param = []
        depth = 0
        in_string = False
        string_char = None

        for char in params_str:
            if char in '"\'':
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False

            if not in_string:
                if char == '(':
                    depth += 1
                elif char == ')':
                    depth -= 1
                elif char == ',' and depth == 0:
                    param = ''.join(current_param).strip()
                    if param:
                        params.append(param)
                    current_param = []
                    continue

            current_param.append(char)

        # Add last parameter
        param = ''.join(current_param).strip()
        if param:
            params.append(param)

        return params

    def _substitute_params(self, params: List[str], context: Dict) -> List[str]:
        """
        Substitute parameter names with actual values from the context.
        Returns a list of dicts with both original name and resolved value.

        Args:
            params: List of parameter strings (may include variable names)
            context: Dict mapping variable names to their actual values

        Returns:
            List of dicts: [{'original': 'varName', 'resolved': 'actualValue'}, ...]
        """
        if not context:
            # Return as dict format even when no context
            return [{'original': p.strip(), 'resolved': p.strip()} for p in params]

        substituted = []
        for param in params:
            param = param.strip()
            # If the param is a simple variable name in the context, substitute it
            if param in context:
                substituted.append({
                    'original': param,
                    'resolved': context[param]
                })
            else:
                # Check if it's a complex expression containing variables
                # For now, just return as-is
                substituted.append({
                    'original': param,
                    'resolved': param
                })
        return substituted

    def _map_atomic_to_bdd(self, action: str, parameters: List[str],
                           original_param_names: List[str] = None) -> Dict:
        """
        Map an atomic action to a BDD step.
        For variable parameters, uses <param_name> placeholders with parameter tables below.
        For literal values, uses the actual value directly in the statement.

        Args:
            action: The atomic action name (e.g., 'click', 'type')
            parameters: The resolved parameter values
            original_param_names: The original variable names before resolution
        """
        bdd_mappings = {
            'click': {
                'type': 'When',
                'template': 'the user clicks on {element}'
            },
            'type': {
                'type': 'When',
                'template': 'the user enters "{value}" in the {element} field'
            },
            'clearAndType': {
                'type': 'When',
                'template': 'the user clears and enters "{value}" in the {element} field'
            },
            'selectByVisibleText': {
                'type': 'When',
                'template': 'the user selects "{value}" from the {element} dropdown'
            },
            'selectFromDropdown': {
                'type': 'When',
                'template': 'the user selects "{value}" from the {element} dropdown'
            },
            'waitForElementVisible': {
                'type': 'And',
                'template': 'the user waits for {element} to be visible'
            },
            'waitForPageLoad': {
                'type': 'And',
                'template': 'the page finishes loading'
            },
            'getText': {
                'type': 'When',
                'template': 'the user reads the text from {element}'
            },
            'scrollToElement': {
                'type': 'When',
                'template': 'the user scrolls to {element}'
            },
            'hoverOverElement': {
                'type': 'When',
                'template': 'the user hovers over {element}'
            },
            'isElementDisplayed': {
                'type': 'Then',
                'template': 'the {element} should be displayed'
            },
            'openWebsite': {
                'type': 'Given',
                'template': 'the user navigates to {url}'
            },
            'open': {
                'type': 'Given',
                'template': 'the user navigates to {url}'
            },
            'openUrl': {
                'type': 'Given',
                'template': 'the user navigates to {url}'
            },
            'navigateTo': {
                'type': 'Given',
                'template': 'the user navigates to {url}'
            },
            'verifyElementDisplayed': {
                'type': 'Then',
                'template': 'the {element} should be displayed'
            },
            'verifyGoogleHomePageDisplayed': {
                'type': 'Then',
                'template': 'the Google homepage should be displayed'
            },
            'handleCookieConsentIfPresent': {
                'type': 'And',
                'template': 'the user handles cookie consent if present'
            },
            'clickSearchInput': {
                'type': 'When',
                'template': 'the user clicks on the search input'
            },
            'clearAndEnterSearchText': {
                'type': 'When',
                'template': 'the user enters {text} in the search box'
            },
            'clickSearchButton': {
                'type': 'When',
                'template': 'the user clicks the search button'
            },
            'waitForSearchResultsToLoad': {
                'type': 'And',
                'template': 'the user waits for search results to load'
            },
            'verifySearchResultsContainerDisplayed': {
                'type': 'Then',
                'template': 'the search results container should be displayed'
            },
            'verifyResultStatsDisplayed': {
                'type': 'Then',
                'template': 'the result statistics should be displayed'
            },
            'getSearchResultCount': {
                'type': 'When',
                'template': 'the user gets the search result count'
            },
            'getSearchResultElements': {
                'type': 'When',
                'template': 'the user retrieves the search result elements'
            }
        }

        mapping = bdd_mappings.get(action, {
            'type': 'When',
            'template': f'the user performs {action}'
        })

        template = mapping['template']

        # Use original param names if provided, otherwise fall back to extracting from resolved values
        orig_names = original_param_names if original_param_names else []

        # Extract parameter names (from original) and actual values (from resolved)
        param_name_1 = None  # Original variable name for placeholder like <searchInputBox>
        param_name_2 = None
        actual_value_1 = None  # Actual resolved value for the table
        actual_value_2 = None
        has_variable_param = False  # Track if parameter is a variable (not literal)

        if parameters:
            if len(parameters) >= 1:
                # Use original name if available, otherwise extract from resolved value
                if len(orig_names) >= 1 and orig_names[0]:
                    param_name_1 = orig_names[0]
                    # If original name differs from resolved, it's a variable
                    if orig_names[0] != parameters[0]:
                        has_variable_param = True
                else:
                    param_name_1 = self._get_param_name(parameters[0])
                    # Check if it's a variable (not a literal string)
                    if not parameters[0].startswith('"') and not parameters[0].startswith("'"):
                        has_variable_param = True
                actual_value_1 = self._extract_actual_param_value(parameters[0])

            if len(parameters) >= 2:
                if len(orig_names) >= 2 and orig_names[1]:
                    param_name_2 = orig_names[1]
                    if orig_names[1] != parameters[1]:
                        has_variable_param = True
                else:
                    param_name_2 = self._get_param_name(parameters[1])
                    if not parameters[1].startswith('"') and not parameters[1].startswith("'"):
                        has_variable_param = True
                actual_value_2 = self._extract_actual_param_value(parameters[1])

        # Replace placeholders in statement
        statement = template
        if param_name_1:
            if has_variable_param:
                # Use <param_name> format for variable parameters
                display_value = f'<{param_name_1}>'
            else:
                # Use actual value for literal strings
                display_value = actual_value_1 if actual_value_1 else param_name_1
            statement = statement.replace('{element}', display_value)
            statement = statement.replace('{url}', display_value)
            statement = statement.replace('{text}', display_value)
        if param_name_2:
            if has_variable_param:
                display_value = f'<{param_name_2}>'
            else:
                display_value = actual_value_2 if actual_value_2 else param_name_2
            statement = statement.replace('{value}', display_value)

        # Remove unfilled placeholders or replace with generic terms
        statement = statement.replace('{element}', 'the element')
        statement = statement.replace('{url}', 'the URL')
        statement = statement.replace('{text}', 'text')
        statement = statement.replace('{value}', 'a value')

        # Build result
        result = {
            'type': mapping['type'],
            'statement': statement,
            'action': action,
            'raw_parameters': parameters
        }

        # Build parameter table for Cucumber Examples format
        # Only include table if there are variable parameters with resolved values
        if has_variable_param and parameters:
            param_table = self._build_parameter_table_with_names(
                param_name_1, actual_value_1, param_name_2, actual_value_2
            )
            if param_table:
                result['parameter_table'] = param_table

        return result

    def _build_parameter_table_with_names(self, param_name_1: str, actual_value_1: str,
                                           param_name_2: str, actual_value_2: str) -> Dict:
        """
        Build a parameter table with headers matching the <param> placeholders
        and rows containing the actual resolved values.

        Format:
        | index | url                    |
        | 1     | https://www.google.com |
        """
        headers = ['index']
        row_values = ['1']

        # Add first parameter if we have both name and value
        if param_name_1 and actual_value_1:
            # Skip TestStep enum parameters
            if 'TestStep' not in param_name_1 and 'TestStep' not in str(actual_value_1):
                # Clean up actual value (remove quotes if present)
                clean_value = actual_value_1
                if clean_value.startswith('"') and clean_value.endswith('"'):
                    clean_value = clean_value[1:-1]
                headers.append(param_name_1)
                row_values.append(clean_value)

        # Add second parameter if we have both name and value
        if param_name_2 and actual_value_2:
            if 'TestStep' not in param_name_2 and 'TestStep' not in str(actual_value_2):
                clean_value = actual_value_2
                if clean_value.startswith('"') and clean_value.endswith('"'):
                    clean_value = clean_value[1:-1]
                headers.append(param_name_2)
                row_values.append(clean_value)

        # Only return table if we have meaningful parameters (more than just index)
        if len(headers) > 1:
            return {
                'headers': headers,
                'rows': [row_values]
            }

        return None

    def _build_parameter_table(self, parameters: List[str]) -> Dict:
        """
        Build a parameter table in Cucumber Examples format.

        Shows the parameter name (variable name) as header and actual value in row.
        Example: if url parameter has value "https://www.google.com"
        {
            'headers': ['index', 'url'],
            'rows': [['1', 'https://www.google.com']]
        }
        """
        headers = ['index']
        row_values = ['1']

        # Add parameters - use variable name as header, actual value in row
        if parameters:
            for i, param in enumerate(parameters):
                param = param.strip()
                # Skip if parameter is empty
                if not param:
                    continue

                # Get the parameter/variable name for header
                param_name = self._get_param_name(param)

                # Get the actual resolved value
                actual_value = self._extract_actual_param_value(param)

                # Skip if it's a TestStep enum or the value is same as name (unresolved)
                if 'TestStep' in param or 'LocalConstants.TestStep' in param:
                    continue

                # Clean up the actual value (remove quotes if present)
                if actual_value.startswith('"') and actual_value.endswith('"'):
                    actual_value = actual_value[1:-1]

                headers.append(param_name)
                row_values.append(actual_value)

        # Only return table if we have meaningful parameters (more than just index)
        if len(headers) > 1:
            return {
                'headers': headers,
                'rows': [row_values]
            }

        return None

    def _get_param_name(self, param: str) -> str:
        """
        Extract the parameter/variable name from a parameter string.
        Returns the original variable name, not the resolved value.
        """
        param = param.strip()

        # Handle By.xxx locator values - these are resolved values, not variable names
        # For By locators, extract a meaningful name from the locator value
        if param.startswith('By.'):
            match = re.match(r'By\.(\w+)\s*\(\s*"([^"]+)"\s*\)', param)
            if match:
                locator_type = match.group(1)
                locator_value = match.group(2)
                # For id and name locators, use the value as the parameter name
                if locator_type in ('id', 'name'):
                    return locator_value
                # For xpath, try to extract a meaningful name from the selector
                elif locator_type == 'xpath':
                    # Try to find @id or @name in xpath
                    id_match = re.search(r"@id=['\"]([^'\"]+)['\"]", locator_value)
                    if id_match:
                        return id_match.group(1)
                    name_match = re.search(r"@name=['\"]([^'\"]+)['\"]", locator_value)
                    if name_match:
                        return name_match.group(1)
                    # Use 'element' as fallback
                    return 'element'
                return 'element'
            return 'element'

        # Handle string literals - these are values, not names
        if param.startswith('"') and param.endswith('"'):
            return 'value'

        # Handle locator references like locator.searchInput -> searchInput
        if 'locator.' in param.lower() or 'locators.' in param.lower():
            match = re.search(r'locator[s]?\.(\w+)', param, re.IGNORECASE)
            if match:
                return match.group(1)

        # Handle constant references like LocalConstants.GOOGLE_URL -> GOOGLE_URL
        if 'LocalConstants.' in param:
            parts = param.split('.')
            return parts[-1]

        # Return as-is for simple variable names
        return param

    def _extract_actual_param_value(self, param: str) -> str:
        """
        Extract the actual value from a parameter.
        Handles string literals, constants, By locators, and variable references.
        """
        if not param:
            return ''

        param = param.strip()

        # Handle string literals
        if param.startswith('"') and param.endswith('"'):
            return param[1:-1]
        if param.startswith("'") and param.endswith("'"):
            return param[1:-1]

        # Handle By locator values (resolved from class fields)
        # e.g., By.name("q") -> "q" (name), By.xpath("//...") -> xpath selector
        if param.startswith('By.'):
            # Extract the locator value from By.xxx("value")
            match = re.match(r'By\.(\w+)\s*\(\s*"([^"]+)"\s*\)', param)
            if match:
                locator_type = match.group(1)
                locator_value = match.group(2)
                # For id and name, just return the value as it's readable
                if locator_type in ('id', 'name', 'className', 'tagName'):
                    return locator_value
                # For xpath/css, return a shortened version
                elif len(locator_value) > 50:
                    return locator_value[:47] + '...'
                return locator_value
            return param

        # Handle constant references like LocalConstants.GOOGLE_URL
        if 'LocalConstants.' in param:
            # Map known constants to their values
            constant_values = {
                'LocalConstants.GOOGLE_URL': 'https://www.google.com',
                'LocalConstants.GOOGLE_IMAGES_URL': 'https://images.google.com',
                'LocalConstants.DEFAULT_SEARCH_KEYWORD': 'Selenium WebDriver',
            }
            return constant_values.get(param, param)

        # Handle locator references
        if 'locator.' in param.lower() or 'locators.' in param.lower():
            match = re.search(r'locator[s]?\.(\w+)', param, re.IGNORECASE)
            if match:
                return match.group(1)

        # Return as-is for other cases
        return param

    def _extract_element_name(self, param: str) -> str:
        """
        Extract a readable element name from a locator parameter.
        """
        # Handle locator references
        if 'locator.' in param or 'locators.' in param:
            # Extract the locator name: locator.newReportButton -> "New Report" button
            match = re.search(r'locator[s]?\.(\w+)', param)
            if match:
                name = match.group(1)
                # Convert camelCase to readable
                readable = re.sub(r'([A-Z])', r' \1', name).strip()
                return f'the "{readable}"'

        # Handle string literals
        if param.startswith('"') or param.startswith("'"):
            return param.strip('"\'')

        return param

    def _extract_value(self, param: str) -> str:
        """
        Extract a readable value from a parameter.
        """
        # Handle string literals
        if param.startswith('"') or param.startswith("'"):
            return param.strip('"\'')

        # Handle variable references
        return f'{{{param}}}'

    def _extract_atomic_actions(self, resolution_tree: Dict) -> List[Dict]:
        """
        Extract all atomic actions from a resolution tree.
        Skips logging/debug methods that should not generate BDD steps.
        Recursively extracts actions from nested calls.
        """
        actions = []

        method_name = resolution_tree.get('method_name', '')
        prefix = resolution_tree.get('prefix', '')
        method_type = resolution_tree.get('type', '')

        # Skip logging and debug methods
        if self._should_skip_bdd_generation(method_name, prefix):
            return actions

        if method_type == 'atomic':
            actions.append({
                'action': method_name,
                'parameters': resolution_tree.get('parameters', []),
                'bdd': resolution_tree.get('bdd_action')
            })
        elif method_type == 'composite':
            # For composite methods, recursively extract actions from nested calls
            for call in resolution_tree.get('nested_calls', []):
                actions.extend(self._extract_atomic_actions(call))

        return actions

    def _should_skip_bdd_generation(self, method_name: str, prefix: str = '') -> bool:
        """
        Check if a method should be skipped from BDD generation.
        Returns True for logging, debug, and reporting methods.

        Args:
            method_name: The method name (e.g., 'println')
            prefix: The prefix/object (e.g., 'out' for System.out.println)
        """
        if not method_name:
            return True

        # Check against explicit skip list
        if method_name in self.SKIP_BDD_GENERATION:
            return True

        method_lower = method_name.lower()
        prefix_lower = (prefix or '').lower()

        # Skip any method containing 'log' (case-insensitive)
        if 'log' in method_lower:
            return True

        # Skip System.out.println patterns (out.println, out.print, err.println)
        if prefix_lower in ('out', 'err', 'system'):
            return True

        # Skip print methods regardless of prefix
        if method_lower in ('println', 'print', 'printf'):
            return True

        return False

    def _generate_bdd_from_actions(self, resolution_tree: Dict,
                                    step_parameters: List) -> List[Dict]:
        """
        Generate BDD steps from the resolution tree.
        """
        bdd_steps = []
        atomic_actions = self._extract_atomic_actions(resolution_tree)

        for action in atomic_actions:
            if action.get('bdd'):
                bdd_steps.append(action['bdd'])

        return bdd_steps

    # =========================================================================
    # Helper methods for class and import resolution
    # =========================================================================

    def _extract_class_fields(self, content: str) -> Dict[str, str]:
        """
        Extract class field declarations and their initial values.

        Handles patterns like:
        - private String searchKeyword = "Selenium WebDriver";
        - private String googleUrl = "https://www.google.com";
        - private int topResultsToVerify = 10;
        - private By searchInputBox = By.name("q");
        - private By acceptCookiesButton = By.xpath("//button[...]");

        Returns:
            Dict mapping field names to their string values
        """
        fields = {}

        # Pattern for field declarations with string literal values
        # Handles: private/protected/public [static] [final] Type fieldName = "value";
        string_field_pattern = r'(?:private|protected|public)\s+(?:static\s+)?(?:final\s+)?(?:String|int|Integer|long|Long|double|Double|boolean|Boolean)\s+(\w+)\s*=\s*"([^"]+)"\s*;'
        for match in re.finditer(string_field_pattern, content):
            field_name = match.group(1)
            field_value = f'"{match.group(2)}"'
            fields[field_name] = field_value

        # Pattern for numeric field values
        numeric_field_pattern = r'(?:private|protected|public)\s+(?:static\s+)?(?:final\s+)?(?:int|Integer|long|Long|double|Double)\s+(\w+)\s*=\s*(\d+(?:\.\d+)?)\s*;'
        for match in re.finditer(numeric_field_pattern, content):
            field_name = match.group(1)
            field_value = match.group(2)
            fields[field_name] = field_value

        # Pattern for boolean field values
        bool_field_pattern = r'(?:private|protected|public)\s+(?:static\s+)?(?:final\s+)?(?:boolean|Boolean)\s+(\w+)\s*=\s*(true|false)\s*;'
        for match in re.finditer(bool_field_pattern, content):
            field_name = match.group(1)
            field_value = match.group(2)
            fields[field_name] = field_value

        # Pattern for By locator field values (Selenium locators)
        # Handles: private By fieldName = By.xpath("..."); or By.id("...") or By.name("...") etc.
        by_field_pattern = r'(?:private|protected|public)\s+(?:static\s+)?(?:final\s+)?By\s+(\w+)\s*=\s*By\.(\w+)\s*\(\s*"([^"]+)"\s*\)\s*;'
        for match in re.finditer(by_field_pattern, content):
            field_name = match.group(1)
            locator_type = match.group(2)  # xpath, id, name, css, etc.
            locator_value = match.group(3)
            # Store as formatted locator string
            fields[field_name] = f'By.{locator_type}("{locator_value}")'

        return fields

    def _find_class_for_prefix(self, prefix: str, imports: List[Dict]) -> Optional[Dict]:
        """
        Find the class information for a given prefix from imports.
        """
        prefix_lower = prefix.lower()

        for imp in imports:
            class_name = imp.get('class_name', '')
            # Match exact name or camelCase convention
            if class_name.lower() == prefix_lower:
                return imp
            if class_name[0].lower() + class_name[1:] == prefix:
                return imp

        return None

    def _get_file_path_for_class(self, class_info: Dict) -> Optional[str]:
        """
        Get the file path for a class based on its import information.

        Handles the case where base_path may already include part of the package path.
        For example:
        - base_path: newexamples/src/test/java/com/anhtester/projects
        - package: com.anhtester.projects.google.pages
        - Should result in: newexamples/src/test/java/com/anhtester/projects/google/pages/ClassName.java
        """
        package = class_info.get('package', '')
        class_name = class_info.get('class_name', '')

        if not package or not class_name:
            return None

        package_path = package.replace('.', os.sep)

        # Check if base_path already contains part of the package path
        # Find the common suffix of base_path and prefix of package_path
        base_path_normalized = self.base_path.replace('/', os.sep).replace('\\', os.sep)

        # Try to find where the package path overlaps with base_path
        # e.g., base_path ends with "com/anhtester/projects" and package starts with "com.anhtester.projects"
        package_parts = package.split('.')

        for i in range(len(package_parts)):
            partial_package = os.sep.join(package_parts[:i+1])
            if base_path_normalized.endswith(partial_package):
                # Found overlap - only append the remaining package parts
                remaining_path = os.sep.join(package_parts[i+1:])
                if remaining_path:
                    return os.path.join(self.base_path, remaining_path, f'{class_name}.java')
                else:
                    return os.path.join(self.base_path, f'{class_name}.java')

        # No overlap found - use full package path
        return os.path.join(self.base_path, package_path, f'{class_name}.java')

    def _get_file_path_for_class_name(self, class_name: str,
                                       imports: List[Dict]) -> Optional[str]:
        """
        Get the file path for a class name by searching imports.
        """
        for imp in imports:
            if imp.get('class_name') == class_name:
                return self._get_file_path_for_class(imp)

        # Use recursive search as fallback
        return self._recursive_find_java_file(class_name)

    # =========================================================================
    # Basic extraction methods (unchanged from original)
    # =========================================================================

    def _extract_class_info(self, content: str) -> Dict[str, str]:
        """Extract class declaration information."""
        class_info = {
            'name': '',
            'extends': '',
            'implements': [],
            'description': ''
        }

        class_pattern = r'(?:public\s+)?class\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+implements\s+([\w,\s]+))?'
        match = re.search(class_pattern, content)

        if match:
            class_info['name'] = match.group(1)
            class_info['extends'] = match.group(2) or ''
            if match.group(3):
                class_info['implements'] = [i.strip() for i in match.group(3).split(',')]

        # Extract JavaDoc
        javadoc_pattern = r'/\*\*\s*(.*?)\s*\*/'
        javadoc_match = re.search(javadoc_pattern, content, re.DOTALL)
        if javadoc_match:
            doc_lines = javadoc_match.group(1).split('\n')
            for line in doc_lines:
                cleaned = re.sub(r'^\s*\*\s*', '', line).strip()
                if cleaned and not cleaned.startswith('@'):
                    class_info['description'] = cleaned
                    break

        return class_info

    def _extract_imports(self, content: str) -> List[Dict[str, str]]:
        """Extract import statements."""
        imports = []
        import_pattern = r'import\s+([\w.]+);'

        for match in re.findall(import_pattern, content):
            parts = match.split('.')
            imports.append({
                'full_path': match,
                'class_name': parts[-1],
                'package': '.'.join(parts[:-1])
            })

        return imports

    def _extract_test_steps(self, content: str) -> List[Dict[str, Any]]:
        """Extract test steps from the runTest method."""
        test_steps = []

        # Find runTest method body
        run_test_pattern = r'void\s+runTest\s*\(\s*\)\s*\{([\s\S]*?)(?:\n\s{4}\}|\n\})'
        run_test_match = re.search(run_test_pattern, content)

        if run_test_match:
            run_test_body = run_test_match.group(1)

            # Find method calls with TestStep parameters
            step_pattern = r'(\w+)\s*\(\s*(?:LocalConstants\s*\.\s*)?TestStep\s*\.\s*(TESTSTEP\d+)'
            for match in re.finditer(step_pattern, run_test_body):
                method_name = match.group(1)
                step_id = match.group(2)

                # Get full call line for parameters
                line_start = run_test_body.rfind('\n', 0, match.start()) + 1
                line_end = run_test_body.find(';', match.end())
                full_call = run_test_body[line_start:line_end].strip()

                params = self._extract_call_parameters(full_call)

                test_steps.append({
                    'step_id': step_id,
                    'method_name': method_name,
                    'full_call': full_call,
                    'parameters': params
                })

        return test_steps

    def _extract_call_parameters(self, call_str: str) -> List[str]:
        """Extract parameters from a method call string."""
        paren_match = re.search(r'\((.*)\)', call_str, re.DOTALL)
        if paren_match:
            return self._parse_parameters(paren_match.group(1))
        return []

    def _extract_methods(self, content: str) -> Dict[str, Dict[str, Any]]:
        """Extract all method implementations."""
        methods = {}

        method_pattern = r'(?:(?:private|public|protected)\s+)?(?:static\s+)?(?:\w+(?:<[\w,\s]+>)?)\s+(\w+)\s*\(([^)]*)\)\s*\{'

        for match in re.finditer(method_pattern, content):
            method_name = match.group(1)
            params = match.group(2)

            if method_name in ['if', 'for', 'while', 'switch', 'try', 'catch']:
                continue

            body_start = match.end() - 1
            body = self._extract_body(content, body_start)

            methods[method_name] = {
                'name': method_name,
                'signature': f"{method_name}({params})",
                'parameters': [p.strip() for p in params.split(',') if p.strip()],
                'body': body,
                'line_number': content[:match.start()].count('\n') + 1
            }

        return methods

    def _extract_body(self, content: str, start_pos: int) -> str:
        """Extract method body by matching braces."""
        if content[start_pos] != '{':
            return ''

        depth = 0
        for i in range(start_pos, len(content)):
            if content[i] == '{':
                depth += 1
            elif content[i] == '}':
                depth -= 1
                if depth == 0:
                    return content[start_pos + 1:i].strip()

        return ''
