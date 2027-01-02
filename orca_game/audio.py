"""Original synthesized soundtrack and gameplay audio feedback.

No external audio assets are required. The music scheduler is driven by the
main Pygame loop, so it remains compatible with desktop SDL and Pygbag.


Requirements: OG-AUDIO-001, OG-AUDIO-002, OG-AUDIO-003, OG-AUDIO-004, OG-AUDIO-005, OG-AUDIO-006.
"""
from __future__ import annotations

from array import array
from datetime import date
import math

import pygame


NOTE = {
 "B2":123.47,"B3":246.94,"C3":130.81,"D3":146.83,"E3":164.81,"F3":174.61,"G3":196.00,"A3":220.00,
 "C4":261.63,"D4":293.66,"E4":329.63,"F4":349.23,"G4":392.00,"A4":440.00,"B4":493.88,
 "C5":523.25,"D5":587.33,"E5":659.25,"F5":698.46,"G5":783.99,"A5":880.00,"B5":987.77,"C6":1046.50,"D6":1174.66,"REST":0.0,
}
def _track(bpm, melody, bass):
 return {"bpm":bpm,"melody":tuple(melody),"bass":tuple(bass)}
BASE_TRACKS = {
"gameplay":_track(112,[NOTE[n] for n in ("C5 G4 A4 E4 G4 E4 D4 REST C5 G4 A4 E4 D5 C5 G4 REST").split()],
 [NOTE[n] for n in ("C3 C3 G3 G3 A3 A3 G3 G3 F3 F3 E3 E3 D3 D3 G3 G3").split()]),
"boss-1":_track(142,[NOTE[n] for n in ("C5 C5 G4 C5 D5 C5 A4 G4 C5 E5 D5 C5 G4 A4 G4 REST").split()],[NOTE[n] for n in ("C3 C3 G3 C3 F3 F3 G3 G3 A3 A3 E3 E3 G3 G3 C3 C3").split()]),
"boss-2":_track(154,[NOTE[n] for n in ("A4 E5 D5 E5 G5 E5 D5 C5 A4 C5 E5 G5 E5 D5 C5 REST").split()],[NOTE[n] for n in ("A3 A3 E3 E3 G3 G3 D3 D3 F3 F3 C3 C3 E3 E3 A3 A3").split()]),
"boss-3":_track(132,[NOTE[n] for n in ("E5 D5 C5 G4 E5 G5 E5 D5 C5 D5 E5 C5 A4 G4 E4 REST").split()],[NOTE[n] for n in ("E3 E3 B2 B2 C3 C3 G3 G3 A3 A3 E3 E3 D3 D3 E3 E3").split()]),
"boss-4":_track(166,[NOTE[n] for n in ("G5 E5 G5 A5 G5 E5 D5 E5 C5 E5 G5 E5 D5 C5 A4 REST").split()],[NOTE[n] for n in ("G3 G3 D3 D3 E3 E3 B2 B2 C3 C3 G3 G3 A3 A3 D3 D3").split()]),
"boss-5":_track(124,[NOTE[n] for n in ("C6 G5 A5 E5 F5 C5 D5 G5 A5 E5 G5 C6 B4 G5 C6 REST").split()],[NOTE[n] for n in ("C3 G3 A3 E3 F3 C3 D3 G3 A3 E3 G3 C3 G3 G3 C3 C3").split()]),
"boss-6":_track(148,[NOTE[n] for n in ("F5 C5 G4 B4 D5 B4 G4 REST E5 G5 D5 B4 A4 G4 E4 REST").split()],[NOTE[n] for n in ("E3 E3 B2 B2 G3 G3 D3 D3 E3 E3 B2 B2 A3 A3 E3 E3").split()]),
"boss-7":_track(160,[NOTE[n] for n in ("D5 A4 D5 F5 E5 D5 A4 REST D5 F5 A5 G5 F5 E5 D5 REST").split()],[NOTE[n] for n in ("D3 D3 A3 A3 F3 F3 C3 C3 D3 D3 A3 A3 G3 G3 D3 D3").split()]),
}
ECHO_MOTIF_ORDER=(0,2,1,3,4,6,5,7,8,10,9,11,12,14,13,15)
def _make_echo_track(source,bpm,semitones):
 ratio=2**(semitones/12)
 def remix(notes):
  return tuple(0.0 if notes[i]==0 else notes[i]*ratio*(2 if step%8==7 else 1) for step,i in enumerate(ECHO_MOTIF_ORDER))
 melody=remix(source["melody"]); bass=tuple(0.0 if n==0 else n/2 for n in remix(source["bass"]))
 return _track(bpm,melody,bass)
FINAL_TRACK=_track(174,[NOTE[n] for n in ("C6 G5 E5 C5 D5 A5 F5 D5 E5 B5 G5 E5 F5 C6 A5 REST").split()],
 [NOTE[n] for n in ("C3 G3 C4 G3 D3 A3 D4 A3 E3 B3 E4 B3 F3 C4 F4 C4").split()])
# Original, bell-forward seasonal melody (not an arrangement of an existing carol).
CHRISTMAS_TRACK=_track(104,
 [NOTE[n] for n in ("G5 E5 G5 C6 B5 A5 G5 D5 E5 G5 A5 F5 E5 D5 C5 REST").split()],
 [NOTE[n] for n in ("C3 G3 C3 G3 F3 C3 G3 D3 C3 G3 F3 C3 G3 G3 C3 G3").split()])

def is_christmas_music_date(current_date: date | None = None) -> bool:
    """Return true for the inclusive December 24–31 seasonal music window."""
    current_date = date.today() if current_date is None else current_date
    return current_date.month == 12 and 24 <= current_date.day <= 31

