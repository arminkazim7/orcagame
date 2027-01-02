"""Accessible presentation palette presets shared by menus and scene rendering.

Requirements: OG-VISUAL-001.
"""
PALETTES = {
    "ocean": {
        "label": "Ocean Classic",
        "background": ("#0b7189", "#43c6ac"),
        "terrain": "#a94f54", "trim": "#ffb36b",
        "primary": (218, 247, 245), "accent": (255, 195, 126),
    },
    "twilight": {
        "label": "Twilight Reef",
        "background": ("#24245d", "#76518c"),
        "terrain": "#594b83", "trim": "#e6a8d7",
        "primary": (244, 231, 255), "accent": (255, 208, 235),
    },
    "abyss": {
        "label": "Abyss Glow",
        "background": ("#071d36", "#145b72"),
        "terrain": "#245b70", "trim": "#63d9d0",
        "primary": (225, 250, 255), "accent": (137, 255, 229),
    },
    "sunrise": {
        "label": "Sunrise Current",
        "background": ("#713e5c", "#e58a72"),
        "terrain": "#8c5661", "trim": "#ffd08b",
        "primary": (255, 245, 232), "accent": (255, 226, 155),
    },
}
