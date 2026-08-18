/* VisaLens shared Tailwind design tokens.
   Loaded on every app page AFTER the Tailwind CDN script so all pages render
   with identical colors, spacing, and typography. Previously each page
   carried its own copy-pasted config; this is the single source of truth. */
tailwind.config = {
  darkMode: "class",
  theme: {
    extend: {
      "colors": {
        "surface-container-high": "#dce9ff",
        "secondary-fixed": "#6ffbbe",
        "background": "#f8f9ff",
        "on-tertiary-container": "#b87500",
        "primary-container": "#131b2e",
        "tertiary-fixed": "#ffddb8",
        "tertiary-container": "#2a1700",
        "surface-bright": "#f8f9ff",
        "on-tertiary-fixed-variant": "#653e00",
        "on-tertiary-fixed": "#2a1700",
        "on-surface": "#0b1c30",
        "on-secondary-container": "#00714d",
        "secondary-fixed-dim": "#4edea3",
        "surface-container-lowest": "#ffffff",
        "outline-variant": "#c6c6cd",
        "secondary-container": "#6cf8bb",
        "on-primary-fixed-variant": "#3f465c",
        "surface-tint": "#565e74",
        "on-secondary-fixed": "#002113",
        "on-primary-fixed": "#131b2e",
        "error-container": "#ffdad6",
        "primary-fixed": "#dae2fd",
        "inverse-primary": "#bec6e0",
        "on-primary": "#ffffff",
        "outline": "#76777d",
        "tertiary": "#000000",
        "surface-container-low": "#eff4ff",
        "on-tertiary": "#ffffff",
        "on-background": "#0b1c30",
        "surface": "#f8f9ff",
        "surface-container": "#e5eeff",
        "on-primary-container": "#7c839b",
        "surface-dim": "#cbdbf5",
        "tertiary-fixed-dim": "#ffb95f",
        "secondary": "#006c49",
        "surface-container-highest": "#d3e4fe",
        "surface-variant": "#d3e4fe",
        "inverse-surface": "#213145",
        "primary-fixed-dim": "#bec6e0",
        "on-error": "#ffffff",
        "on-secondary": "#ffffff",
        "inverse-on-surface": "#eaf1ff",
        "primary": "#000000",
        "on-secondary-fixed-variant": "#005236",
        "on-error-container": "#93000a",
        "on-surface-variant": "#45464d",
        "error": "#ba1a1a"
      },
      "borderRadius": {
        "DEFAULT": "0.125rem",
        "lg": "0.25rem",
        "xl": "0.5rem",
        "full": "0.75rem"
      },
      "spacing": {
        "xs": "4px",
        "sm": "8px",
        "md": "16px",
        "base": "4px",
        "container-max": "1280px",
        "xl": "40px",
        "lg": "24px",
        "gutter": "24px"
      },
      "fontFamily": {
        "body-lg": ["Inter"],
        "data-mono": ["JetBrains Mono"],
        "headline-md": ["Inter"],
        "headline-lg": ["Inter"],
        "body-sm": ["Inter"],
        "label-caps": ["Inter"],
        "headline-lg-mobile": ["Inter"],
        "display-lg": ["Inter"],
        "body-md": ["Inter"]
      },
      "fontSize": {
        "body-lg": ["18px", {"lineHeight": "28px", "fontWeight": "400"}],
        "data-mono": ["14px", {"lineHeight": "20px", "letterSpacing": "0em", "fontWeight": "500"}],
        "headline-md": ["24px", {"lineHeight": "32px", "fontWeight": "600"}],
        "headline-lg": ["32px", {"lineHeight": "40px", "letterSpacing": "-0.01em", "fontWeight": "600"}],
        "body-sm": ["14px", {"lineHeight": "20px", "fontWeight": "400"}],
        "label-caps": ["12px", {"lineHeight": "16px", "letterSpacing": "0.05em", "fontWeight": "700"}],
        "headline-lg-mobile": ["24px", {"lineHeight": "32px", "fontWeight": "600"}],
        "display-lg": ["48px", {"lineHeight": "56px", "letterSpacing": "-0.02em", "fontWeight": "700"}],
        "body-md": ["16px", {"lineHeight": "24px", "fontWeight": "400"}]
      }
    }
  }
}
