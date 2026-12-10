"""Original synthesized soundtrack and gameplay audio feedback.

No external audio assets are required. The music scheduler is driven by the
main Pygame loop, so it remains compatible with desktop SDL and Pygbag.
"""
from __future__ import annotations

from array import array
import math

import pygame


REALM_SCALES = (
    (523.25, 587.33, 659.25, 783.99, 880.00, 1046.50),
    (493.88, 587.33, 659.25, 739.99, 880.00, 987.77),
    (440.00, 523.25, 587.33, 659.25, 783.99, 880.00),
    (392.00, 493.88, 587.33, 659.25, 783.99, 987.77),
    (523.25, 622.25, 698.46, 783.99, 932.33, 1046.50),
    (392.00, 466.16, 587.33, 698.46, 783.99, 932.33),
    (440.00, 493.88, 587.33, 659.25, 880.00, 987.77),
)
ECHO_SCALES = (
    (587.33, 698.46, 783.99, 987.77, 1174.66, 1396.91),
    (523.25, 622.25, 739.99, 880.00, 1046.50, 1244.51),
    (440.00, 554.37, 659.25, 830.61, 987.77, 1174.66),
    (493.88, 587.33, 739.99, 880.00, 1046.50, 1318.51),
    (523.25, 659.25, 783.99, 932.33, 1108.73, 1318.51),
    (466.16, 587.33, 698.46, 830.61, 987.77, 1174.66),
    (440.00, 523.25, 659.25, 783.99, 932.33, 1108.73),
)
MELODY_STEPS = (0, 3, 4, 2, 1, 4, 3, -1, 0, 2, 4, 5, 4, 2, 1, -1)
BASS_STEPS = (0, 0, 3, 3, 4, 4, 3, 3, 0, 0, 3, 3, 4, 4, 3, 3)
BOSS_IDS = {
    "coral-warden": 1,
    "ruin-colossus": 2,
    "abyss-emperor": 3,
    "kelp-guardian": 4,
    "ice-leviathan": 5,
    "hadal-sovereign": 6,
    "frost-jotunn": 7,
    "primordial-convergence": 8,
    "coral-warden-ascendant": "echo-1",
    "ruin-colossus-echo": "echo-2",
    "abyss-emperor-void": "echo-3",
    "kelp-guardian-thorn": "echo-4",
    "ice-leviathan-whiteout": "echo-5",
    "hadal-sovereign-pressure": "echo-6",
    "frost-jotunn-ragnarok": "echo-7",
}
ACOUSTIC_TONES = {
    "pulse": (260.0, 720.0),
    "sharp": (980.0, 760.0),
    "ring": (540.0, 880.0),
    "damped": (190.0, 130.0),
    "stone": (760.0, 520.0),
    "hollow": (470.0, 930.0),
    "absorbing": (210.0, 125.0),
}
SOUND_SPECS = {
    "jump": (390.0, 710.0, 0.12, "sine"),
    "shoot": (720.0, 250.0, 0.09, "square"),
    "enemyDefeat": (380.0, 820.0, 0.19, "triangle"),
    "powerUp": (560.0, 1050.0, 0.24, "sine"),
    "bonusLife": (660.0, 1320.0, 0.32, "sine"),
    "playerDamage": (210.0, 85.0, 0.2, "triangle"),
    "checkpoint": (440.0, 880.0, 0.22, "sine"),
    "currentSurf": (250.0, 390.0, 0.12, "sine"),
    "seedshotGrow": (270.0, 640.0, 0.16, "triangle"),
    "seedshotRetract": (640.0, 260.0, 0.16, "triangle"),
    "callResponse": (820.0, 620.0, 0.19, "sine"),
    "bossDamage": (150.0, 95.0, 0.11, "square"),
    "bossDefeat": (240.0, 960.0, 0.34, "triangle"),
    "levelComplete": (520.0, 1040.0, 0.28, "sine"),
    "victory": (523.25, 1046.5, 0.3, "sine"),
}


def _make_track(scale: tuple[float, ...], bpm: int, rotation: int = 0) -> dict:
    melody = tuple(
        0.0 if step < 0 else scale[(step + rotation) % len(scale)] * (2 if index >= 8 else 1)
        for index, step in enumerate(MELODY_STEPS)
    )
    bass = tuple(scale[(step + rotation) % len(scale)] / 4 for step in BASS_STEPS)
    return {"bpm": bpm, "melody": melody, "bass": bass}


