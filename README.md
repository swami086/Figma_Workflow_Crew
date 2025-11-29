# UX Design to Figma File Creator

A comprehensive automation system that converts UX design specifications into actual Figma design files using CrewAI multi-agent orchestration and a custom Figma plugin.

## Overview

This project combines the power of AI-driven automation with Figma's design capabilities to streamline the design-to-development workflow. The system uses multiple AI agents to analyze UX research, generate design specifications, and create professional Figma files with design tokens, components, and layouts.

## Architecture

The project consists of two main components:

1. **CrewAI Automation** (Python) - Multi-agent system that processes UX requirements
2. **Figma Plugin** (TypeScript) - Creates design files from JSON specifications

### CrewAI Agents

- **UX Researcher** - Analyzes user requirements and research data
- **Design System Architect** - Creates design tokens and component specifications
- **Figma Spec Generator** - Converts design specs to Figma-compatible JSON
- **Quality Assurance** - Validates specifications and ensures consistency

## Features

- **Automated Design Token Creation** - Colors, typography, spacing, and component variables
- **Component Library Generation** - Reusable design components with proper naming
- **Layout System** - Responsive frames and page structures
- **Design System Consistency** - Ensures all elements follow established design principles
- **Figma Integration** - Direct creation of professional Figma files

## Installation

### Prerequisites

- Python 3.10-3.13
- Node.js 16+
- Figma Desktop App
- OpenAI API key

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ux-design-to-figma-file-creator
   ```

2. **Install Python dependencies**
   ```bash
   pip install uv
   uv pip install -e .
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Add your OPENAI_API_KEY to .env
   ```

4. **Install Figma plugin**
   ```bash
   cd figma-plugin
   npm install
   npm run build
   ```

5. **Import plugin in Figma**
   - Open Figma Desktop
   - Go to Plugins > Development > Import plugin from manifest
   - Select `figma-plugin/manifest.json`

## Usage

### Basic Workflow

1. **Prepare UX Requirements**
   - Create input files with user stories, design requirements, or research data
   - Place them in the `input/` directory

2. **Run the Automation**
   ```bash
   crewai run
   ```
   This generates `output/figma_plugin_specs.json`

3. **Create Figma File**
   - Open Figma Desktop
   - Run the "UX Design to Figma Creator" plugin
   - Load the generated specifications
   - Click "Create Figma File"

### Configuration

- **Agent Configuration**: `src/ux_design_to_figma_file_creator/config/agents.yaml`
- **Task Definitions**: `src/ux_design_to_figma_file_creator/config/tasks.yaml`
- **Main Logic**: `src/ux_design_to_figma_file_creator/crew.py`

## JSON Specification Format

The system generates Figma-compatible JSON specifications:

```json
{
  "projectName": "E-commerce App",
  "version": "1.0.0",
  "colors": [
    {
      "name": "primary",
      "hex": "#007AFF",
      "rgb": {"r": 0, "g": 0.48, "b": 1}
    }
  ],
  "typography": [
    {
      "name": "heading1",
      "fontFamily": "Inter",
      "fontSize": 32,
      "fontWeight": 600,
      "lineHeight": 1.2
    }
  ],
  "components": [
    {
      "name": "PrimaryButton",
      "type": "component",
      "width": 120,
      "height": 40,
      "layers": [...]
    }
  ]
}
```

## Development

### Project Structure

```
├── src/
│   └── ux_design_to_figma_file_creator/
│       ├── config/
│       │   ├── agents.yaml    # Agent definitions
│       │   └── tasks.yaml     # Task definitions
│       ├── tools/             # Custom tools
│       ├── crew.py            # Main crew orchestration
│       └── main.py            # Entry point
├── figma-plugin/              # Figma plugin source
│   ├── code.ts               # Plugin logic
│   ├── ui.html               # Plugin interface
│   ├── manifest.json         # Plugin manifest
│   └── package.json          # Plugin dependencies
├── output/                   # Generated specifications
├── knowledge/                # Knowledge base
└── tests/                    # Test files
```

### Adding Custom Agents

1. Define the agent in `config/agents.yaml`
2. Create corresponding tasks in `config/tasks.yaml`
3. Implement any custom tools in `src/ux_design_to_figma_file_creator/tools/`

### Modifying the Figma Plugin

1. Edit `figma-plugin/code.ts` for plugin logic
2. Edit `figma-plugin/ui.html` for interface changes
3. Run `npm run build` to compile
4. Reload plugin in Figma

## API Reference

### CrewAI Tools

- **FigmaAPITool** - Figma REST API integration
- **FigmaPluginSpecGenerator** - JSON specification generation
- **Custom research and analysis tools**

### Figma Plugin API

- `figma.createVariable()` - Design token creation
- `figma.createComponent()` - Component generation
- `figma.createFrame()` - Layout creation
- `figma.createTextStyle()` - Typography styles

## Troubleshooting

### Common Issues

- **Plugin not loading**: Ensure `npm run build` completed successfully
- **API errors**: Check OpenAI API key and rate limits
- **Font loading**: Verify font names match exactly in specifications
- **Component creation**: Ensure referenced colors/styles exist

### Debug Mode

Run with verbose logging:
```bash
crewai run --verbose
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes following the established patterns
4. Add tests for new functionality
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

- **Documentation**: [CrewAI Docs](https://docs.crewai.com)
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions

---

Built with [CrewAI](https://crewai.com) and [Figma Plugin API](https://www.figma.com/plugin-docs/)
