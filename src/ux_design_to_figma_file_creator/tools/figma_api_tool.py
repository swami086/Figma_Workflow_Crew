from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type, Dict, Any, Optional
import requests
import json
import os

class FigmaAPIToolInput(BaseModel):
    """Input schema for Figma API Tool."""
    action: str = Field(
        description="Action to perform: 'validate_token'",
        enum=["validate_token"]
    )
    file_data: Dict[str, Any] = Field(
        description="Data containing figma_token for validation"
    )

class FigmaAPITool(BaseTool):
    """Tool for validating Figma API tokens and providing plugin usage instructions.

    IMPORTANT: Figma's REST API is read-only. This tool only validates tokens and provides
    instructions for using the Figma Plugin API to create files programmatically.
    """

    name: str = "figma_api_tool"
    description: str = (
        "Validates Figma API tokens and provides instructions for using the Figma plugin "
        "to create design files. Note: Figma's REST API is read-only - file creation must "
        "be done through the Plugin API inside Figma Desktop."
    )
    args_schema: Type[BaseModel] = FigmaAPIToolInput

    def _run(self, action: str, file_data: Dict[str, Any]) -> str:
        """Execute Figma API operations based on the specified action."""

        try:
            if action == "validate_token":
                return self._validate_token(file_data)
            else:
                return json.dumps({
                    "success": False,
                    "error_message": f"Unknown action: {action}. Only 'validate_token' is supported."
                })

        except Exception as e:
            return json.dumps({
                "success": False,
                "error_message": f"Tool execution error: {str(e)}"
            })

    def _validate_token(self, file_data: Dict[str, Any]) -> str:
        """Validate Figma API token by making a simple API call."""

        figma_token = file_data.get('figma_token')
        if not figma_token:
            return json.dumps({
                "success": False,
                "error_message": "figma_token is required in file_data",
                "instructions": self._get_plugin_instructions()
            })

        try:
            # Validate token by calling the /v1/me endpoint (read-only)
            response = requests.get(
                "https://api.figma.com/v1/me",
                headers={
                    "Authorization": f"Bearer {figma_token}",
                    "Content-Type": "application/json"
                },
                timeout=30
            )

            if response.status_code == 200:
                user_data = response.json()
                user_handle = user_data.get('handle', 'Unknown User')

                return json.dumps({
                    "success": True,
                    "message": f"Figma token validated for user: {user_handle}",
                    "user_handle": user_handle,
                    "instructions": self._get_plugin_instructions(),
                    "next_steps": [
                        "Token validation successful",
                        "Design specifications will be generated as JSON",
                        "Use the Figma plugin to create the actual design file",
                        "Plugin location: figma-plugin/ directory"
                    ]
                })
            else:
                return json.dumps({
                    "success": False,
                    "error_message": f"Invalid Figma token. Status: {response.status_code}",
                    "instructions": self._get_plugin_instructions()
                })

        except requests.exceptions.RequestException as e:
            return json.dumps({
                "success": False,
                "error_message": f"Failed to validate token: {str(e)}",
                "instructions": self._get_plugin_instructions()
            })

    def _get_plugin_instructions(self) -> Dict[str, Any]:
        """Get instructions for using the Figma plugin."""

        plugin_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'figma-plugin')

        return {
            "important_note": "Figma's REST API is read-only. File creation requires the Plugin API.",
            "plugin_location": plugin_path,
            "installation_steps": [
                "Navigate to figma-plugin/ directory",
                "Run: npm install",
                "Run: npm run build",
                "Open Figma Desktop",
                "Go to Plugins > Development > Import plugin from manifest",
                "Select figma-plugin/manifest.json"
            ],
            "usage_steps": [
                "Run the Python automation (crewai run)",
                "Find generated specs at: output/figma_plugin_specs.json",
                "Open the plugin in Figma Desktop",
                "Load the JSON specifications file",
                "Click 'Create Figma File' to build your design"
            ],
            "requirements": [
                "Figma Desktop App (not web version)",
                "Node.js 16+ for plugin development",
                "Valid Figma API token (for validation only)"
            ]
        }