def _build_tracks() -> dict[str, dict]:
    tracks: dict[str, dict] = {}
    for index, scale in enumerate(REALM_SCALES, 1):
        tracks[f"realm-{index}"] = _make_track(scale, 88 + index * 3, index - 1)
    for index, scale in enumerate(ECHO_SCALES, 1):
        tracks[f"echo-{index}"] = _make_track(scale, 116 + index * 3, index % len(scale))
    for index, scale in enumerate(REALM_SCALES, 1):
        tracks[f"boss-{index}"] = _make_track(scale, 132 + index * 4, (index + 2) % len(scale))
    tracks["boss-6"] = _make_track(ECHO_SCALES[5], 148, 2)
    tracks["boss-7"] = _make_track(ECHO_SCALES[6], 160, 1)
    tracks["convergence"] = _make_track((523.25, 659.25, 783.99, 987.77, 1174.66, 1396.91), 174, 0)
    return tracks


TRACKS = _build_tracks()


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
                 master_volume: float = 0.7) -> None:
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
        self._music_channels: tuple[pygame.mixer.Channel, pygame.mixer.Channel] | None = None
        self._motif_channel: pygame.mixer.Channel | None = None
        self._sfx_channels: list[pygame.mixer.Channel] = []
        self._sfx_index = 0
        self._sound_cache: dict[tuple, pygame.mixer.Sound] = {}
        self._stage_key: tuple | None = None
        self._motif_previous: dict[str, object] = {}
        self._motif_keys: tuple[str, ...] = ()
        self._motif_notes: list[float] = []
        self._puzzle_was_completed = False
        self._level_was_completed = False
        self._fanfare_notes: list[float] = []
        self._fanfare_countdown = 0.0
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
                pygame.mixer.set_num_channels(max(16, pygame.mixer.get_num_channels()))
                self._music_channels = (pygame.mixer.Channel(0), pygame.mixer.Channel(1))
                self._motif_channel = pygame.mixer.Channel(2)
                self._sfx_channels = [pygame.mixer.Channel(i) for i in range(3, 16)]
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
        sound = self._tone(frequency, duration, volume * self.master_volume, waveform, end_frequency)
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
        spec = SOUND_SPECS.get(sound_id)
        if spec is None:
            return False
        start, end, duration, waveform = spec
        return self._play_effect_tone(start, duration, 0.22, waveform, end, pan)

    def play_call(self, call_id: str, *, pitch: float = 1.0, pan: float = 0.0) -> bool:
        frequencies = {"pulse": 270.0, "whistle": 920.0, "contact": 540.0}
        if call_id not in frequencies:
            return False
        multiplier = max(0.75, min(1.35, float(pitch)))
        base = frequencies[call_id] * multiplier
        return self._play_effect_tone(base, 0.18, 0.24, "sine", base * (1.25 if call_id != "pulse" else 2.1), pan)

    def play_sonar_ping(self, *, intensity: float = 1.0, pan: float = 0.0) -> bool:
        amount = max(0.12, min(1.0, float(intensity)))
        return self._play_effect_tone(840.0, 0.13, 0.12 + amount * 0.16, "sine", 620.0, pan)

    def play_sonar_return(self, *, intensity: float = 1.0, pan: float = 0.0) -> bool:
        amount = max(0.12, min(1.0, float(intensity)))
        return self._play_effect_tone(1120.0, 0.105, 0.08 + amount * 0.13, "sine", 760.0, pan)

    def play_acoustic_tone(self, signature: str, intensity: float = 1.0, *, pan: float = 0.0) -> bool:
        start, end = ACOUSTIC_TONES.get(signature, (420.0, 620.0))
        duration = 0.16 if signature == "pulse" else 0.22
        amount = max(0.0, min(1.0, float(intensity)))
        return self._play_effect_tone(start, duration, 0.22 * amount, "sine", end, pan)

    def play_victory_fanfare(self) -> None:
        self._fanfare_notes = [523.25, 659.25, 783.99, 1046.5]
        self._fanfare_countdown = 0.0

    def _play_music_note(self, channel: pygame.mixer.Channel | None,
                         frequency: float, duration: float, volume: float) -> None:
        if channel is None or frequency <= 0 or not self.music_enabled or self.paused:
            return
        sound = self._tone(frequency, duration, volume * self.master_volume, "sine")
        if sound is None:
            return
        try:
            channel.play(sound)
        except pygame.error:
            pass

    def play_music(self, track_id: str) -> bool:
        if track_id not in TRACKS:
            return False
        self.current_track = track_id
        self.current_boss_id = None
        self._step = 0
        self._music_countdown = 0.0
        if not self._ensure_channels() or self._music_channels is None:
            return False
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

    def set_sound_enabled(self, enabled: bool) -> None:
        self.sound_enabled = bool(enabled)
        if not self.sound_enabled and self._ensure_channels():
            for channel in self._sfx_channels:
                channel.stop()

    def set_paused(self, paused: bool) -> None:
        paused = bool(paused)
        if self.paused == paused:
            return
        self.paused = paused
        if not self._ensure_channels():
            return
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
        if not paused:
            self._music_countdown = min(self._music_countdown, 0.0)

    def start_stage(self, game) -> None:
        """Start the stage's realm/Echo theme and prime adaptive motif state."""
        stage = ("echo", int(game.bonus_stage)) if game.is_bonus else ("campaign", int(game.world.number))
        self._stage_key = stage
        if self._ensure_channels() and self._motif_channel is not None:
            self._motif_channel.stop()
        self._fanfare_notes.clear()
        self._fanfare_countdown = 0.0
        self._motif_notes.clear()
        self.played_motif_notes.clear()
        states = getattr(game.puzzle, "states", {})
        self._motif_previous = dict(states) if isinstance(states, dict) else {}
        self._motif_keys = tuple(self._motif_previous)
        self._puzzle_was_completed = bool(getattr(game.puzzle, "completed", False))
        self._level_was_completed = bool(game.level_complete)
        if game.is_convergence:
            track = "convergence"
        elif game.is_bonus:
            track = f"echo-{int(game.bonus_stage)}"
        else:
            track = f"realm-{(int(game.world.number) - 1) // 3 + 1}"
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

    def _play_motif_note(self, frequency: float) -> None:
        if not self.music_enabled or self.paused:
            return
        self._motif_notes.append(frequency)
        self.played_motif_notes.append(frequency)
        sound = self._tone(frequency, 0.25, 0.13 * self.master_volume, "sine")
        if sound is None or self._motif_channel is None:
            return
        try:
            self._motif_channel.play(sound)
        except pygame.error:
            pass

    def _sync_motif(self, game) -> None:
        states = getattr(game.puzzle, "states", {})
        if not isinstance(states, dict):
            return
        keys = tuple(states)
        scale = ECHO_SCALES[(int(game.bonus_stage) - 1) % 7] if game.is_bonus else REALM_SCALES[(int(game.world.number) - 1) // 3]
        for index, device_id in enumerate(keys):
            if device_id in self._motif_previous and states[device_id] != self._motif_previous[device_id]:
                frequency = scale[index % len(scale)]
                if index >= len(scale):
                    frequency *= 2.0
                self._play_motif_note(frequency)
        self._motif_previous = dict(states)
        self._motif_keys = keys
        completed = bool(getattr(game.puzzle, "completed", False))
        if completed and not self._puzzle_was_completed:
            cadence = self._motif_notes[-4:] or list(scale[:4])
            self._fanfare_notes = cadence
            self._fanfare_countdown = 0.0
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
                self.play_call(str(details.get("call", "pulse")), pan=pan)
            elif name == "sonar":
                self.play_sonar_ping(intensity=float(details.get("intensity", 1.0)), pan=pan)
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
                        else f"realm-{(self._stage_key[1] - 1) // 3 + 1}"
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
        if self._fanfare_notes:
            if not self.music_enabled:
                self._fanfare_notes.clear()
            else:
                self._fanfare_countdown -= dt
                if self._fanfare_countdown <= 0:
                    note = self._fanfare_notes.pop(0)
                    sound = self._tone(note, 0.15, 0.17 * self.master_volume, "sine")
                    if sound is not None and self._motif_channel is not None:
                        try:
                            self._motif_channel.play(sound)
                        except pygame.error:
                            pass
                    self._fanfare_countdown = 0.17
        if not self.music_enabled or self.current_track is None:
            return
        if not self._ensure_channels() or self._music_channels is None:
            return
        track = TRACKS[self.current_track]
        beat = 60.0 / track["bpm"]
        self._music_countdown -= dt
        while self._music_countdown <= 0:
            index = self._step % len(track["melody"])
            self._play_music_note(self._music_channels[0], track["melody"][index], beat * 0.76, 0.12)
            self._play_music_note(self._music_channels[1], track["bass"][index], beat * 0.82, 0.11)
            self._step += 1
            self._music_countdown += beat

    def dispose(self) -> None:
        self.stop_music()
        if self._ensure_channels():
            for channel in self._sfx_channels:
                channel.stop()
            if self._motif_channel is not None:
                self._motif_channel.stop()
        self._sound_cache.clear()
        self._fanfare_notes.clear()