TRACKS={**BASE_TRACKS,"convergence":FINAL_TRACK,"christmas":CHRISTMAS_TRACK,
 "echo-1":_make_echo_track(BASE_TRACKS["boss-1"],158,2),"echo-2":_make_echo_track(BASE_TRACKS["boss-2"],168,-2),
 "echo-3":_make_echo_track(BASE_TRACKS["boss-3"],146,3),"echo-4":_make_echo_track(BASE_TRACKS["boss-4"],176,-2),
 "echo-5":_make_echo_track(BASE_TRACKS["boss-5"],138,-3),"echo-6":_make_echo_track(BASE_TRACKS["boss-6"],154,2),
 "echo-7":_make_echo_track(BASE_TRACKS["boss-7"],166,-1)}
BOSS_IDS={"coral-warden":"boss-1","ruin-colossus":"boss-2","abyss-emperor":"boss-3","kelp-guardian":"boss-4",
 "ice-leviathan":"boss-5","hadal-sovereign":"boss-6","frost-jotunn":"boss-7","primordial-convergence":"convergence",
 "coral-warden-ascendant":"echo-1","ruin-colossus-echo":"echo-2","abyss-emperor-void":"echo-3","kelp-guardian-thorn":"echo-4",
 "ice-leviathan-whiteout":"echo-5","hadal-sovereign-pressure":"echo-6","frost-jotunn-ragnarok":"echo-7"}
