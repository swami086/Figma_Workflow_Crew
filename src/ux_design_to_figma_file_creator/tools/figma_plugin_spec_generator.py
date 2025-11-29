from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type, Dict, Any, List, Optional
import json
import os

class FigmaPluginSpecGeneratorInput(BaseModel):
    """Input schema for Figma Plugin Spec Generator."""
    action: str = Field(
        description="Action to perform: 'generate_specs'",
        enum=["generate_specs"]
    )
    design_data: Dict[str, Any] = Field(
        description="Design data including colors, typography, components, and layout information"
    )
    output_path: Optional[str] = Field(
        default="output/figma_plugin_specs.json",
        description="Path where to save the generated specifications"
    )

class FigmaPluginSpecGenerator(BaseTool):
    """Tool for generating JSON specifications compatible with the Figma plugin.

    This tool takes design research and specifications and formats them into
    a JSON structure that the Figma plugin can understand and use to create
    design files programmatically.
    """

    name: str = "figma_plugin_spec_generator"
    description: str = (
        "Generates JSON specifications from design data that are compatible with "
        "the Figma plugin for creating design files programmatically. "
        "Converts colors, typography, components, and layout information into "
        "a structured format the plugin can consume."
    )
    args_schema: Type[BaseModel] = FigmaPluginSpecGeneratorInput

    def _run(self, action: str, design_data: Dict[str, Any], output_path: Optional[str] = "output/figma_plugin_specs.json") -> str:
        """Generate Figma plugin specifications from design data."""

        try:
            if action == "generate_specs":
                return self._generate_specs(design_data, output_path)
            else:
                return json.dumps({
                    "success": False,
                    "error_message": f"Unknown action: {action}"
                })

        except Exception as e:
            return json.dumps({
                "success": False,
                "error_message": f"Tool execution error: {str(e)}"
            })

    def _generate_specs(self, design_data: Dict[str, Any], output_path: str) -> str:
        """Generate the complete specifications JSON."""

        try:
            # Extract and structure the design data
            specs = {
                "projectName": design_data.get("project_name", "UX Design Project"),
                "version": design_data.get("version", "1.0.0"),
                "colors": self._extract_colors(design_data),
                "typography": self._extract_typography(design_data),
                "spacing": self._extract_spacing(design_data),
                "components": self._extract_components(design_data),
                "pages": self._extract_pages(design_data)
            }

            # Ensure output directory exists
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)

            # Write to file
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(specs, f, indent=2, ensure_ascii=False)

            return json.dumps({
                "success": True,
                "message": f"Successfully generated Figma plugin specifications",
                "output_path": output_path,
                "specs_summary": {
                    "project_name": specs["projectName"],
                    "colors_count": len(specs["colors"]),
                    "typography_count": len(specs["typography"]),
                    "components_count": len(specs["components"]),
                    "pages_count": len(specs["pages"])
                },
                "next_steps": [
                    "Specifications saved to: " + output_path,
                    "Open Figma Desktop and load the plugin",
                    "Use the plugin to load this JSON file",
                    "Click 'Create Figma File' to build your design"
                ]
            })

        except Exception as e:
            return json.dumps({
                "success": False,
                "error_message": f"Failed to generate specifications: {str(e)}"
            })

    def _extract_colors(self, design_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract color specifications."""
        colors = []

        color_data = design_data.get("colors", design_data.get("color_palette", []))

        for color in color_data:
            if isinstance(color, dict):
                # Handle different color formats
                color_spec = {
                    "name": color.get("name", color.get("token", f"color_{len(colors)}")),
                    "hex": color.get("hex", color.get("value", "#000000")),
                    "rgb": color.get("rgb", {"r": 0, "g": 0, "b": 0})
                }
                colors.append(color_spec)

        # Add default colors if none provided
        if not colors:
            colors = [
                {"name": "primary", "hex": "#007AFF", "rgb": {"r": 0, "g": 122, "b": 255}},
                {"name": "secondary", "hex": "#5856D6", "rgb": {"r": 88, "g": 86, "b": 214}},
                {"name": "background", "hex": "#FFFFFF", "rgb": {"r": 255, "g": 255, "b": 255}},
                {"name": "text", "hex": "#333333", "rgb": {"r": 51, "g": 51, "b": 51}}
            ]

        return colors

    def _extract_typography(self, design_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract typography specifications."""
        typography = []

        typo_data = design_data.get("typography", design_data.get("text_styles", []))

        for style in typo_data:
            if isinstance(style, dict):
                typo_spec = {
                    "name": style.get("name", style.get("token", f"typography_{len(typography)}")),
                    "fontFamily": style.get("font_family", style.get("family", "Inter")),
                    "fontSize": style.get("font_size", style.get("size", 16)),
                    "fontWeight": style.get("font_weight", style.get("weight", 400)),
                    "lineHeight": style.get("line_height", style.get("leading", 1.5))
                }
                typography.append(typo_spec)

        # Add default typography if none provided
        if not typography:
            typography = [
                {
                    "name": "heading1",
                    "fontFamily": "Inter",
                    "fontSize": 32,
                    "fontWeight": 700,
                    "lineHeight": 1.2
                },
                {
                    "name": "heading2",
                    "fontFamily": "Inter",
                    "fontSize": 24,
                    "fontWeight": 600,
                    "lineHeight": 1.3
                },
                {
                    "name": "body",
                    "fontFamily": "Inter",
                    "fontSize": 16,
                    "fontWeight": 400,
                    "lineHeight": 1.5
                },
                {
                    "name": "caption",
                    "fontFamily": "Inter",
                    "fontSize": 14,
                    "fontWeight": 400,
                    "lineHeight": 1.4
                }
            ]

        return typography

    def _extract_spacing(self, design_data: Dict[str, Any]) -> Dict[str, int]:
        """Extract spacing specifications."""
        spacing_data = design_data.get("spacing", design_data.get("spacing_scale", {}))

        if spacing_data:
            return spacing_data

        # Default spacing scale
        return {
            "xs": 4,
            "sm": 8,
            "md": 16,
            "lg": 24,
            "xl": 32,
            "xxl": 48
        }

    def _extract_components(self, design_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract component specifications."""
        components = []

        component_data = design_data.get("components", design_data.get("component_library", []))

        for component in component_data:
            if isinstance(component, dict):
                comp_spec = {
                    "name": component.get("name", f"Component_{len(components)}"),
                    "type": component.get("type", "component"),
                    "width": component.get("width", 120),
                    "height": component.get("height", 40),
                    "layers": component.get("layers", self._generate_default_layers(component)),
                    "variants": component.get("variants", []),
                    "states": component.get("states", [])
                }
                components.append(comp_spec)

        # Add default components if none provided
        if not components:
            components = [
                {
                    "name": "Button",
                    "type": "component",
                    "width": 120,
                    "height": 40,
                    "layers": [
                        {
                            "type": "rectangle",
                            "x": 0,
                            "y": 0,
                            "width": 120,
                            "height": 40,
                            "fills": "primary",
                            "cornerRadius": 8
                        },
                        {
                            "type": "text",
                            "x": 20,
                            "y": 10,
                            "content": "Button",
                            "style": "body"
                        }
                    ]
                },
                {
                    "name": "Input",
                    "type": "component",
                    "width": 200,
                    "height": 40,
                    "layers": [
                        {
                            "type": "rectangle",
                            "x": 0,
                            "y": 0,
                            "width": 200,
                            "height": 40,
                            "fills": "background",
                            "cornerRadius": 4
                        },
                        {
                            "type": "rectangle",
                            "x": 0,
                            "y": 38,
                            "width": 200,
                            "height": 2,
                            "fills": "primary",
                            "cornerRadius": 0
                        }
                    ]
                }
            ]

        return components

    def _extract_pages(self, design_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract page specifications."""
        pages = []

        page_data = design_data.get("pages", design_data.get("screens", []))

        for page in page_data:
            if isinstance(page, dict):
                page_spec = {
                    "name": page.get("name", f"Page_{len(pages)}"),
                    "frames": page.get("frames", self._generate_default_frames())
                }
                pages.append(page_spec)

        # Add default pages if none provided
        if not pages:
            pages = [
                {
                    "name": "Components",
                    "frames": [
                        {
                            "name": "Main Frame",
                            "width": 1440,
                            "height": 1024
                        }
                    ]
                },
                {
                    "name": "Screens",
                    "frames": [
                        {
                            "name": "Desktop",
                            "width": 1440,
                            "height": 1024
                        },
                        {
                            "name": "Mobile",
                            "width": 375,
                            "height": 812
                        }
                    ]
                }
            ]

        return pages

    def _generate_default_layers(self, component: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate default layers for a component."""
        return [
            {
                "type": "rectangle",
                "x": 0,
                "y": 0,
                "width": component.get("width", 100),
                "height": component.get("height", 40),
                "fills": "primary",
                "cornerRadius": 4
            }
        ]

    def _generate_default_frames(self) -> List[Dict[str, Any]]:
        """Generate default frames for a page."""
        return [
            {
                "name": "Main Frame",
                "width": 1440,
                "height": 1024
            }
        ]