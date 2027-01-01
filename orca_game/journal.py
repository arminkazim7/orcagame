"""Portable Expedition Journal catalogue, discovery rules and realm rewards.

Requirements: OG-JOURNAL-001.
"""
from __future__ import annotations

import math

# IDs and source types mirror src/progression/species.js for save portability.
SPECIES_CATALOG = (
    ("reef-seahorse", "Reef seahorse", "Coral Coast", "creature", "friendly-reef-seahorse", "Seahorses use their curled tails to anchor themselves among reef vegetation and move with small fin beats.", ""),
    ("bubble-ray", "Bubble ray", "Coral Coast", "creature", "friendly-bubble-ray", "Rays glide by rippling their broad pectoral fins, a motion that helps them move efficiently through water.", ""),
    ("reef-octopus", "Reef octopus", "Coral Coast", "creature", "friendly-reef-octopus", "Octopuses explore reef crevices with flexible arms and can change colour to blend with their surroundings.", ""),
    ("reef-crab", "Reef crab", "Coral Coast", "creature", "walker", "Sideways locomotion is a defining feature of true crabs; comparative research traces this gait to a shared ancestor.", "https://pubmed.ncbi.nlm.nih.gov/18089130/"),
    ("reef-fish", "Reef butterflyfish", "Coral Coast", "creature", "flyer", "Reef butterflyfish have compressed bodies that help them manoeuvre around reefs and crevices.", "https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/reef-butterflyfish/"),
    ("reef-snapper", "Gray snapper", "Coral Coast", "creature", "shooter", "Gray snappers are opportunistic predators; adults feed on small fish, shrimp, crabs and other invertebrates.", "https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/gray-snapper/"),
    ("clownfish", "Clownfish", "Coral Coast", "creature", "clownfish", "Clownfish live among sea anemones; a protective mucus coating helps them avoid the anemone’s stinging cells.", "https://ocean.si.edu/ocean-life/fish/clownfish-their-host-anemone"),
    ("coral-warden", "Coral Warden", "Coral Coast", "guardian", "coral-warden", "Launches arcing fire lobs at the diver; the second phase increases the volley from two shots to three and attacks faster.", ""),
    ("ruin-shrimp", "Temple cleaner shrimp", "Sunken Ruins", "creature", "friendly-ruin-shrimp", "Cleaner shrimp pick food and parasites from larger animals and often shelter in rocky crevices.", ""),
    ("ruin-turtle", "Ancient sea turtle", "Sunken Ruins", "creature", "friendly-ruin-turtle", "Sea turtles are air-breathing reptiles that can travel long distances between feeding and nesting areas.", ""),
    ("ruin-seahorse", "Temple seahorse", "Sunken Ruins", "creature", "friendly-ruin-seahorse", "Seahorses are slow swimmers that use their curled tails to hold onto nearby structures.", ""),
    ("razorfin", "Razorfin", "Sunken Ruins", "creature", "razorfin", "Fast pelagic predators often have streamlined bodies that reduce drag as they swim.", "https://repository.library.noaa.gov/view/noaa/40596/noaa_40596_DS1.pdf"),
    ("queen-angelfish", "Queen angelfish", "Sunken Ruins", "creature", "angelfish", "Queen angelfish are associated with tropical western Atlantic reefs and feed mainly on sponges.", "https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/queen-angelfish/"),
    ("piranha", "Red-bellied piranha", "Sunken Ruins", "creature", "piranha", "Red-bellied piranhas are South American freshwater fish; they are not reef or ocean animals.", "https://wildlife.ca.gov/Conservation/Invasives/Species/Characidae"),
    ("ruin-colossus", "Ruin Colossus", "Sunken Ruins", "guardian", "ruin-colossus", "Fires a five-shard ice fan aimed at the diver; the second phase shortens the interval between volleys.", ""),
    ("abyss-jelly", "Abyss jelly", "Deep Sea Trench", "creature", "friendly-abyss-jelly", "Many deep-sea animals use bioluminescence, producing light through chemical reactions to communicate or lure prey.", ""),
    ("echo-squid", "Echo squid", "Deep Sea Trench", "creature", "friendly-echo-squid", "Squid use jet propulsion, drawing water into the mantle cavity and expelling it to move.", ""),
    ("glass-eel", "Glass eel", "Deep Sea Trench", "creature", "friendly-glass-eel", "Eels have elongated bodies and move with wave-like undulations that help them pass through narrow spaces.", ""),
    ("electric-ray", "Electric ray", "Deep Sea Trench", "creature", "electricRay", "Electric rays can produce an electrical discharge using specialised organs derived from muscle tissue.", "https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/pacific-electric-ray/"),
    ("moray-eel", "Moray eel", "Deep Sea Trench", "creature", "undertowEel", "Moray eels are secretive fish that shelter in caves and crevices, often waiting with only their heads exposed.", "https://ocean.si.edu/ocean-life/fish/eel-embedded"),
    ("swordfish", "Swordfish", "Deep Sea Trench", "creature", "swordfish", "Swordfish are powerful open-ocean swimmers and use their long bill when hunting prey.", "https://www.fisheries.noaa.gov/species/north-atlantic-swordfish"),
    ("abyss-emperor", "Abyss Emperor", "Deep Sea Trench", "guardian", "abyss-emperor", "Fires a straight shot, telegraphs a charge toward the diver, then dashes across the arena; the sequence repeats faster in phase two.", ""),
    ("kelp-seahorse", "Kelp seahorse", "Kelp Forest", "creature", "friendly-kelp-seahorse", "Seahorses cling to seaweed with their prehensile tails and are well suited to sheltered habitats.", ""),
    ("leaf-ray", "Leaf ray", "Kelp Forest", "creature", "friendly-leaf-ray", "Rays are cartilaginous fish whose flattened bodies and broad fins help them glide above the seabed.", ""),
    ("kelp-otter", "Kelp otter", "Kelp Forest", "creature", "friendly-kelp-otter", "Sea otters often rest in kelp beds and may wrap themselves in kelp to avoid drifting away.", ""),
    ("pufferfish", "Pufferfish", "Kelp Forest", "creature", "bubbleMine", "Many pufferfish inflate by taking water into an expandable stomach when threatened.", "https://ocean.si.edu/ocean-life/fish/pufferfishes-and-their-relatives"),
    ("lionfish", "Lionfish", "Kelp Forest", "creature", "lionfish", "Lionfish use broad, fan-like fins to corner prey; their separated spines are venomous.", "https://oceanservice.noaa.gov/facts/lionfish-facts.html"),
    ("lanternfish", "Lanternfish", "Kelp Forest", "creature", "lanternfish", "Lanternfish have light-producing organs called photophores and are important participants in deep-ocean food webs.", "https://ocean.si.edu/ocean-life/fish/lanternfish"),
    ("kelp-guardian", "Kelp Guardian", "Kelp Forest", "guardian", "kelp-guardian", "Can summon up to three minions before firing radial bursts of eight shards, increasing to ten in the second phase.", ""),
    ("ice-seal", "Ice shelf seal", "Arctic Ice Shelf", "creature", "friendly-ice-seal", "Seals use insulating blubber and dense fur to retain heat in cold marine environments.", ""),
    ("snow-jelly", "Snow jelly", "Arctic Ice Shelf", "creature", "friendly-snow-jelly", "Jellyfish drift with currents and use trailing tentacles to capture tiny prey.", ""),
    ("ice-penguin", "Ice penguin", "Arctic Ice Shelf", "creature", "friendly-ice-penguin", "Penguins are flightless seabirds with streamlined bodies and flipper-like wings for swimming.", ""),
    ("antarctic-icefish", "Arctic cod", "Arctic Ice Shelf", "creature", "frostWisp", "Arctic cod are abundant pelagic fish of Arctic and sub-Arctic marine ecosystems; they are also associated with sea ice.", "https://www.fisheries.noaa.gov/resource/document/arctic-cod-boreogadus-saida-age-and-growth-research"),
    ("ice-leviathan", "Ice Leviathan", "Arctic Ice Shelf", "guardian", "ice-leviathan", "Repositions near the diver and fires a 12-projectile radial barrage; phase two adds a second teleport-and-barrage hop.", ""),
    ("vent-crab", "Vent crab", "Hadal Depths", "creature", "friendly-vent-crab", "Hydrothermal vent communities rely on chemosynthesis, where microbes use chemical energy rather than sunlight.", ""),
    ("glow-squid", "Glow squid", "Hadal Depths", "creature", "friendly-glow-squid", "Some deep-sea squid produce light, which may help with camouflage, communication or confusing predators.", ""),
    ("vent-shrimp", "Vent shrimp", "Hadal Depths", "creature", "friendly-vent-shrimp", "Some hydrothermal vent shrimp host bacteria that use chemicals from vent fluids as an energy source.", ""),
    ("hadal-sovereign", "Hadal Sovereign", "Hadal Depths", "guardian", "hadal-sovereign", "Fires a directed projectile, telegraphs a charge toward the diver, then dashes; phase two shortens the attack interval.", ""),
    ("rune-fox", "Runic snow fox", "Nordic Realms", "creature", "friendly-rune-fox", "Arctic foxes are adapted to cold climates with insulating fur and compact bodies that conserve heat.", ""),
    ("aurora-ray", "Aurora ray", "Nordic Realms", "creature", "friendly-aurora-ray", "Many rays rest on or near the seafloor and use their broad fins for smooth swimming.", ""),
    ("fjord-whale", "Fjord whale", "Nordic Realms", "creature", "friendly-fjord-whale", "Whales use sound to communicate and navigate, especially where visibility is limited.", ""),
    ("great-barracuda", "Great barracuda", "Nordic Realms", "creature", "barracuda", "Great barracuda inhabit tropical and subtropical seas, commonly around reefs, seagrass beds and mangroves.", "https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/great-barracuda/"),
    ("frost-jotunn", "Frost Jötunn", "Nordic Realms", "guardian", "frost-jotunn", "Fires a five-shard ice fan toward the diver; phase two shortens the interval between attacks.", ""),
    ("fan-coral", "Fan coral", "Coral Coast", "flora", "flora-fan-coral", "Fan coral forms branching colonies that sway gently with passing currents.", ""),
    ("sea-anemone", "Reef sea anemone", "Coral Coast", "flora", "flora-sea-anemone", "Sea anemones anchor to hard surfaces and extend soft tentacles into the current.", ""),
    ("reef-sponge", "Reef sponge", "Coral Coast", "flora", "flora-reef-sponge", "Reef sponges filter tiny particles from seawater through porous bodies.", ""),
    ("temple-kelp", "Temple kelp", "Sunken Ruins", "flora", "flora-temple-kelp", "Long bronze-green fronds grow from cracks in the flooded temple stonework.", ""),
    ("stone-anemone", "Stone anemone", "Sunken Ruins", "flora", "flora-stone-anemone", "A hardy anemone clings to ancient masonry and opens in sheltered water.", ""),
    ("ruin-sponge", "Ruin sponge", "Sunken Ruins", "flora", "flora-ruin-sponge", "Muted sponge colonies slowly reclaim submerged pillars and fallen blocks.", ""),
    ("abyss-vine", "Abyss vine", "Deep Sea Trench", "flora", "flora-abyss-vine", "Pale, threadlike growths trail from the trench walls where sunlight never reaches.", ""),
    ("ghost-coral", "Ghost coral", "Deep Sea Trench", "flora", "flora-ghost-coral", "Translucent coral-like colonies stand out against the dark trench rock.", ""),
    ("void-sponge", "Void sponge", "Deep Sea Trench", "flora", "flora-void-sponge", "Deep-water sponges filter the sparse organic matter drifting through the abyss.", ""),
    ("giant-kelp", "Giant kelp", "Kelp Forest", "flora", "flora-giant-kelp", "Giant kelp grows in tall underwater forests, providing shelter for marine life.", ""),
    ("ribbon-grass", "Ribbon seagrass", "Kelp Forest", "flora", "flora-ribbon-grass", "Ribbon-like seagrass blades bend together as currents pass through the forest.", ""),
    ("kelp-bloom", "Kelp bloom", "Kelp Forest", "flora", "flora-kelp-bloom", "Small golden kelp floats add colour to the shaded forest canopy.", ""),
    ("ice-algae", "Ice algae", "Arctic Ice Shelf", "flora", "flora-ice-algae", "Microscopic algae can grow within sea ice and support polar food webs.", ""),
    ("frost-kelp", "Frost kelp", "Arctic Ice Shelf", "flora", "flora-frost-kelp", "Short, cold-water fronds cling beneath the ice shelf in sheltered pockets.", ""),
    ("snow-anemone", "Snow anemone", "Arctic Ice Shelf", "flora", "flora-snow-anemone", "A pale anemone opens among icy rocks where currents bring drifting food.", ""),
    ("vent-tubeweed", "Vent tubeweed", "Hadal Depths", "flora", "flora-vent-tubeweed", "Tube-dwelling vent communities thrive on chemical energy supplied by seafloor fluids.", ""),
    ("sulfur-fan", "Sulfur fan", "Hadal Depths", "flora", "flora-sulfur-fan", "Yellow fan-shaped growths cluster near mineral-rich hydrothermal vent fields.", ""),
    ("thermal-moss", "Thermal moss", "Hadal Depths", "flora", "flora-thermal-moss", "Dense mats of microbial growth colour the warm rock around deep-sea vents.", ""),
    ("rune-kelp", "Rune kelp", "Nordic Realms", "flora", "flora-rune-kelp", "Dark fronds marked by pale bands sway beneath the cold northern waters.", ""),
    ("aurora-reed", "Aurora reed", "Nordic Realms", "flora", "flora-aurora-reed", "Slender glowing reeds shimmer softly in the cold fjord currents.", ""),
    ("fjord-bloom", "Fjord bloom", "Nordic Realms", "flora", "flora-fjord-bloom", "Small hardy blooms brighten sheltered rock ledges beneath the northern sea.", ""),
    # Secondary campaign flora are port-authored species with stable save IDs.
    ("sea-fan", "Sea fan", "Coral Coast", "flora", "flora-sea-fan", "A branching fan-shaped colony spreads its delicate structure into the reef current.", ""),
    ("tube-sponge", "Tube sponge", "Coral Coast", "flora", "flora-tube-sponge", "A cluster of narrow tubes filters the water along a sheltered reef ledge.", ""),
    ("pearl-anemone", "Pearl anemone", "Coral Coast", "flora", "flora-pearl-anemone", "Pale tentacles open around a bright central disc on the sandy reef floor.", ""),
    ("urn-kelp", "Urn kelp", "Sunken Ruins", "flora", "flora-urn-kelp", "Cup-shaped fronds rise from cracks between the submerged temple stones.", ""),
    ("relic-fan", "Relic fan", "Sunken Ruins", "flora", "flora-relic-fan", "A broad fan of rigid fronds grows across the face of an ancient stone block.", ""),
    ("mosaic-coral", "Mosaic coral", "Sunken Ruins", "flora", "flora-mosaic-coral", "Small coloured plates form a patchwork colony on the ruined masonry.", ""),
    ("abyssal-ribbon", "Abyssal ribbon", "Deep Sea Trench", "flora", "flora-abyssal-ribbon", "Long pale ribbons trail from the trench wall in the slow deep current.", ""),
    ("ghost-tube-coral", "Ghost tube coral", "Deep Sea Trench", "flora", "flora-ghost-tube-coral", "Translucent tubes rise in clusters from the dark trench floor.", ""),
    ("lantern-sponge", "Lantern sponge", "Deep Sea Trench", "flora", "flora-lantern-sponge", "Small points of light mark the openings of this deep-water sponge colony.", ""),
    ("spiral-kelp", "Spiral kelp", "Kelp Forest", "flora", "flora-spiral-kelp", "Twisting fronds coil upward through the shaded kelp canopy.", ""),
    ("bladderwrack", "Bladderwrack", "Kelp Forest", "flora", "flora-bladderwrack", "Air-filled pods lift flexible fronds above the forest floor.", ""),
    ("seagrass-plume", "Seagrass plume", "Kelp Forest", "flora", "flora-seagrass-plume", "A plume of narrow blades bends together as the current moves through the meadow.", ""),
    ("brinicle-algae", "Brinicle algae", "Arctic Ice Shelf", "flora", "flora-brinicle-algae", "Dark algae trace the cold channels beneath the edge of the ice shelf.", ""),
    ("glacier-ribbon", "Glacier ribbon", "Arctic Ice Shelf", "flora", "flora-glacier-ribbon", "Thin blue-green fronds hang from sheltered ledges below the ice.", ""),
    ("frost-star", "Frost star", "Arctic Ice Shelf", "flora", "flora-frost-star", "A star-shaped colony clings to the icy rock beside the frozen waterline.", ""),
    ("vent-plume", "Vent plume", "Hadal Depths", "flora", "flora-vent-plume", "A pale plume of tube growth clusters around a warm mineral vent.", ""),
    ("sulfur-lace", "Sulfur lace", "Hadal Depths", "flora", "flora-sulfur-lace", "Fine yellow threads form a lace-like mat across the mineral-rich stone.", ""),
    ("glass-tubeweed", "Glass tubeweed", "Hadal Depths", "flora", "flora-glass-tubeweed", "Clear, rigid tubes rise from the warm seafloor in tight groups.", ""),
    ("rune-fan", "Rune fan", "Nordic Realms", "flora", "flora-rune-fan", "A dark fan-shaped colony carries pale bands along each branching frond.", ""),
    ("aurora-lily", "Aurora lily", "Nordic Realms", "flora", "flora-aurora-lily", "Softly glowing petals open between the rocks of a sheltered northern fjord.", ""),
    ("fjord-sea-lace", "Fjord sea lace", "Nordic Realms", "flora", "flora-fjord-sea-lace", "Fine branching strands form a pale lace-like mat beneath the northern water.", ""),
)
REALM_REWARDS = (
    ("Coral Coast", "Coral Bloom", "✿"),
    ("Sunken Ruins", "Ruins Sigil", "◇"),
    ("Deep Sea Trench", "Abyss Star", "✧"),
    ("Kelp Forest", "Kelp Spiral", "❧"),
    ("Arctic Ice Shelf", "Ice Flake", "❄"),
    ("Hadal Depths", "Hadal Eye", "◉"),
    ("Nordic Realms", "Runic Wave", "ᚱ"),
)
SPECIES_BY_ID = {entry[0]: entry for entry in SPECIES_CATALOG}
SPECIES_BY_TYPE = {entry[4]: entry for entry in SPECIES_CATALOG if entry[3] in ("creature", "flora")}
SPECIES_BY_GUARDIAN = {entry[4]: entry for entry in SPECIES_CATALOG if entry[3] == "guardian"}
SPECIES_IDS = frozenset(SPECIES_BY_ID)


