"""Canonical campaign world and level catalogue.

Keep campaign identity and level ranges here so progression, map geometry and
presentation derive from one authored structure.


Requirements: OG-CAMPAIGN-001.
"""

CAMPAIGN_WORLDS = (
    ("coral-coast", "Coral Coast", 1, 3),
    ("sunken-ruins", "Sunken Ruins", 4, 6),
    ("deep-sea-trench", "Deep Sea Trench", 7, 9),
    ("kelp-forest", "Kelp Forest", 10, 12),
    ("arctic-ice-shelf", "Arctic Ice Shelf", 13, 15),
    ("hadal-depths", "Hadal Depths", 16, 18),
    ("nordic-realms", "Nordic Realms", 19, 21),
)

CAMPAIGN_LEVELS_PER_WORLD = max(last - first + 1 for _, _, first, last in CAMPAIGN_WORLDS)
CAMPAIGN_LEVEL_COUNT = max(last for _, _, _, last in CAMPAIGN_WORLDS)
CAMPAIGN_LEVELS = tuple(range(1, CAMPAIGN_LEVEL_COUNT + 1))



def campaign_world_index(level: int) -> int:
    """Return the catalogue index for a campaign level."""
    if type(level) is not int:
        raise ValueError(f"Campaign level must be an integer, got {level!r}")
    for index, (_world_id, _name, first, last) in enumerate(CAMPAIGN_WORLDS):
        if first <= level <= last:
            return index
    raise ValueError(f"Campaign level is outside the catalogue: {level!r}")
