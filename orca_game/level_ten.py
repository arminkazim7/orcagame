"""Tangled Forest puzzle, kelp fields, sprite companion and root anchors.

Values and dependencies are transcribed from src/worlds/puzzle-data.js (level 10).


Requirements: OG-L10-001.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
from .models import Player
from .puzzle import PuzzleDevice

LEVEL_TEN_SEQUENCE = ("seedling-bud", "side-root-switch")
LEVEL_TEN_REQUIRED = (
    ("seedling-bud", True), ("kelp-fan", 1),
    ("side-root-switch", True), ("heart-root-gate", True),
)

@dataclass(frozen=True, slots=True)
class KelpFieldDefinition:
    id: str
    x: float
    y: float
    width: float
    height: float
    initial_growth: float
    growth_rate: float
    entangle_strength: float
    flow_response: float
    device_id: str
    active_value: bool | int
    gate: tuple[float, float, float, float] | None = None
    gate_threshold: float = 0.94

@dataclass(frozen=True, slots=True)
class RootAnchor:
    id: str
    x: float
    y: float
    radius: float
    launch_speed: float
    direction_x: float
    direction_y: float

@dataclass(frozen=True, slots=True)
class RootCurrent:
    x: float
    y: float
    width: float
    height: float
    vx: float
    vy: float
    device_id: str
    active_value: bool | int

LEVEL_TEN_FIELDS = (
    KelpFieldDefinition("fan-root-gate",1600,190,110,270,1.0,0.85,0.45,0.8,
                        "kelp-fan",0,(1640,190,28,270),0.94),
    KelpFieldDefinition("side-root-tangle",2500,245,190,205,0.0,0.65,0.7,0.9,
                        "side-root-switch",True),
)
LEVEL_TEN_ANCHORS = (
    RootAnchor("root-anchor-west",1190,350,68,260,1.0,-0.1),
    RootAnchor("root-anchor-east",1840,350,68,250,1.0,0.1),
)
LEVEL_TEN_CURRENTS = (
    RootCurrent(920,270,720,190,105,-18,"kelp-fan",1),
    RootCurrent(1640,270,520,190,90,12,"kelp-fan",1),
    RootCurrent(2400,270,1320,190,92,-6,"side-root-switch",True),
)

class LevelTenPuzzle:
    """Open the three root gates using the kelp sprite and living kelp currents."""
    companion_completion_message = "All three root gates are open. Swim to the exit."
    interaction_radius = 112.0
    companion_command_radius = 118.0
    companion_recover_distance = 1450.0
    companion_speed = 190.0
    companion_follow_distance = 96.0
    companion_bounds = (280.0,4550.0,190.0,470.0)
    companion_recovery = (420.0,250.0)
    companion_task_range = 48.0

    def __init__(self) -> None:
        self.states: dict[str,bool|int] = {
            "seedling-bud":False,"kelp-fan":0,"side-root-switch":False,"heart-root-gate":False
        }
        self.devices = (
            PuzzleDevice("seedling-bud",540,340,"Wake the seedling bud"),
            PuzzleDevice("kelp-fan",1370,330,"Turn the kelp fan"),
            PuzzleDevice("side-root-switch",2350,340,"Activate the side-root switch"),
            PuzzleDevice("heart-root-gate",3910,340,"Open the heart root gate"),
        )
        self.nearby: PuzzleDevice|None = None
        self.last_hint = ""
        self.sequence_progress = 0
        self.companion_x,self.companion_y = self.companion_recovery
        self.companion_mode = "follow"
        self.companion_task_complete = False
        self.companion_task_index = 0
        self.companion_wait_position = self.companion_recovery
        self.fields = {field.id:field.initial_growth for field in LEVEL_TEN_FIELDS}
        self.kelp_contacts: set[str] = set()
        self.anchor_held: RootAnchor|None = None
        self.anchor_owner: Player | None = None
        self.companion_owner: Player | None = None

    @staticmethod
    def _matches_state(value: object, expected: bool | int) -> bool:
        """Prevent bool/int subtype equality from satisfying authored states."""
        return type(value) is type(expected) and value == expected

    @property
    def completed(self)->bool:
        return all(self._matches_state(self.states[key], value) for key,value in LEVEL_TEN_REQUIRED)

    @property
    def progress(self)->tuple[int,int]:
        return sum(self._matches_state(self.states[k], v) for k,v in LEVEL_TEN_REQUIRED),len(LEVEL_TEN_REQUIRED)

    @property
    def companion_position(self)->tuple[float,float]:
        return self.companion_x,self.companion_y

    def _nearest_companion(self,player:Player)->bool:
        return math.hypot(player.center_x-self.companion_x,player.center_y-self.companion_y)<=self.companion_command_radius

    def nearest(self,player:Player)->PuzzleDevice|None:
        best=None
        distance_limit=self.interaction_radius
        required = dict(LEVEL_TEN_REQUIRED)
        for device in self.devices:
            expected = required.get(device.id)
            if expected is not None and self._matches_state(self.states[device.id], expected):
                continue
            if device.id=="kelp-fan" and not self._matches_state(self.states["seedling-bud"], True): continue
            if device.id=="side-root-switch" and not self._matches_state(self.states["kelp-fan"], 1): continue
            if device.id=="heart-root-gate" and (self.sequence_progress<2 or not self._matches_state(self.states["kelp-fan"], 1)): continue
            distance=math.hypot(player.center_x-device.x,player.center_y-device.y)
            if distance<=distance_limit: best,distance_limit=device,distance
        self.nearby=best
        return best

    def interact(self,player:Player)->str:
        if self._nearest_companion(player):
            self.companion_owner = player
            modes=("follow","wait","assist")
            self.companion_mode=modes[(modes.index(self.companion_mode)+1)%len(modes)]
            if self.companion_mode=="wait": self.companion_wait_position=self.companion_position
            self.last_hint={"follow":"Kelp sprite: follow.","wait":"Kelp sprite: hold position.",
                            "assist":"Kelp sprite: assist the heart root gate."}[self.companion_mode]
            return self.last_hint
        device=self.nearest(player)
        if device is None:
            self.last_hint=("Wake the seedling bud first." if not self._matches_state(self.states["seedling-bud"], True) else
                "Turn the kelp fan to orientation 1." if not self._matches_state(self.states["kelp-fan"], 1) else
                "Activate the side-root switch beyond the fan gate." if not self._matches_state(self.states["side-root-switch"], True) else
                "Command the kelp sprite to assist the heart root gate.")
            return self.last_hint
        if device.id=="seedling-bud":
            self.states[device.id]=True; self.sequence_progress=1
            self.last_hint="The seedling bud wakes. The kelp fan can now be turned."
        elif device.id=="kelp-fan":
            current_state = self.states[device.id]
            if type(current_state) is not int or current_state not in (0, 1, 2, 3):
                self.last_hint = "The kelp fan has an invalid saved orientation."
                return self.last_hint
            self.states[device.id]=(current_state+1)%4
            self.last_hint=("The kelp fan aligns. The root current opens." if self.states[device.id]==1
                            else f"Kelp fan orientation {self.states[device.id]}. Align it to 1.")
        elif device.id=="side-root-switch":
            self.states[device.id]=True; self.sequence_progress=2
            self.last_hint="The side-root switch activates. Ask the kelp sprite to open the heart root gate."
        elif device.id=="heart-root-gate":
            self.states[device.id]=True
            self.last_hint="The heart root gate opens. All three root gates are open."
        return self.last_hint

    def update_companion(self,dt:float,player:Player)->None:
        player = self.companion_owner or player
        if math.hypot(player.center_x-self.companion_x,player.center_y-self.companion_y)>self.companion_recover_distance:
            self.companion_x,self.companion_y=self.companion_recovery
            self.companion_mode="follow"
        if self.companion_mode=="follow":
            target_x=player.center_x-player.facing*self.companion_follow_distance
            target_y=player.center_y-18
        elif self.companion_mode=="wait":
            target_x,target_y=self.companion_wait_position
        else:
            if self._matches_state(self.states["heart-root-gate"], True):
                self.companion_task_index = 1
                self.companion_task_complete = True
                self.companion_mode="follow"; return
            target_x,target_y=3910.0,340.0
        min_x,max_x,min_y,max_y=self.companion_bounds
        target_x=max(min_x,min(max_x,target_x)); target_y=max(min_y,min(max_y,target_y))
        dx,dy=target_x-self.companion_x,target_y-self.companion_y
        distance=math.hypot(dx,dy); step=self.companion_speed*max(0.0,min(float(dt),0.1))
        if distance<=step or distance<1.0: self.companion_x,self.companion_y=target_x,target_y
        else: self.companion_x+=dx/distance*step; self.companion_y+=dy/distance*step
        if self.companion_mode=="assist" and math.hypot(3910-self.companion_x,340-self.companion_y)<=self.companion_task_range:
            if self.sequence_progress>=2 and self._matches_state(self.states["kelp-fan"], 1):
                self.states["heart-root-gate"]=True; self.companion_task_complete=True
                self.companion_task_index=1
                self.companion_mode="follow"
                self.last_hint="The kelp sprite opens the heart root gate. All three root gates are open."

    def update_anchor(self,player:Player,held:bool)->bool:
        if self.anchor_held is not None:
            if self.anchor_owner is not player:
                return False
            anchor=self.anchor_held
            if held:
                player.x=anchor.x-player.width/2; player.y=anchor.y-player.height/2
                player.vx=player.vy=0.0
                return True
            player.kelp_anchor_id=None
            self.anchor_owner = None
            flow_x=flow_y=0.0
            for current in LEVEL_TEN_CURRENTS:
                if not self._matches_state(self.states[current.device_id], current.active_value):
                    continue
                if current.x <= anchor.x <= current.x+current.width and current.y <= anchor.y <= current.y+current.height:
                    flow_x += current.vx
                    flow_y += current.vy
            magnitude=math.hypot(flow_x,flow_y)
            if magnitude < 1:
                flow_x,flow_y=anchor.direction_x,anchor.direction_y
                magnitude=math.hypot(flow_x,flow_y) or 1.0
            player.vx=max(-320.0,min(320.0,flow_x/magnitude*anchor.launch_speed))
            player.vy=max(-320.0,min(320.0,flow_y/magnitude*anchor.launch_speed))
            player.kelp_anchor_launch_impulse=True
            self.anchor_held=None; self.last_hint="Released from the root anchor."
            return True
        if not held:return False
        anchor=min(LEVEL_TEN_ANCHORS,key=lambda a:math.hypot(player.center_x-a.x,player.center_y-a.y))
        if math.hypot(player.center_x-anchor.x,player.center_y-anchor.y)>anchor.radius:return False
        self.anchor_held=anchor; self.anchor_owner=player; player.kelp_anchor_id=anchor.id
        player.x=anchor.x-player.width/2; player.y=anchor.y-player.height/2
        player.vx=player.vy=0.0
        self.last_hint="Holding the root anchor. Release E to launch along its current."
        return True

    def update_currents(self,player:Player)->None:
        player.current_flow_x=player.current_flow_y=0.0; player.current_surf_multiplier=1.0
        if self.anchor_owner is player or player.kelp_anchor_launch_impulse:return
        for current in LEVEL_TEN_CURRENTS:
            if not self._matches_state(self.states[current.device_id], current.active_value):continue
            if player.x < current.x+current.width and player.x+player.width > current.x and player.y < current.y+current.height and player.y+player.height > current.y:
                player.current_flow_x=current.vx; player.current_flow_y=current.vy; break

    def update_environment(self,player:Player|tuple[Player,...],dt:float)->None:
        actors = player if isinstance(player, (tuple, list)) else (player,)
        contacts=set()
        for actor in actors:
            if self.anchor_owner is actor:
                continue
            if actor.current_flow_x or actor.current_flow_y:
                actor.vx=max(-300.0,min(300.0,actor.vx+actor.current_flow_x*dt))
                actor.vy=max(-260.0,min(260.0,actor.vy+actor.current_flow_y*dt))
            for field in LEVEL_TEN_FIELDS:
                growth=self.fields[field.id]
                if growth<=0.05 or field.entangle_strength<=0:continue
                grown_height=field.height*(0.28+growth*0.72); grown_top=field.y+field.height-grown_height
                if actor.x<field.x+field.width and actor.x+actor.width>field.x and actor.y<field.y+field.height and actor.y+actor.height>grown_top:
                    contacts.add(field.id); damping=math.exp(-field.entangle_strength*growth*max(0.0,dt))
                    actor.vx*=damping; actor.vy*=damping
        self.kelp_contacts=contacts

    def update(self,dt:float)->None:
        step=max(0.0,min(float(dt),0.1))
        for field in LEVEL_TEN_FIELDS:
            target=1.0 if self._matches_state(self.states[field.device_id], field.active_value) else 0.0
            flow_x=flow_y=0.0
            for current in LEVEL_TEN_CURRENTS:
                if current.device_id==field.device_id and self._matches_state(self.states[current.device_id], current.active_value) and current.x<=field.x+field.width/2<=current.x+current.width and current.y<=field.y+field.height/2<=current.y+current.height:
                    flow_x+=current.vx; flow_y+=current.vy
            boost=min(0.35,math.hypot(flow_x,flow_y)/320*0.35*field.flow_response)
            rate=field.growth_rate*(1+boost); growth=self.fields[field.id]
            self.fields[field.id]=min(target,growth+rate*step) if target>growth else max(target,growth-rate*step)

    def gate_blocked(self,field_id:str="fan-root-gate")->bool:
        field=next(item for item in LEVEL_TEN_FIELDS if item.id==field_id)
        return field.gate is not None and self.fields[field.id]>=field.gate_threshold


def sync_level_ten_geometry(puzzle, active_platforms, gate_platforms):
    """Synchronize Level Ten's authored kelp-gate collision platforms."""
    for field_id, platform in gate_platforms.items():
        blocked = puzzle.gate_blocked(field_id)
        present = platform in active_platforms
        if blocked and not present:
            active_platforms.append(platform)
        elif not blocked and present:
            active_platforms.remove(platform)


def create_level_ten_gate_platforms():
    """Build collision platforms for Level Ten's authored gated kelp fields."""
    from .models import Platform

    return {
        field.id: Platform(*field.gate, False, f"kelp-gate-{field.id}")
        for field in LEVEL_TEN_FIELDS if field.gate is not None
    }