def sanitize_species_ids(values):
    if not isinstance(values, (list, tuple, set)):
        return []
    return list(dict.fromkeys(value for value in values if isinstance(value, str) and value in SPECIES_IDS))


def realm_progress(discovered):
    known = set(sanitize_species_ids(discovered))
    result = []
    for realm, reward, mark in REALM_REWARDS:
        entries = [entry for entry in SPECIES_CATALOG if entry[2] == realm]
        found = sum(entry[0] in known for entry in entries)
        result.append((realm, found, len(entries), reward, mark, found == len(entries)))
    return result


def nearest_species(enemies, guardians, origin, discovered, radius=680.0, ambient=()):
    """Return nearest unrecorded living catalogue target in sonar radius."""
    known = set(sanitize_species_ids(discovered))
    ox, oy = origin
    nearest = None
    nearest_distance = float(radius)

    def consider(target, species):
        nonlocal nearest, nearest_distance
        if species is None or species[0] in known or getattr(target, "dead", False) or getattr(target, "defeated", False):
            return
        x = float(target.x) + float(getattr(target, "w", getattr(target, "width", 0))) / 2
        y = float(target.y) + float(getattr(target, "h", getattr(target, "height", 0))) / 2
        distance = math.hypot(x - ox, y - oy)
        if distance <= nearest_distance:
            nearest = (species, distance)
            nearest_distance = distance

    for enemy in enemies:
        consider(enemy, SPECIES_BY_TYPE.get(getattr(enemy, "type", "")))
    for decoration in ambient:
        consider(decoration, SPECIES_BY_TYPE.get(getattr(decoration, "kind", "")))
    for boss in guardians:
        consider(boss, SPECIES_BY_GUARDIAN.get(getattr(boss, "id", "")))
    return nearest
