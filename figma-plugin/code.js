"use strict";
// Figma Plugin: UX Design to Figma Creator
// This plugin reads design specifications from JSON and creates Figma files programmatically
var __awaiter = (this && this.__awaiter) || function (thisArg, _arguments, P, generator) {
    function adopt(value) { return value instanceof P ? value : new P(function (resolve) { resolve(value); }); }
    return new (P || (P = Promise))(function (resolve, reject) {
        function fulfilled(value) { try { step(generator.next(value)); } catch (e) { reject(e); } }
        function rejected(value) { try { step(generator["throw"](value)); } catch (e) { reject(e); } }
        function step(result) { result.done ? resolve(result.value) : adopt(result.value).then(fulfilled, rejected); }
        step((generator = generator.apply(thisArg, _arguments || [])).next());
    });
};
// Main plugin code
figma.showUI(__html__, { width: 400, height: 600 });
let designSpecs = null;
// Handle messages from UI
figma.ui.onmessage = (msg) => __awaiter(void 0, void 0, void 0, function* () {
    try {
        switch (msg.type) {
            case 'load-specs':
                yield loadDesignSpecs(msg.data);
                break;
            case 'create-file':
                yield createFigmaFile();
                break;
        }
    }
    catch (error) {
        console.error('Plugin error:', error);
        figma.ui.postMessage({
            type: 'error',
            message: error instanceof Error ? error.message : 'Unknown error occurred'
        });
    }
});
// Load and parse design specifications
function loadDesignSpecs(data) {
    return __awaiter(this, void 0, void 0, function* () {
        try {
            designSpecs = parseDesignSpecs(data);
            figma.ui.postMessage({
                type: 'specs-loaded',
                data: {
                    projectName: designSpecs.projectName,
                    colorsCount: designSpecs.colors.length,
                    componentsCount: designSpecs.components.length,
                    typographyCount: designSpecs.typography.length
                }
            });
        }
        catch (error) {
            throw new Error(`Failed to load design specs: ${error instanceof Error ? error.message : 'Unknown error'}`);
        }
    });
}
// Parse and validate JSON structure
function parseDesignSpecs(jsonData) {
    if (!jsonData || typeof jsonData !== 'object') {
        throw new Error('Invalid JSON data');
    }
    // Basic validation
    if (!jsonData.projectName || !jsonData.colors || !jsonData.typography || !jsonData.components) {
        throw new Error('Missing required fields in design specifications');
    }
    return jsonData;
}
// Create the complete Figma file
function createFigmaFile() {
    return __awaiter(this, void 0, void 0, function* () {
        if (!designSpecs) {
            throw new Error('No design specifications loaded');
        }
        figma.ui.postMessage({ type: 'progress', message: 'Creating color variables...' });
        yield createColorVariables(designSpecs.colors);
        figma.ui.postMessage({ type: 'progress', message: 'Creating typography styles...' });
        yield createTypographyStyles(designSpecs.typography);
        figma.ui.postMessage({ type: 'progress', message: 'Creating components...' });
        yield createComponents(designSpecs.components);
        figma.ui.postMessage({ type: 'progress', message: 'Creating pages and layouts...' });
        yield createPages(designSpecs.pages);
        figma.ui.postMessage({
            type: 'success',
            message: 'Figma file created successfully!',
            fileUrl: `figma://file/${figma.fileKey}`
        });
        // Close plugin
        figma.closePlugin();
    });
}
// Create color variables from design tokens
function createColorVariables(colors) {
    return __awaiter(this, void 0, void 0, function* () {
        // Get existing local collections or create new one
        let collection = figma.variables.getLocalVariableCollections()[0];
        if (!collection) {
            collection = figma.variables.createVariableCollection('Colors');
        }
        if (!collection) {
            throw new Error('No variable collection available');
        }
        for (const color of colors) {
            try {
                const variable = figma.variables.createVariable(color.name, collection.id, 'COLOR');
                // Convert hex to RGB (0-1 range)
                const rgb = hexToRgb(color.hex);
                if (rgb) {
                    variable.setValueForMode(collection.modes[0].modeId, {
                        r: rgb.r / 255,
                        g: rgb.g / 255,
                        b: rgb.b / 255
                    });
                }
            }
            catch (error) {
                console.warn(`Failed to create color variable ${color.name}:`, error);
            }
        }
    });
}
// Create text styles from typography specs
function createTypographyStyles(typography) {
    return __awaiter(this, void 0, void 0, function* () {
        for (const style of typography) {
            try {
                // Load font first
                yield loadAndApplyFont(style.fontFamily, style.fontWeight);
                const textStyle = figma.createTextStyle();
                textStyle.name = style.name;
                textStyle.fontName = { family: style.fontFamily, style: getFontStyle(style.fontWeight) };
                textStyle.fontSize = style.fontSize;
                textStyle.lineHeight = { value: style.lineHeight * 100, unit: 'PERCENT' };
            }
            catch (error) {
                console.warn(`Failed to create typography style ${style.name}:`, error);
            }
        }
    });
}
// Create components from specifications
function createComponents(components) {
    return __awaiter(this, void 0, void 0, function* () {
        for (const componentSpec of components) {
            try {
                const component = figma.createComponent();
                component.name = componentSpec.name;
                component.resize(componentSpec.width, componentSpec.height);
                // Create layers
                for (const layer of componentSpec.layers) {
                    const node = createLayerFromSpec(layer);
                    if (node) {
                        component.appendChild(node);
                    }
                }
                // Position component on page
                const page = figma.currentPage;
                component.x = Math.random() * 800;
                component.y = Math.random() * 600;
                page.appendChild(component);
            }
            catch (error) {
                console.warn(`Failed to create component ${componentSpec.name}:`, error);
            }
        }
    });
}
// Create individual layer from specification
function createLayerFromSpec(layer) {
    try {
        switch (layer.type) {
            case 'rectangle':
                const rect = figma.createRectangle();
                if (layer.fills) {
                    applyFills(rect, layer.fills);
                }
                if (layer.cornerRadius) {
                    rect.cornerRadius = layer.cornerRadius;
                }
                rect.resize(layer.width || 100, layer.height || 100);
                if (layer.x !== undefined && layer.y !== undefined) {
                    rect.x = layer.x;
                    rect.y = layer.y;
                }
                return rect;
            case 'text':
                const text = figma.createText();
                if (layer.content) {
                    text.characters = layer.content;
                }
                if (layer.style) {
                    // Apply text style if it exists
                    const style = figma.getLocalTextStyles().find(s => s.name === layer.style);
                    if (style) {
                        text.textStyleId = style.id;
                    }
                }
                if (layer.x !== undefined && layer.y !== undefined) {
                    text.x = layer.x;
                    text.y = layer.y;
                }
                return text;
            case 'frame':
                const frame = figma.createFrame();
                frame.resize(layer.width || 100, layer.height || 100);
                if (layer.x !== undefined && layer.y !== undefined) {
                    frame.x = layer.x;
                    frame.y = layer.y;
                }
                return frame;
            default:
                return null;
        }
    }
    catch (error) {
        console.warn(`Failed to create layer ${layer.type}:`, error);
        return null;
    }
}
// Create pages and layouts
function createPages(pages) {
    return __awaiter(this, void 0, void 0, function* () {
        for (const pageSpec of pages) {
            try {
                const page = figma.createPage();
                page.name = pageSpec.name;
                // Create frames for the page
                for (const frameSpec of pageSpec.frames) {
                    const frame = figma.createFrame();
                    frame.name = frameSpec.name || 'Frame';
                    frame.resize(frameSpec.width || 1440, frameSpec.height || 1024);
                    page.appendChild(frame);
                }
            }
            catch (error) {
                console.warn(`Failed to create page ${pageSpec.name}:`, error);
            }
        }
    });
}
// Apply color fills to a node
function applyFills(node, colorName) {
    const color = designSpecs === null || designSpecs === void 0 ? void 0 : designSpecs.colors.find(c => c.name === colorName);
    if (color) {
        const rgb = hexToRgb(color.hex);
        if (rgb) {
            node.fills = [{
                    type: 'SOLID',
                    color: {
                        r: rgb.r / 255,
                        g: rgb.g / 255,
                        b: rgb.b / 255
                    }
                }];
        }
    }
}
// Load and apply font
function loadAndApplyFont(fontFamily, fontWeight) {
    return __awaiter(this, void 0, void 0, function* () {
        try {
            yield figma.loadFontAsync({ family: fontFamily, style: getFontStyle(fontWeight) });
        }
        catch (error) {
            console.warn(`Failed to load font ${fontFamily}:`, error);
            // Try to load a fallback font
            try {
                yield figma.loadFontAsync({ family: 'Inter', style: 'Regular' });
            }
            catch (fallbackError) {
                console.warn('Fallback font loading failed:', fallbackError);
            }
        }
    });
}
// Convert font weight number to style string
function getFontStyle(weight) {
    switch (weight) {
        case 100: return 'Thin';
        case 200: return 'Extra Light';
        case 300: return 'Light';
        case 400: return 'Regular';
        case 500: return 'Medium';
        case 600: return 'Semi Bold';
        case 700: return 'Bold';
        case 800: return 'Extra Bold';
        case 900: return 'Black';
        default: return 'Regular';
    }
}
// Convert hex color to RGB
function hexToRgb(hex) {
    const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
    return result ? {
        r: parseInt(result[1], 16),
        g: parseInt(result[2], 16),
        b: parseInt(result[3], 16)
    } : null;
}