CAMPAIGN_SCALES = (
    (523.25, 587.33, 659.25, 783.99, 880.0, 1046.5),
    (493.88, 587.33, 659.25, 739.99, 880.0, 987.77),
    (440.0, 523.25, 587.33, 659.25, 783.99, 880.0),
    (392.0, 493.88, 587.33, 659.25, 783.99, 987.77),
    (523.25, 622.25, 698.46, 783.99, 932.33, 1046.5),
    (392.0, 466.16, 587.33, 698.46, 783.99, 932.33),
    (440.0, 493.88, 587.33, 659.25, 880.0, 987.77),
)
ECHO_SCALES = (
    (587.33, 698.46, 783.99, 987.77, 1174.66, 1396.91),
    (523.25, 622.25, 739.99, 880.0, 1046.5, 1244.51),
    (440.0, 554.37, 659.25, 830.61, 987.77, 1174.66),
    (493.88, 587.33, 739.99, 880.0, 1046.5, 1318.51),
    (523.25, 659.25, 783.99, 932.33, 1108.73, 1318.51),
    (466.16, 587.33, 698.46, 830.61, 987.77, 1174.66),
    (440.0, 523.25, 659.25, 783.99, 932.33, 1108.73),
)
CAMPAIGN_MOTIF_DEVICE_IDS = {
    1: ("outer-bud", "bubble-vent", "shell-organism", "nursery-bud", "reef-anemone", "gate-bud"),
    2: ("blue-anemone", "crosscurrent-anemone", "hollow-anemone", "garden-lantern", "garden-shell-weight", "shell-plate"),
    3: ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"),
    4: ("forecourt-magnet", "forecourt-iron-relic", "forecourt-magnetic-cradle", "forecourt-mirror", "gallery-mirror", "court-mirror", "forecourt-prism", "gallery-prism", "guardian-prism"),
    5: ("reservoir-gate", "west-current-gate", "archive-polarity-control", "archive-iron-relic", "archive-magnetic-cradle", "east-waterwheel-gate", "archive-weight", "archive-cradle"),
    6: ("colossus-attractor", "colossus-core-cradle-west", "colossus-repeller", "colossus-magnetic-core", "colossus-core-cradle-east", "weight-gallery", "colossus-pressure-plate", "observatory-mirror", "colossus-prism", "engine-valve-a", "engine-valve-b"),
    7: ("mouth-beacon", "gallery-beacon", "vault-beacon", "resonant-crystal"),
    8: ("basalt-baffle-a", "basalt-baffle-b", "crystal-regulator", "rift-vent"),
    9: ("echo-anchor", "current-anchor", "light-anchor", "rift-resonant-crystal"),
    10: ("seedling-bud", "kelp-fan", "side-root-switch", "heart-root-gate"),
    11: ("amber-spore-bell", "teal-spore-bell", "violet-spore-bell", "crosswind-fan", "mooncap-frond", "central-bloom"),
    12: ("tide-valve", "tide-deflector", "tide-receiver", "spore-pillar-a", "spore-pillar-b", "spore-pillar-c", "root-seed-stone", "root-cradle"),
    13: ("shore-mirror", "blue-mirror", "hidden-frost-receiver", "aurora-mirror", "shore-prism", "shore-ice-prism", "frost-prism", "aurora-prism"),
    14: ("west-floe", "west-mooring", "west-current-valve", "middle-floe", "middle-mooring", "middle-current-valve", "east-floe", "east-mooring", "east-current-valve"),
    15: ("low-beacon", "vault-beacon", "hidden-archive-receiver", "crown-beacon", "prism-wheel", "aurora-prism", "aurora-ice-prism"),
    16: ("north-station-valve", "north-pressure-core", "north-pressure-cradle", "north-deflector", "hidden-sponge-receiver", "lower-lock-valve", "transit-relief-wheel"),
    17: ("hidden-smoker-receiver", "west-basalt-baffle", "smoker-burst-valve", "smoker-core", "smoker-cradle", "east-basalt-baffle", "smoker-regulator"),
    18: ("intake-valve", "intake-deflector", "hidden-echo-receiver", "pressure-coil", "light-coil", "intake-prism", "engine-prism", "engine-heart"),
    19: ("shore-rune", "tide-rune", "sky-rune", "fjord-gate", "fjord-prism"),
    20: ("west-root-weight", "west-root-plate", "root-current-valve", "yggdrasil-gravity-anchor", "yggdrasil-repel-anchor", "hidden-root-rune-a", "hidden-root-rune-b", "east-root-weight", "east-root-plate", "world-tree-mirror", "world-root-prism"),
    21: ("fjord-rune-a", "fjord-rune-b", "fjord-rune-c", "root-valve", "ragnarok-gravity-anchor", "root-anchor", "root-cradle", "hidden-aurora-receiver", "sanctum-wheel", "sanctum-prism"),
}
ECHO_MOTIF_DEVICE_IDS = {
    1: ("echo-pearl-a", "echo-pearl-b", "echo-pearl-c", "tidal-vane", "coral-crown-mirror", "coral-echo-prism", "tidal-gravity-anchor", "tidal-gravity-pearl", "tidal-gravity-cradle"),
    2: ("foundry-west-weight", "foundry-west-cradle", "resonance-switch", "foundry-east-weight", "foundry-east-cradle", "colossus-drum", "foundry-seal-mirror", "foundry-seal-prism", "foundry-gravity-anchor"),
    3: ("void-signature-a", "void-signature-b", "void-signature-c", "void-heart-anchor", "void-gravity-anchor", "void-orbit-shard", "void-orbit-cradle"),
    4: ("thorn-bloom-a", "thorn-bloom-b", "thorn-bloom-c", "thornheart-fan", "thornheart-seed", "thornheart-cradle", "thornheart-gravity-anchor", "thornheart-seal"),
    5: ("whiteout-mirror-a", "whiteout-prism-a", "whiteout-mirror-b", "whiteout-prism-b", "hidden-whiteout-shard", "whiteout-mirror-c", "whiteout-prism-c", "whiteout-gravity-anchor", "whiteout-ice-relic", "whiteout-ice-cradle"),
    6: ("deep-pressure-valve-a", "deep-pressure-valve-b", "deep-pressure-core", "deep-pressure-cradle", "pressure-gravity-anchor", "pressure-relief-wheel", "deep-pressure-seal"),
    7: ("echo-rune-a", "echo-rune-b", "echo-rune-c", "echo-root-valve", "echo-root-anchor", "echo-root-cradle", "echo-gravity-anchor", "ragnarok-echo-mirror", "ragnarok-echo-prism", "hidden-aurora-seal"),
}
MOTIF_REQUIRED_VALUES = {
    "garden-shell-weight": 2,
    "forecourt-magnet": 1, "forecourt-iron-relic": 1, "forecourt-mirror": 1, "gallery-mirror": 3, "court-mirror": 2,
    "archive-polarity-control": 2, "archive-iron-relic": 1, "archive-weight": 2,
    "colossus-attractor": 1, "colossus-repeller": 2, "colossus-magnetic-core": 2, "weight-gallery": 1, "observatory-mirror": 2,
    "resonant-crystal": 1, "basalt-baffle-a": 1, "basalt-baffle-b": 3, "rift-vent": 2, "rift-resonant-crystal": 1,
    "kelp-fan": 1, "crosswind-fan": 1, "tide-deflector": 1, "root-seed-stone": 1,
    "shore-mirror": 1, "blue-mirror": 3, "aurora-mirror": 2,
    "west-floe": 1, "middle-floe": 1, "east-floe": 1, "prism-wheel": 2,
    "north-pressure-core": 1, "north-deflector": 2, "transit-relief-wheel": 1,
    "west-basalt-baffle": 2, "smoker-core": 1, "east-basalt-baffle": 3,
    "intake-deflector": 2, "light-coil": 3, "fjord-gate": 1,
    "west-root-weight": 1, "yggdrasil-gravity-anchor": 1, "yggdrasil-repel-anchor": 2, "east-root-weight": 1, "world-tree-mirror": 2,
    "ragnarok-gravity-anchor": 1, "root-anchor": 1, "sanctum-wheel": 2,
    "tidal-vane": 1, "coral-crown-mirror": 2, "tidal-gravity-anchor": 1, "tidal-gravity-pearl": 1,
    "foundry-west-weight": 1, "foundry-east-weight": 1, "foundry-seal-mirror": 2, "foundry-gravity-anchor": 2,
    "void-gravity-anchor": 1, "void-orbit-shard": 1,
    "thornheart-fan": 2, "thornheart-seed": 1, "thornheart-gravity-anchor": 2,
    "whiteout-mirror-a": 1, "whiteout-mirror-b": 3, "whiteout-mirror-c": 2, "whiteout-gravity-anchor": 2, "whiteout-ice-relic": 1,
    "deep-pressure-core": 1, "pressure-gravity-anchor": 2, "pressure-relief-wheel": 1,
    "echo-root-anchor": 1, "echo-gravity-anchor": 1, "ragnarok-echo-mirror": 2,
}
CORAL_MOTIF_NOTES = {
    1: (("outer-bud", True, 523.25), ("bubble-vent", True, 659.25), ("shell-organism", True, 783.99), ("nursery-bud", True, 659.25), ("reef-anemone", True, 880.0), ("gate-bud", True, 1046.5)),
    2: (("blue-anemone", True, 587.33), ("crosscurrent-anemone", True, 698.46), ("hollow-anemone", True, 880.0), ("garden-shell-weight", 2, 698.46), ("shell-plate", True, 783.99), ("garden-lantern", True, 1174.66)),
    3: (("tide-heart", True, 523.25), ("glow-heart", True, 659.25), ("deep-echo-shell", True, 783.99), ("root-heart", True, 1046.5)),
}


