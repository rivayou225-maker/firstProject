"""
LLM Client Utility
Handles communication with LLM APIs for BDD generation.

=== LLM CONFIGURATION ===
The LLM settings are configured in config.py:
- LLM_API_KEY: Your API key
- LLM_MODEL: The model to use (e.g., gpt-4, claude-3-sonnet)
- LLM_API_BASE_URL: API endpoint URL

=== MOCK MODE ===
When LLM_API_KEY is not configured, the client operates in mock mode,
returning predefined responses for development and testing.
"""

import os
import json
from typing import Dict, Any, Optional
from config import LLM_API_KEY, LLM_MODEL, LLM_API_BASE_URL
from prompts.bdd_prompts import (
    BDD_GENERATION_PROMPT,
    FUNCTION_ANALYSIS_PROMPT,
    SHARED_FUNCTION_DETECTION_PROMPT
)


class LLMClient:
    """
    Client for interacting with LLM APIs.

    Supports OpenAI-compatible APIs and includes mock mode for development.
    """

    def __init__(self, api_key: str = None, model: str = None, base_url: str = None):
        """
        Initialize the LLM client.

        Args:
            api_key: LLM API key (defaults to config value)
            model: Model to use (defaults to config value)
            base_url: API base URL (defaults to config value)
        """
        self.api_key = api_key or LLM_API_KEY
        self.model = model or LLM_MODEL
        self.base_url = base_url or LLM_API_BASE_URL

        # Check if we should use mock mode
        self.mock_mode = self.api_key == 'your-api-key-here' or not self.api_key

        if self.mock_mode:
            print("LLM Client: Running in MOCK mode (configure LLM_API_KEY in config.py)")

    def generate_bdd(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate BDD feature content from parsed Java context.

        Args:
            context: Dictionary containing:
                - class_name: Name of the test class
                - class_description: Description from JavaDoc
                - test_steps: List of test steps with method info
                - methods: Dictionary of method implementations
                - java_content: Original Java source code

        Returns:
            Dictionary with:
                - success: boolean
                - content: Generated BDD feature content
                - tokens_used: (optional) Token usage info
        """
        if self.mock_mode:
            return self._mock_generate_bdd(context)

        try:
            # Prepare the prompt
            prompt = self._prepare_bdd_prompt(context)

            # Call LLM API
            response = self._call_llm(prompt)

            return {
                'success': True,
                'content': response.get('content', ''),
                'tokens_used': response.get('tokens_used')
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def analyze_function(self, function_name: str, function_body: str,
                         context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Analyze a function and generate corresponding BDD statements.

        Args:
            function_name: Name of the Java function
            function_body: Implementation code
            context: Additional context (nested calls, class info, etc.)

        Returns:
            Dictionary with analysis results and BDD mapping
        """
        if self.mock_mode:
            return self._mock_analyze_function(function_name, function_body)

        try:
            prompt = self._prepare_analysis_prompt(function_name, function_body, context)
            response = self._call_llm(prompt)

            return {
                'success': True,
                'analysis': response.get('content', ''),
                'bdd_statements': self._parse_bdd_from_response(response.get('content', ''))
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def detect_shared_function(self, function_name: str, function_body: str) -> Dict[str, Any]:
        """
        Use LLM to determine if a function is likely to be shared/reusable.

        Args:
            function_name: Name of the function
            function_body: Function implementation

        Returns:
            Dictionary with:
                - is_shared: boolean indicating if function appears shared
                - confidence: confidence score
                - reasoning: explanation of the determination
        """
        if self.mock_mode:
            return self._mock_detect_shared(function_name)

        try:
            prompt = self._prepare_shared_detection_prompt(function_name, function_body)
            response = self._call_llm(prompt)

            # Parse LLM response
            return self._parse_shared_detection_response(response.get('content', ''))

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _call_llm(self, prompt: str, system_prompt: str = None) -> Dict[str, Any]:
        """
        Make an API call to the LLM.

        === API INTEGRATION ===
        TODO: Implement actual API call based on your LLM provider.
        This implementation supports OpenAI-compatible APIs.
        """
        try:
            import requests

            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }

            payload = {
                'model': self.model,
                'messages': []
            }

            if system_prompt:
                payload['messages'].append({
                    'role': 'system',
                    'content': system_prompt
                })

            payload['messages'].append({
                'role': 'user',
                'content': prompt
            })

            response = requests.post(
                f'{self.base_url}/chat/completions',
                headers=headers,
                json=payload,
                timeout=60
            )

            response.raise_for_status()
            data = response.json()

            return {
                'success': True,
                'content': data['choices'][0]['message']['content'],
                'tokens_used': data.get('usage', {})
            }

        except ImportError:
            print("Warning: requests library not installed. Using mock mode.")
            return {'success': False, 'error': 'requests library not available'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _prepare_bdd_prompt(self, context: Dict[str, Any]) -> str:
        """
        Prepare the prompt for BDD generation.
        """
        class_name = context.get('class_name', 'UnknownTest')
        description = context.get('class_description', '')
        test_steps = context.get('test_steps', [])
        java_content = context.get('java_content', '')

        # Format test steps for the prompt
        steps_text = ""
        for step in test_steps:
            steps_text += f"\n- {step.get('step_id')}: {step.get('method_name')}"
            if step.get('parameters'):
                steps_text += f" (params: {', '.join(step.get('parameters', [])[:3])}...)"

        prompt = BDD_GENERATION_PROMPT.format(
            class_name=class_name,
            description=description,
            test_steps=steps_text,
            java_content=java_content[:5000]  # Limit content length
        )

        return prompt

    def _prepare_analysis_prompt(self, function_name: str, function_body: str,
                                  context: Optional[Dict]) -> str:
        """
        Prepare the prompt for function analysis.
        """
        return FUNCTION_ANALYSIS_PROMPT.format(
            function_name=function_name,
            function_body=function_body,
            context=json.dumps(context or {}, indent=2)
        )

    def _prepare_shared_detection_prompt(self, function_name: str, function_body: str) -> str:
        """
        Prepare the prompt for shared function detection.
        """
        return SHARED_FUNCTION_DETECTION_PROMPT.format(
            function_name=function_name,
            function_body=function_body
        )

    def _parse_bdd_from_response(self, response: str) -> list:
        """
        Parse BDD statements from LLM response.
        """
        statements = []

        # Look for Given/When/Then patterns
        for line in response.split('\n'):
            line = line.strip()
            if line.startswith(('Given', 'When', 'Then', 'And', 'But')):
                step_type = line.split()[0]
                statement = line[len(step_type):].strip()
                statements.append({
                    'type': step_type,
                    'statement': statement
                })

        return statements

    def _parse_shared_detection_response(self, response: str) -> Dict[str, Any]:
        """
        Parse the shared function detection response.
        """
        # Default values
        result = {
            'is_shared': False,
            'confidence': 50,
            'reasoning': response
        }

        # Try to extract structured data from response
        response_lower = response.lower()
        if 'yes' in response_lower or 'shared' in response_lower or 'reusable' in response_lower:
            result['is_shared'] = True
            result['confidence'] = 75

        if 'high confidence' in response_lower:
            result['confidence'] = 90
        elif 'low confidence' in response_lower:
            result['confidence'] = 40

        return result

    # =========================================================================
    # === MOCK IMPLEMENTATIONS ===
    # These are used when LLM API is not configured
    # =========================================================================

    def _mock_generate_bdd(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate mock BDD content for development.

        === MOCK DATA ===
        This returns predefined BDD content based on the class name.
        Replace with actual LLM integration for production use.
        """
        class_name = context.get('class_name', 'UnknownTest')
        test_steps = context.get('test_steps', [])

        # Generate feature content
        feature_content = f"""Feature: {self._class_name_to_feature(class_name)}
  As a user
  I want to perform {class_name.replace('_', ' ')} operations
  So that I can verify the functionality works correctly

  Background:
    Given the user is logged into the application
    And the user has necessary permissions

"""

        # Generate scenario from test steps
        feature_content += f"  @{class_name} @Regression\n"
        feature_content += f"  Scenario: {self._class_name_to_scenario(class_name)}\n"

        for step in test_steps:
            step_id = step.get('step_id', '')
            method_name = step.get('method_name', '')
            bdd_steps = self._method_to_bdd_steps(method_name)

            feature_content += f"    # {step_id}: {method_name}\n"
            for bdd_step in bdd_steps:
                feature_content += f"    {bdd_step}\n"
            feature_content += "\n"

        return {
            'success': True,
            'content': feature_content,
            'mock': True
        }

    def _mock_analyze_function(self, function_name: str, function_body: str) -> Dict[str, Any]:
        """
        Generate mock function analysis.

        === MOCK DATA ===
        """
        bdd_statements = self._method_to_bdd_steps(function_name)

        return {
            'success': True,
            'analysis': f'Analyzed function: {function_name}',
            'bdd_statements': [
                {'type': s.split()[0], 'statement': ' '.join(s.split()[1:])}
                for s in bdd_statements
            ],
            'mock': True
        }

    def _mock_detect_shared(self, function_name: str) -> Dict[str, Any]:
        """
        Generate mock shared function detection.

        === MOCK DATA ===
        """
        shared_indicators = ['click', 'select', 'type', 'verify', 'wait', 'scroll', 'navigate']

        is_shared = any(ind in function_name.lower() for ind in shared_indicators)

        return {
            'success': True,
            'is_shared': is_shared,
            'confidence': 80 if is_shared else 40,
            'reasoning': f"Function {'contains' if is_shared else 'does not contain'} common action patterns",
            'mock': True
        }

    def _class_name_to_feature(self, class_name: str) -> str:
        """Convert class name to feature title."""
        import re
        # Add spaces before capital letters
        spaced = re.sub(r'([A-Z])', r' \1', class_name).strip()
        # Remove numbers from the beginning
        spaced = re.sub(r'^\d+\s*', '', spaced)
        return spaced

    def _class_name_to_scenario(self, class_name: str) -> str:
        """Convert class name to scenario title."""
        return self._class_name_to_feature(class_name)

    def _method_to_bdd_steps(self, method_name: str) -> list:
        """Convert method name to BDD steps."""
        import re

        # Add spaces before capital letters
        words = re.sub(r'([A-Z])', r' \1', method_name).strip().lower()

        steps = []

        # Determine step types based on keywords
        if 'verify' in words or 'assert' in words or 'check' in words:
            steps.append(f"Then {words}")
        elif 'click' in words:
            steps.append(f"When the user {words}")
        elif 'select' in words:
            steps.append(f"When the user {words}")
        elif 'input' in words or 'type' in words or 'enter' in words:
            steps.append(f"When the user {words}")
        elif 'create' in words or 'add' in words or 'set' in words:
            steps.append(f"When the user {words}")
        elif 'navigate' in words or 'open' in words or 'go' in words:
            steps.append(f"Given the user {words}")
        else:
            steps.append(f"When the user performs {words}")

        return steps
