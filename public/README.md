# Public Assets

This folder contains static assets for the Chainlit web interface.

## Files

- **custom.css** - Custom styling for the UI
- **logo_dark.png** - Logo for dark theme (optional)
- **logo_light.png** - Logo for light theme (optional)
- **favicon.ico** - Browser favicon (optional)

## Usage

1. Add your custom CSS to custom.css
2. Place logo files (PNG format recommended)
3. Add a favicon for branding

## Logo Specifications

- **Format:** PNG or SVG
- **Size:** 200x50px for logos, 32x32px for favicon
- **Naming:** Must match exactly:
  - logo_dark.png
  - logo_light.png
  - favicon.ico

## Enable in Configuration

Edit .chainlit to use your assets:

`toml
[UI]
logo_dark = "/public/logo_dark.png"
logo_light = "/public/logo_light.png"
favicon = "/public/favicon.ico"
custom_css = "/public/custom.css"
`

