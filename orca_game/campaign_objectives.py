"""Initial objective copy for the authored campaign puzzle runtimes.

Requirements: OG-OBJECTIVE-001, OG-OBJECTIVE-002.
"""

from .puzzle import (
    LevelOnePuzzle, LevelTwoPuzzle, LevelThreePuzzle, LevelFourPuzzle,
)
from .level_five import LevelFivePuzzle
from .level_six import LevelSixPuzzle
from .level_seven import LevelSevenPuzzle
from .level_eight import LevelEightPuzzle
from .level_nine import LevelNinePuzzle
from .level_ten import LevelTenPuzzle
from .level_eleven import LevelElevenPuzzle
from .level_twelve import LevelTwelvePuzzle
from .level_thirteen import LevelThirteenPuzzle
from .level_fourteen import LevelFourteenPuzzle
from .level_fifteen import LevelFifteenPuzzle
from .level_sixteen import LevelSixteenPuzzle
from .level_seventeen import LevelSeventeenPuzzle
from .level_eighteen import LevelEighteenPuzzle
from .level_nineteen import LevelNineteenPuzzle
from .level_twenty import LevelTwentyPuzzle
from .level_twenty_one import LevelTwentyOnePuzzle


_CAMPAIGN_INITIAL_OBJECTIVES = {
    LevelOnePuzzle: "Awaken all six reef devices to open the exit.",
    LevelTwoPuzzle: "Follow the anemone sequence and move the pearl shell onto its plate. Optional: whistle with C to call the glowfish/crystal; use V for a harmony pulse.",
    LevelThreePuzzle: "Restore the Tide Heart and Glow Heart. Use Q to reveal the hidden echo shell.",
    LevelFourPuzzle: "Move the iron relic into its cradle, then align all three guardian mirrors.",
    LevelFivePuzzle: "Open the reservoir and west-current valves, repel the relic, then power the archive lift.",
    LevelSixPuzzle: "Seat the magnetic core in both cradles, focus the mirror, then open both pressure valves.",
    LevelSevenPuzzle: "Navigate the Echo Caverns using sonar to reveal hidden passages and follow the resonant path to the exit.",
    LevelEightPuzzle: "Use sonar to read the absorbing, hollow and stone returns; align both baffles, activate the regulator and set the final deflector.",
    LevelNinePuzzle: "Stabilize the three rift anchors. Use sonar to reveal the hidden current anchor and expose the Abyss Emperor core.",
    LevelTenPuzzle: "Wake the seedling bud, align the kelp fan, activate the side-root switch, then command the kelp sprite to open the heart root gate. Hold E at a root anchor and release to launch.",
    LevelElevenPuzzle: "Ring the amber, teal and violet spore bells in order, align the crosswind fan, fold the mooncap frond, then command the spore sprite to wake the central bloom. Activate the garden lure to attract the glowfish; hold and release E at the spore anchor.",
    LevelTwelvePuzzle: "Open the tide valve and align its light beam, restore the three spore pillars in order, then seat the seed stone. Command the kelp sprite to open the eastern current; hold and release E at either root anchor.",
    LevelThirteenPuzzle: "Align the shore mirror to split cyan and amber light, route the blue beam to the frost receiver, then activate it to unlock the aurora mirror. Watch your air and surface at the five under-ice breathing holes.",
    LevelFourteenPuzzle: "Moor the western, middle and eastern ice floes in sequence, opening each crossing current.",
    LevelFifteenPuzzle: "Restore the low, vault and crown aurora beacons in order. Use sonar to reveal the hidden archive receiver, align the prism wheel and expose the Ice Leviathan heart.",
    LevelSixteenPuzzle: "Open the north station valve, carry its pressure core into the cradle, align the deflector, then use sonar to find the sponge gallery relay and open the lower transit lock.",
    LevelSeventeenPuzzle: "Reveal the smoker receiver, align both basalt baffles, fire the pressure burst to seat the core, then stabilize the regulator.",
    LevelEighteenPuzzle: "Open the engine intake valve, align its deflector to route light into the intake prism, then use sonar to reveal and activate the hidden echo coil. Open the pressure coil, focus the engine light coil to the engine prism, and restart the engine heart. At the throne, activate the Pressure Core Station during the Hadal Sovereign recovery window.",
    LevelNineteenPuzzle: "Restore the shore, tide and sky runes in order; align the fjord gate with the prism. Optional: record and replay Norn's Shade to hold the memory plate.",
    LevelTwentyPuzzle: "Reconnect both World Tree roots, open the current, restore the hidden runes, tune the polarity anchors and focus the mirror into the prism.",
    LevelTwentyOnePuzzle: "Restore the three fjord runes, open the World Root current, attract the root into its cradle, align the sanctum wheel and awaken the aurora seal. Use Q near the Frost Jötunn rune station to expose its heart. Optional co-op cache: Player 1 holds Dawn while Player 2 holds Dusk; the solo release works when only one diver is active.",
}


def initial_campaign_objective(puzzle) -> str:
    """Return authored startup guidance for an exact campaign puzzle runtime."""
    try:
        return _CAMPAIGN_INITIAL_OBJECTIVES[type(puzzle)]
    except KeyError as exc:
        raise TypeError(
            f"No initial objective is registered for {type(puzzle).__name__}."
        ) from exc



_CAMPAIGN_COMPLETION_MESSAGES = {
    LevelOnePuzzle: "The reef gate is awake. Swim to the exit.",
    LevelTwoPuzzle: "The garden lantern is lit. Swim to the exit.",
    LevelThreePuzzle: "The three reef hearts are restored. Enter the Coral Warden arena.",
    LevelFourPuzzle: "The three guardian mirrors are aligned. Swim to the vault exit.",
    LevelFivePuzzle: "The archive lift is powered. Swim to the exit.",
    LevelSixPuzzle: "The Colossus Sanctuary is powered. Swim to the guardian arena.",
    LevelEightPuzzle: "The rift gate is stabilized. Swim to the exit.",
    LevelNinePuzzle: "The rift anchors are stabilized. Enter the Abyss Emperor arena.",
    LevelTenPuzzle: "All three root gates are open. Swim to the exit.",
    LevelElevenPuzzle: "The Mooncap Bloom is awake. Swim to the exit.",
    LevelTwelvePuzzle: "The Kelp Cathedral is restored. Swim to the Kelp Guardian.",
    LevelThirteenPuzzle: "The Frozen Labyrinth's aurora route is lit. Swim to the exit.",
    LevelFourteenPuzzle: "All three ice floes are moored and their crossing currents are open. Swim to the exit.",
    LevelFifteenPuzzle: "The Aurora Vault is restored. Use sonar near the Ice Leviathan to expose its heart.",
    LevelSixteenPuzzle: "The Hadal transit network is equalized. Swim to the exit.",
    LevelSeventeenPuzzle: "The Black Smoker Fields are stabilized. Swim to the exit.",
    LevelEighteenPuzzle: "The Abyssal Engine is restarted. Enter the Pressure Throne and expose the Hadal Sovereign.",
    LevelNineteenPuzzle: "The Rune Fjords are restored. Swim to the exit.",
    LevelTwentyPuzzle: "The World Tree roots are reconnected. Swim to the exit.",
}


def campaign_completion_message(puzzle) -> str:
    """Return completion guidance for an exact campaign puzzle runtime."""
    return _CAMPAIGN_COMPLETION_MESSAGES.get(
        type(puzzle),
        "All three echo beacons are active. Swim to the exit; the memory cache is optional.",
    )
