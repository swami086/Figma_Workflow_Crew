from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type, Dict, Any, List
import json
import re

class FigmaAssetGeneratorRequest(BaseModel):
    """Input schema for Figma Asset Generator Tool."""
    design_specifications: str = Field(..., description="The complete design specifications in markdown format")
    project_name: str = Field(..., description="Name of the project for file naming")

class FigmaAssetGeneratorTool(BaseTool):
    """Tool for generating Figma-compatible design assets from design specifications."""

    name: str = "figma_asset_generator"
    description: str = (
        "Generates Figma-compatible design assets including design tokens JSON, component specifications, "
        "and import instructions from markdown design specifications. Parses colors, typography, spacing, "
        "and component details to create Figma plugin format files."
    )
    args_schema: Type[BaseModel] = FigmaAssetGeneratorRequest

    def _run(self, design_specifications: str, project_name: str) -> str:
        try:
            # Parse design specifications
            parsed_data = self._parse_design_specifications(design_specifications)
            
            # Generate design tokens JSON
            design_tokens = self._generate_design_tokens(parsed_data)
            
            # Generate component specifications
            component_specs = self._generate_component_specs(parsed_data, project_name)
            
            # Generate import instructions
            import_instructions = self._generate_import_instructions(project_name)
            
            # Generate file downloads list
            file_downloads = self._generate_file_downloads(project_name)
            
            result = {
                "design_tokens_json": design_tokens,
                "component_specs": component_specs,
                "import_instructions": import_instructions,
                "file_downloads": file_downloads,
                "project_name": project_name
            }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            return f"Error generating Figma assets: {str(e)}"

    def _parse_design_specifications(self, markdown_text: str) -> Dict[str, Any]:
        """Parse design specifications from markdown format."""
        parsed = {
            "colors": {},
            "typography": {},
            "spacing": {},
            "components": []
        }
        
        # Parse colors - look for color definitions
        color_pattern = r'(?i)(?:color|colours?)[:\s]*\n(.*?)(?=\n#+|\n\n|$)'
        color_matches = re.findall(color_pattern, markdown_text, re.DOTALL)
        
        for match in color_matches:
            hex_colors = re.findall(r'([a-zA-Z\s]+)[:\s]*#([0-9a-fA-F]{6})', match)
            for name, hex_value in hex_colors:
                clean_name = name.strip().lower().replace(' ', '_')
                parsed["colors"][clean_name] = f"#{hex_value}"
        
        # Parse typography
        font_pattern = r'(?i)(?:font|typography)[:\s]*\n(.*?)(?=\n#+|\n\n|$)'
        font_matches = re.findall(font_pattern, markdown_text, re.DOTALL)
        
        for match in font_matches:
            font_families = re.findall(r'([a-zA-Z\s]+)[:\s]*([A-Za-z\s,]+)', match)
            for prop, value in font_families:
                if 'family' in prop.lower() or 'font' in prop.lower():
                    parsed["typography"]["font_family"] = value.strip()
                elif 'size' in prop.lower():
                    parsed["typography"]["font_size"] = value.strip()
        
        # Parse spacing
        spacing_pattern = r'(?i)spacing[:\s]*\n(.*?)(?=\n#+|\n\n|$)'
        spacing_matches = re.findall(spacing_pattern, markdown_text, re.DOTALL)
        
        for match in spacing_matches:
            spacing_values = re.findall(r'([a-zA-Z\s]+)[:\s]*(\d+(?:px|rem|em)?)', match)
            for name, value in spacing_values:
                clean_name = name.strip().lower().replace(' ', '_')
                parsed["spacing"][clean_name] = value
        
        # Parse components
        component_pattern = r'(?i)component[s]?[:\s]*\n(.*?)(?=\n#+|\n\n|$)'
        component_matches = re.findall(component_pattern, markdown_text, re.DOTALL)
        
        for match in component_matches:
            components = re.findall(r'-\s*([^\n]+)', match)
            for comp in components:
                parsed["components"].append(comp.strip())
        
        return parsed

    def _generate_design_tokens(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate Figma-compatible design tokens JSON."""
        design_tokens = {
            "figma-design-tokens": {
                "colors": {},
                "typography": {},
                "spacing": {}
            }
        }
        
        # Add colors
        for name, value in parsed_data["colors"].items():
            design_tokens["figma-design-tokens"]["colors"][name] = {
                "value": value,
                "type": "color"
            }
        
        # Add default colors if none specified
        if not parsed_data["colors"]:
            default_colors = {
                "primary": "#007AFF",
                "secondary": "#5856D6",
                "success": "#34C759",
                "warning": "#FF9500",
                "error": "#FF3B30",
                "text_primary": "#000000",
                "text_secondary": "#6C6C70",
                "background": "#FFFFFF"
            }
            for name, value in default_colors.items():
                design_tokens["figma-design-tokens"]["colors"][name] = {
                    "value": value,
                    "type": "color"
                }
        
        # Add typography
        typography = parsed_data["typography"]
        if typography:
            design_tokens["figma-design-tokens"]["typography"]["base"] = {
                "value": {
                    "fontFamily": typography.get("font_family", "Inter"),
                    "fontSize": typography.get("font_size", "16px"),
                    "fontWeight": "400",
                    "lineHeight": "1.5"
                },
                "type": "typography"
            }
        else:
            # Default typography
            design_tokens["figma-design-tokens"]["typography"] = {
                "heading_1": {
                    "value": {
                        "fontFamily": "Inter",
                        "fontSize": "32px",
                        "fontWeight": "600",
                        "lineHeight": "1.2"
                    },
                    "type": "typography"
                },
                "heading_2": {
                    "value": {
                        "fontFamily": "Inter",
                        "fontSize": "24px",
                        "fontWeight": "600",
                        "lineHeight": "1.3"
                    },
                    "type": "typography"
                },
                "body": {
                    "value": {
                        "fontFamily": "Inter",
                        "fontSize": "16px",
                        "fontWeight": "400",
                        "lineHeight": "1.5"
                    },
                    "type": "typography"
                }
            }
        
        # Add spacing
        for name, value in parsed_data["spacing"].items():
            design_tokens["figma-design-tokens"]["spacing"][name] = {
                "value": value,
                "type": "spacing"
            }
        
        # Add default spacing if none specified
        if not parsed_data["spacing"]:
            default_spacing = {
                "xs": "4px",
                "sm": "8px",
                "md": "16px",
                "lg": "24px",
                "xl": "32px",
                "xxl": "48px"
            }
            for name, value in default_spacing.items():
                design_tokens["figma-design-tokens"]["spacing"][name] = {
                    "value": value,
                    "type": "spacing"
                }
        
        return design_tokens

    def _generate_component_specs(self, parsed_data: Dict[str, Any], project_name: str) -> Dict[str, Any]:
        """Generate component library specifications."""
        components = {
            "library_name": f"{project_name} Design System",
            "version": "1.0.0",
            "components": []
        }
        
        # Add parsed components
        for comp in parsed_data["components"]:
            components["components"].append({
                "name": comp,
                "type": "component",
                "description": f"{comp} component for {project_name}",
                "properties": {
                    "variants": ["default"],
                    "states": ["default", "hover", "active", "disabled"]
                }
            })
        
        # Add default components if none specified
        if not parsed_data["components"]:
            default_components = [
                {
                    "name": "Button",
                    "type": "component",
                    "description": "Primary button component",
                    "properties": {
                        "variants": ["primary", "secondary", "outlined"],
                        "states": ["default", "hover", "active", "disabled"],
                        "sizes": ["small", "medium", "large"]
                    }
                },
                {
                    "name": "Card",
                    "type": "component", 
                    "description": "Card container component",
                    "properties": {
                        "variants": ["default", "elevated"],
                        "states": ["default", "hover"]
                    }
                },
                {
                    "name": "Input",
                    "type": "component",
                    "description": "Text input field component",
                    "properties": {
                        "variants": ["default", "outlined"],
                        "states": ["default", "focus", "error", "disabled"]
                    }
                }
            ]
            components["components"] = default_components
        
        return components

    def _generate_import_instructions(self, project_name: str) -> List[str]:
        """Generate step-by-step import instructions for Figma."""
        instructions = [
            f"## Importing {project_name} Design System to Figma",
            "",
            "### Step 1: Install Design Tokens Plugin",
            "1. Open Figma and go to Plugins > Browse all plugins",
            "2. Search for 'Figma Design Tokens' plugin",
            "3. Install and open the plugin",
            "",
            "### Step 2: Import Design Tokens",
            f"1. Copy the design_tokens.json content from the generated files",
            "2. In the Design Tokens plugin, click 'Import'",
            "3. Paste the JSON content and click 'Import Tokens'",
            "4. Your colors, typography, and spacing will be available in Figma",
            "",
            "### Step 3: Set Up Component Library",
            "1. Create a new Figma file for your component library",
            f"2. Name it '{project_name} Design System'",
            "3. Create components based on the component_specs.json",
            "4. Use the imported design tokens for consistent styling",
            "",
            "### Step 4: Create Components",
            "1. For each component in the specifications:",
            "   - Create a frame with the component name",
            "   - Design the component using your design tokens",
            "   - Create variants for different states/sizes",
            "   - Convert to component (Ctrl/Cmd + Alt + K)",
            "",
            "### Step 5: Publish Library",
            "1. Click the book icon in the top toolbar",
            "2. Click 'Publish library'",
            "3. Add a description and click 'Publish'",
            "4. Share the library with your team",
            "",
            "### Step 6: Use in Projects",
            "1. In any Figma file, click the assets panel",
            "2. Click the book icon to enable libraries",
            f"3. Enable the '{project_name} Design System' library",
            "4. Components and styles are now available for use",
            "",
            "### Additional Resources:",
            "- Figma Design Tokens Plugin: https://www.figma.com/community/plugin/888356646278934516",
            "- Figma Component Documentation: https://help.figma.com/hc/en-us/articles/360038662654",
            "- Design System Best Practices: https://help.figma.com/hc/en-us/articles/360041051154"
        ]
        
        return instructions

    def _generate_file_downloads(self, project_name: str) -> List[Dict[str, str]]:
        """Generate list of files ready for download."""
        project_slug = project_name.lower().replace(' ', '_')
        
        files = [
            {
                "filename": f"{project_slug}_design_tokens.json",
                "description": "Figma-compatible design tokens file",
                "type": "application/json",
                "usage": "Import using Figma Design Tokens plugin"
            },
            {
                "filename": f"{project_slug}_component_specs.json",
                "description": "Component library specifications",
                "type": "application/json", 
                "usage": "Reference for creating components in Figma"
            },
            {
                "filename": f"{project_slug}_import_guide.md",
                "description": "Step-by-step import instructions",
                "type": "text/markdown",
                "usage": "Follow these instructions to set up your design system"
            },
            {
                "filename": f"{project_slug}_icon_template.svg",
                "description": "SVG icon template with 24x24 artboard",
                "type": "image/svg+xml",
                "usage": "Use as template for creating consistent icons"
            }
        ]
        
        return files