def _build_motif_definition(game) -> dict | None:
    if game.is_convergence:
        return None
    if game.is_bonus:
        index = int(game.bonus_stage)
        required = ECHO_MOTIF_DEVICE_IDS.get(index)
        if required is None:
            return None
        scale = ECHO_SCALES[index - 1]
        rotation = (index * 2) % len(scale)
        notes = tuple(
            (device_id, MOTIF_REQUIRED_VALUES.get(device_id, True),
             round(scale[(step + rotation) % len(scale)] * (1.5 if step >= len(scale) else 1.0), 2))
            for step, device_id in enumerate(required[:16])
        )
        return {"bpm": 116 + index * 3, "notes": notes,
                "completion": tuple(note[2] for note in reversed(notes[:4]))}
    level = int(game.world.number)
    if level in CORAL_MOTIF_NOTES:
        notes = CORAL_MOTIF_NOTES[level]
        completion = (523.25, 659.25, 783.99, 1046.5) if level != 2 else (587.33, 698.46, 880.0, 1174.66)
        if level == 3:
            completion = (523.25, 659.25, 783.99, 1046.5)
        return {"bpm": {1: 112, 2: 116, 3: 108}[level], "notes": notes, "completion": completion}
    required = CAMPAIGN_MOTIF_DEVICE_IDS.get(level)
    if required is None:
        return None
    scale = CAMPAIGN_SCALES[(level - 1) // 3]
    notes = tuple(
        (device_id, MOTIF_REQUIRED_VALUES.get(device_id, True),
         round(scale[step % len(scale)] * (2.0 if step >= len(scale) else 1.0), 2))
        for step, device_id in enumerate(required[:16])
    )
    return {"bpm": 104 + ((level - 1) % 3) * 4 + ((level - 1) // 3) * 2,
            "notes": notes, "completion": tuple(note[2] for note in notes[:4])}


def _motif_for_game(game) -> dict | None:
    return _build_motif_definition(game)


ACOUSTIC_TONES={"pulse":(260.0,720.0),"sharp":(980.0,760.0),"ring":(540.0,880.0),"damped":(190.0,130.0),"stone":(760.0,520.0),"hollow":(470.0,930.0),"absorbing":(210.0,125.0)}
SOUND_SEQUENCES = {
    "jump": ((NOTE["G4"], 0.00, 0.09, "square", 0.22), (NOTE["C5"], 0.07, 0.10, "square", 0.22)),
    "shoot": ((NOTE["G5"], 0.00, 0.045, "square", 0.22), (NOTE["C6"], 0.035, 0.045, "square", 0.22)),
    "enemyDefeat": ((NOTE["E5"], 0.00, 0.07, "square", 0.22), (NOTE["C5"], 0.07, 0.08, "square", 0.22), (NOTE["G4"], 0.15, 0.12, "square", 0.22)),
    "powerUp": ((NOTE["C5"], 0.00, 0.07, "square", 0.22), (NOTE["E5"], 0.07, 0.07, "square", 0.22), (NOTE["G5"], 0.14, 0.07, "square", 0.22), (NOTE["C6"], 0.21, 0.15, "square", 0.22)),
    "bonusLife": ((NOTE["G4"], 0.00, 0.08, "square", 0.22), (NOTE["C5"], 0.08, 0.08, "square", 0.22), (NOTE["E5"], 0.16, 0.08, "square", 0.22), (NOTE["G5"], 0.24, 0.08, "square", 0.22), (NOTE["C6"], 0.32, 0.22, "square", 0.22)),
    "playerDamage": ((NOTE["G4"], 0.00, 0.12, "sawtooth", 0.22), (NOTE["C4"], 0.10, 0.20, "sawtooth", 0.22)),
    "checkpoint": ((NOTE["C5"], 0.00, 0.08, "square", 0.22), (NOTE["G5"], 0.09, 0.15, "square", 0.22)),
    "currentSurf": ((NOTE["E5"], 0.00, 0.055, "sine", 0.12), (NOTE["G5"], 0.06, 0.07, "sine", 0.12)),
    "seedshotGrow": ((NOTE["G4"], 0.00, 0.06, "sine", 0.10), (NOTE["C5"], 0.06, 0.07, "sine", 0.12), (NOTE["G5"], 0.13, 0.09, "sine", 0.10)),
    "seedshotRetract": ((NOTE["G5"], 0.00, 0.06, "sine", 0.08), (NOTE["D5"], 0.07, 0.09, "sine", 0.08)),
    "callResponse": ((NOTE["C6"], 0.00, 0.055, "sine", 0.12), (NOTE["G5"], 0.07, 0.08, "sine", 0.10)),
    "bossDamage": ((NOTE["C5"], 0.00, 0.05, "sawtooth", 0.22), (NOTE["G4"], 0.05, 0.09, "sawtooth", 0.22)),
    "bossDefeat": ((NOTE["G4"], 0.00, 0.09, "square", 0.22), (NOTE["C5"], 0.10, 0.09, "square", 0.22), (NOTE["E5"], 0.20, 0.09, "square", 0.22), (NOTE["G5"], 0.30, 0.24, "square", 0.22)),
    "levelComplete": ((NOTE["C5"], 0.00, 0.08, "square", 0.22), (NOTE["E5"], 0.09, 0.08, "square", 0.22), (NOTE["G5"], 0.18, 0.08, "square", 0.22), (NOTE["C6"], 0.27, 0.24, "square", 0.22)),
    "victory": ((NOTE["C5"], 0.00, 0.10, "square", 0.22), (NOTE["E5"], 0.11, 0.10, "square", 0.22), (NOTE["G5"], 0.22, 0.10, "square", 0.22), (NOTE["C6"], 0.33, 0.34, "square", 0.22)),
}
SOUND_SPECS = SOUND_SEQUENCES

def _clamp_pan(pan: float) -> float:
    """Normalize a source position to the mixer pan interval [-1, 1]."""
    try:
        value = float(pan)
    except (TypeError, ValueError):
        value = 0.0
    if not math.isfinite(value):
        return 0.0
    return max(-1.0, min(1.0, value))


def _pan_gains(pan: float) -> tuple[float, float]:
    """Return equal-power left/right gains for a normalized source pan."""
    angle = (_clamp_pan(pan) + 1.0) * math.pi / 4.0
    return math.cos(angle), math.sin(angle)


class AudioManager:
    """Synthesized music, adaptive puzzle motifs and named sound effects."""

    def __init__(self, *, music_enabled: bool = True, sound_enabled: bool = True,
                 master_volume: float = 0.7, seasonal_theme_enabled: bool = False) -> None:
        self.seasonal_theme_enabled = bool(seasonal_theme_enabled)
        self.music_enabled = bool(music_enabled)
        self.sound_enabled = bool(sound_enabled)
        self.master_volume = max(0.0, min(1.0, float(master_volume)))
        self.paused = False
        self.current_track: str | None = None
        self.current_boss_id: str | None = None
        self._step = 0
        self._music_countdown = 0.0
        self._sample_rate = 22050
        self._mixer_channels = 1
        self._channels_ready = False
        self._music_channels: tuple[pygame.mixer.Channel, ...] | None = None
        self._music_voice_index = [0, 0]
        self._pending_call_notes: list[tuple[float, float, float, float, float]] = []
        self._pending_effect_notes: list[tuple[float, float, float, str, float, float]] = []
        self._motif_channel: pygame.mixer.Channel | None = None
        self._sfx_channels: list[pygame.mixer.Channel] = []
        self._sfx_index = 0
        self._sound_cache: dict[tuple, pygame.mixer.Sound] = {}
        self._stage_key: tuple | None = None
        self._motif_previous: dict[str, object] = {}
        self._motif_keys: tuple[str, ...] = ()
        self._motif_definition: dict | None = None
        self._motif_solved: set[str] = set()
        self._motif_completion_pending = False
        self._motif_notes: list[float] = []
        self._puzzle_was_completed = False
        self._level_was_completed = False
        self._fanfare_notes: list[float] = []
        self._fanfare_countdown = 0.0
        self._fanfare_interval = 0.17
        self._fanfare_duration = 0.15
        self._fanfare_volume = 0.17
        self.played_motif_notes: list[float] = []
        self._ensure_channels()

    def _ensure_channels(self) -> bool:
        try:
            mixer_info = pygame.mixer.get_init()
            if mixer_info is None:
                return False
            self._sample_rate = int(mixer_info[0])
            self._mixer_channels = max(1, int(mixer_info[2]))
            if not self._channels_ready:
                pygame.mixer.set_num_channels(max(32, pygame.mixer.get_num_channels()))
                self._music_channels = tuple(pygame.mixer.Channel(i) for i in range(8))
                self._motif_channel = pygame.mixer.Channel(8)
                self._sfx_channels = [pygame.mixer.Channel(i) for i in range(9, 32)]
                self._channels_ready = True
            return True
        except pygame.error:
            return False

    def _tone(self, frequency: float, duration: float, volume: float = 0.16,
              waveform: str = "sine", end_frequency: float | None = None) -> pygame.mixer.Sound | None:
        if not self._ensure_channels() or frequency <= 0 or duration <= 0:
            return None
        duration = min(1.2, max(0.025, float(duration)))
        key = (round(frequency, 2), round(duration, 3), round(volume, 3), waveform,
               round(end_frequency, 2) if end_frequency is not None else None,
               self._sample_rate, self._mixer_channels)
        cached = self._sound_cache.get(key)
        if cached is not None:
            return cached
        count = max(1, int(self._sample_rate * duration))
        samples = array("h")
        for index in range(count):
            progress = index / count
            hz = frequency if end_frequency is None else frequency + (end_frequency - frequency) * progress
            phase = math.tau * hz * index / self._sample_rate
            sine = math.sin(phase)
            if waveform == "square":
                raw = 1.0 if sine >= 0 else -1.0
            elif waveform == "triangle":
                raw = 2.0 / math.pi * math.asin(sine)
            elif waveform == "sawtooth":
                raw = 2.0 * ((phase / math.tau) % 1.0) - 1.0
            else:
                raw = sine
            attack = min(1.0, progress * 24.0)
            release = max(0.0, 1.0 - progress) ** 1.8
            sample = int(32767 * max(0.0, min(0.8, volume)) * attack * release * raw)
            sample = max(-32768, min(32767, sample))
            for _ in range(self._mixer_channels):
                samples.append(sample)
        try:
            sound = pygame.mixer.Sound(buffer=samples.tobytes())
        except pygame.error:
            return None
        if len(self._sound_cache) > 512:
            self._sound_cache.clear()
        self._sound_cache[key] = sound
        return sound

    def _play_effect_tone(self, frequency: float, duration: float, volume: float = 0.2,
                          waveform: str = "sine", end_frequency: float | None = None,
                          pan: float = 0.0) -> bool:
        if not self.sound_enabled or self.paused:
            return False
        sound = self._tone(frequency, duration, volume * self.master_volume * 0.8, waveform, end_frequency)
        if sound is None or not self._sfx_channels:
            return False
        channel = self._sfx_channels[self._sfx_index % len(self._sfx_channels)]
        self._sfx_index += 1
        try:
            if self._mixer_channels >= 2:
                left, right = _pan_gains(pan)
                channel.set_volume(left, right)
            else:
                channel.set_volume(1.0)
            channel.play(sound)
            return True
        except pygame.error:
            return False

    def play_sound(self, sound_id: str, *, pan: float = 0.0) -> bool:
        """Queue the same authored multi-note effect phrase as the JavaScript audio manager."""
        sequence = SOUND_SEQUENCES.get(sound_id)
        if sequence is None or not self.sound_enabled or self.paused:
            return False
        normalized_pan = _clamp_pan(pan)
        self._pending_effect_notes.extend(
            (offset, frequency, duration, waveform, volume, normalized_pan)
            for frequency, offset, duration, waveform, volume in sequence
        )
        return True

    def _update_effect_notes(self, delta_time: float) -> None:
        if not self._pending_effect_notes or not self.sound_enabled or self.paused:
            return
        pending = []
        for remaining, frequency, duration, waveform, volume, pan in self._pending_effect_notes:
            remaining -= delta_time
            # Treat sub-nanosecond arithmetic residue as the scheduled boundary.
            if remaining <= 1e-9:
                self._play_effect_tone(frequency, duration, volume, waveform, None, pan)
            else:
                pending.append((remaining, frequency, duration, waveform, volume, pan))
        self._pending_effect_notes = pending

    def play_call(self, call_id: str, *, pitch: float = 1.0, pan: float = 0.0) -> bool:
        """Queue the source-authored multi-note Orca phrase with pitch and stereo pan."""
        phrases = {
            "pulse": ((NOTE["C3"], 0.00, 0.17, 0.15), (NOTE["G3"], 0.11, 0.16, 0.11)),
            "whistle": ((NOTE["E5"], 0.00, 0.12, 0.12), (NOTE["A5"], 0.10, 0.15, 0.12), (NOTE["D6"], 0.23, 0.12, 0.09)),
            "contact": ((NOTE["C4"], 0.00, 0.12, 0.12), (NOTE["G4"], 0.11, 0.12, 0.11), (NOTE["C5"], 0.22, 0.17, 0.10)),
        }
        if not self.sound_enabled or self.paused or call_id not in phrases:
            return False
        try:
            raw_pitch = float(pitch)
            if math.isnan(raw_pitch):
                raw_pitch = 1.0
            rate = max(0.75, min(1.35, raw_pitch or 1.0))
        except (TypeError, ValueError):
            rate = 1.0
        normalized_pan = _clamp_pan(pan)
        self._pending_call_notes.extend(
            (offset, frequency * rate, duration, volume, normalized_pan)
            for frequency, offset, duration, volume in phrases[call_id]
        )
        return True

    def _update_call_notes(self, delta_time: float) -> None:
        if not self._pending_call_notes or not self.sound_enabled or self.paused:
            return
        pending = []
        for remaining, frequency, duration, volume, pan in self._pending_call_notes:
            remaining -= delta_time
            if remaining <= 1e-9:
                self._play_effect_tone(frequency, duration, volume, "sine", None, pan)
            else:
                pending.append((remaining, frequency, duration, volume, pan))
        self._pending_call_notes = pending

    def play_sonar_ping(self, *, intensity: float = 1.0, pan: float = 0.0,
                        delay: float = 0.0) -> bool:
        """Queue the source positional sonar tick with its authored delay and intensity."""
        if not self.sound_enabled or self.paused:
            return False
        try:
            raw_intensity = float(intensity)
            amount = max(0.12, min(1.0, 0.0 if math.isnan(raw_intensity) else raw_intensity))
        except (TypeError, ValueError):
            amount = 0.12
        try:
            raw_delay = float(delay)
            offset = max(0.0, min(0.6, raw_delay if not math.isnan(raw_delay) else 0.0))
        except (TypeError, ValueError):
            offset = 0.0
        frequency = 920.0 + amount * 420.0
        volume = 0.035 + amount * 0.055
        self._pending_effect_notes.append((offset, frequency, 0.045, "sine", volume, _clamp_pan(pan)))
        return True

    def play_sonar_return(self, *, intensity: float = 1.0, pan: float = 0.0) -> bool:
        amount = max(0.12, min(1.0, float(intensity)))
        return self._play_effect_tone(1120.0, 0.105, 0.08 + amount * 0.13, "sine", 760.0, pan)

    def play_acoustic_tone(self, signature: str, intensity: float = 1.0, *, pan: float = 0.0) -> bool:
        start, end = ACOUSTIC_TONES.get(signature, (420.0, 620.0))
        duration = 0.16 if signature == "pulse" else 0.22
        amount = max(0.0, min(1.0, float(intensity)))
        return self._play_effect_tone(start, duration, 0.22 * amount, "sine", end, pan)

    def play_victory_fanfare(self) -> bool:
        """Queue the source six-note victory phrase on the effects bus."""
        if not self.sound_enabled or self.paused:
            return False
        notes = (NOTE["C5"], NOTE["E5"], NOTE["G5"], NOTE["C6"], NOTE["G5"], NOTE["C6"])
        self._pending_effect_notes.extend(
            (index * 0.105, frequency, 0.42 if index == 5 else 0.085, "square", 0.24, 0.0)
            for index, frequency in enumerate(notes)
        )
        return True

    def _play_music_note(self, channel: pygame.mixer.Channel | None,
                         frequency: float, duration: float, volume: float,
                         waveform: str = "sine") -> None:
        if channel is None or frequency <= 0 or not self.music_enabled or self.paused:
            return
        sound = self._tone(frequency, duration, volume * self.master_volume * 0.24, waveform)
        if sound is None:
            return
        try:
            channel.play(sound)
        except pygame.error:
            pass

    def play_music(self, track_id: str) -> bool:
        if track_id not in TRACKS:
            return False
        if self.seasonal_theme_enabled:
            track_id = "christmas"
        self.current_track = track_id
        self.current_boss_id = None
        self._step = 0
        self._music_countdown = 0.0
        self._music_voice_index = [0, 0]
        # Accept the requested track even when SDL's mixer is unavailable (for
        # example, a headless/browser startup before audio initialization). The
        # scheduler can retain the selection and start playback once channels exist.
        if not self._ensure_channels() or self._music_channels is None:
            return True
        for channel in self._music_channels:
            channel.stop()
        return True

    def play_boss_music(self, boss_id: str) -> bool:
        track_number = BOSS_IDS.get(str(boss_id))
        if track_number is None:
            return False
        track_id = (
            track_number if isinstance(track_number, str)
            else "convergence" if track_number == 8
            else f"boss-{track_number}"
        )
        result = self.play_music(track_id)
        self.current_boss_id = str(boss_id)
        return result

    def stop_music(self) -> None:
        self.current_track = None
        self.current_boss_id = None
        self._music_countdown = 0.0
        if self._ensure_channels() and self._music_channels is not None:
            for channel in self._music_channels:
                channel.stop()

    def set_music_enabled(self, enabled: bool) -> None:
        enabled = bool(enabled)
        if self.music_enabled == enabled:
            return
        self.music_enabled = enabled
        if not enabled:
            if self._ensure_channels():
                if self._music_channels is not None:
                    for channel in self._music_channels:
                        channel.stop()
                if self._motif_channel is not None:
                    self._motif_channel.stop()
            self._fanfare_notes.clear()
        elif self.current_track is not None:
            self._step = 0
            self._music_countdown = 0.0
            self._start_motif_completion_cadence()

    def set_sound_enabled(self, enabled: bool) -> None:
        self.sound_enabled = bool(enabled)
        if not self.sound_enabled:
            self._pending_call_notes.clear()
            self._pending_effect_notes.clear()
        if not self.sound_enabled and self._ensure_channels():
            for channel in self._sfx_channels:
                channel.stop()

    def set_paused(self, paused: bool) -> None:
        paused = bool(paused)
        if self.paused == paused:
            return
        self.paused = paused
        if self._ensure_channels():
            channels = list(self._sfx_channels)
            if self._music_channels:
                channels.extend(self._music_channels)
            if self._motif_channel:
                channels.append(self._motif_channel)
            for channel in channels:
                if paused:
                    channel.pause()
                else:
                    channel.unpause()
        if not paused and self.music_enabled and self.current_track:
            # JavaScript resumeAudio restarts the active track and its motif clock.
            self.play_music(self.current_track)
        if not paused:
            self._start_motif_completion_cadence()

    def start_stage(self, game) -> None:
        """Start the stage's realm/Echo theme and prime adaptive motif state."""
        stage = ("echo", int(game.bonus_stage)) if game.is_bonus else ("campaign", int(game.world.number))
        self._stage_key = stage
        if self._ensure_channels() and self._motif_channel is not None:
            self._motif_channel.stop()
        self._fanfare_notes.clear()
        self._fanfare_countdown = 0.0
        self._motif_completion_pending = False
        self._motif_notes.clear()
        self.played_motif_notes.clear()
        states = getattr(game.puzzle, "states", {})
        self._motif_previous = dict(states) if isinstance(states, dict) else {}
        self._motif_keys = tuple(self._motif_previous)
        self._motif_definition = _motif_for_game(game)
        self._motif_solved = {
            device_id for device_id, expected, _frequency in (self._motif_definition or {}).get("notes", ())
            if states.get(device_id) == expected
        }
        self._puzzle_was_completed = bool(getattr(game.puzzle, "completed", False))
        self._level_was_completed = bool(game.level_complete)
        if game.is_convergence:
            track = "convergence"
        elif game.is_bonus:
            track = f"echo-{int(game.bonus_stage)}"
        else:
            track = "gameplay"
        self.play_music(track)
        if game.boss_started:
            boss_id = self._active_boss_id(game)
            boss = (
                getattr(getattr(game, "bonus_encounter", None), "boss", None)
                if game.is_bonus else getattr(getattr(game, "bosses", None), "boss", None)
            )
            if boss_id and not getattr(boss, "defeated", False):
                self.play_boss_music(boss_id)

    @staticmethod
    def _active_boss_id(game) -> str | None:
        if game.is_bonus:
            encounter = getattr(game, "bonus_encounter", None)
            boss = getattr(encounter, "boss", None)
        else:
            boss = getattr(getattr(game, "bosses", None), "boss", None)
        return getattr(boss, "id", None)

    def _play_motif_note(self, frequency: float, duration: float = 0.25,
                         volume: float = 0.13) -> None:
        if not self.music_enabled or self.paused:
            return
        self._motif_notes.append(frequency)
        self.played_motif_notes.append(frequency)
        # Keep diagnostic motif history useful without allowing long sessions
        # to grow these per-stage traces indefinitely.
        if len(self._motif_notes) > 256:
            del self._motif_notes[:-256]
        if len(self.played_motif_notes) > 256:
            del self.played_motif_notes[:-256]
        sound = self._tone(frequency, duration, volume * self.master_volume * 0.24, "sine")
        if sound is None or self._motif_channel is None:
            return
        try:
            self._motif_channel.play(sound)
        except pygame.error:
            pass

    def _start_motif_completion_cadence(self) -> None:
        definition = self._motif_definition
        if not self._motif_completion_pending or definition is None or not self.music_enabled or self.paused:
            return
        self._fanfare_notes = list(definition["completion"])
        beat = 60.0 / definition["bpm"]
        self._fanfare_interval = beat * 0.42
        self._fanfare_duration = beat * 0.38
        self._fanfare_volume = 0.075
        self._fanfare_countdown = 0.0
        self._motif_completion_pending = False

    def _sync_motif(self, game) -> None:
        states = getattr(game.puzzle, "states", {})
        if not isinstance(states, dict):
            return
        definition = self._motif_definition
        if definition is not None:
            self._motif_solved = {
                device_id for device_id, expected, _frequency in definition["notes"]
                if states.get(device_id) == expected
            }
        self._motif_previous = dict(states)
        self._motif_keys = tuple(states)
        completed = bool(getattr(game.puzzle, "completed", False))
        if completed and not self._puzzle_was_completed and definition is not None:
            self._motif_completion_pending = True
            self._start_motif_completion_cadence()
        self._puzzle_was_completed = completed

    def _dispatch_events(self, game) -> None:
        events = getattr(game, "audio_events", None)
        if isinstance(events, list):
            pending = list(events)
            events.clear()
        else:
            pending = []
        for event in pending:
            if not isinstance(event, tuple) or len(event) != 2:
                continue
            name, details = event
            details = details if isinstance(details, dict) else {}
            # Producers may provide a normalized pan directly, or world-space
            # source/listener coordinates. Missing spatial metadata stays centered.
            pan = details.get("pan", 0.0)
            if "source_x" in details and "listener_x" in details:
                span = max(1.0, float(details.get("pan_range", 480.0)))
                pan = (float(details["source_x"]) - float(details["listener_x"])) / span
            pan = _clamp_pan(pan)
            if name in ("shoot", "enemyDefeat", "powerUp", "bonusLife", "playerDamage",
                        "checkpoint", "currentSurf", "seedshotGrow", "seedshotRetract",
                        "bossDamage", "bossDefeat", "levelComplete"):
                self.play_sound(name, pan=pan)
            elif name == "call":
                self.play_call(str(details.get("call", "pulse")), pitch=float(details.get("pitch", 1.0)), pan=pan)
            elif name == "sonar":
                self.play_sonar_ping(intensity=float(details.get("intensity", 1.0)), pan=pan, delay=float(details.get("delay", 0.0)))
            elif name == "sonarReturn":
                self.play_sonar_return(intensity=float(details.get("intensity", 1.0)), pan=pan)
            elif name == "bossStarted":
                boss_id = str(details.get("boss_id", ""))
                self.play_boss_music(boss_id)
            elif name == "bossDefeated":
                self.play_sound("bossDefeat")
                if self._stage_key:
                    self.play_music(
                        "convergence" if self._stage_key[0] == "echo" and self._stage_key[1] == 8
                        else f"echo-{self._stage_key[1]}" if self._stage_key[0] == "echo"
                        else "gameplay"
                    )
                self.play_victory_fanfare()
            elif name == "acoustic":
                self.play_acoustic_tone(str(details.get("signature", "pulse")), float(details.get("intensity", 1.0)), pan=pan)

    def update(self, delta_time: float, game=None) -> None:
        """Consume game events, evolve the adaptive motif and schedule music notes."""
        dt = max(0.0, min(float(delta_time), 0.1))
        if game is not None:
            self._dispatch_events(game)
            self._sync_motif(game)
            self._start_motif_completion_cadence()
            acoustic_events = getattr(game.puzzle, "audio_events", None)
            if isinstance(acoustic_events, list) and acoustic_events:
                for signature, intensity in list(acoustic_events):
                    self.play_acoustic_tone(str(signature), float(intensity))
                acoustic_events.clear()
            if game.level_complete and not self._level_was_completed:
                self.stop_music()
                self.play_sound("levelComplete")
                self.play_victory_fanfare()
                self._level_was_completed = True
        if self.paused:
            return
        self._update_call_notes(dt)
        self._update_effect_notes(dt)
        if self._fanfare_notes:
            if not self.music_enabled:
                self._fanfare_notes.clear()
            else:
                self._fanfare_countdown -= dt
                if self._fanfare_countdown <= 0:
                    note = self._fanfare_notes.pop(0)
                    sound = self._tone(note, self._fanfare_duration, self._fanfare_volume * self.master_volume * 0.24, "sine")
                    if sound is not None and self._motif_channel is not None:
                        try:
                            self._motif_channel.play(sound)
                        except pygame.error:
                            pass
                    self._fanfare_countdown = self._fanfare_interval
        if not self.music_enabled or self.current_track is None:
            return
        if not self._ensure_channels() or self._music_channels is None:
            return
        track = TRACKS[self.current_track]
        motif_active = self._motif_definition is not None and (
            (self._stage_key and self._stage_key[0] == "campaign" and self.current_track == "gameplay")
            or (self._stage_key and self._stage_key[0] == "echo" and self.current_track == f"echo-{self._stage_key[1]}")
        )
        beat = 60.0 / (self._motif_definition["bpm"] if motif_active else track["bpm"])
        self._music_countdown -= dt
        while self._music_countdown <= 0:
            index = self._step % len(track["melody"])
            melody_channel = self._music_channels[self._music_voice_index[0] % 4]
            bass_channel = self._music_channels[4 + self._music_voice_index[1] % 4]
            self._music_voice_index[0] += 1
            self._music_voice_index[1] += 1
            self._play_music_note(melody_channel, track["melody"][index], beat * 0.78, 0.12, "square")
            self._play_music_note(bass_channel, track["bass"][index], beat * 0.90, 0.10, "triangle")
            if motif_active:
                motif_notes = self._motif_definition["notes"]
                phrase_length = 16 if len(motif_notes) > 8 else 8
                for note_index, (device_id, _expected, frequency) in enumerate(motif_notes):
                    if device_id in self._motif_solved and self._step % phrase_length == note_index:
                        self._play_motif_note(frequency, beat * 0.42, 0.045)
            self._step += 1
            self._music_countdown += beat * 0.5

    def dispose(self) -> None:
        self.stop_music()
        if self._ensure_channels():
            for channel in self._sfx_channels:
                channel.stop()
            if self._motif_channel is not None:
                self._motif_channel.stop()
        self._sound_cache.clear()
        self._fanfare_notes.clear()
        self._pending_call_notes.clear()
        self._pending_effect_notes.clear()
