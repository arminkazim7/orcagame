# Orca Adventure Pygame port test report

- Generated: 2026-12-20T18:24:43+00:00
- Commit: `851f00276cd904d9dd0d458558f8d8ed9ddace19` (`main`)
- Commit subject: Merge pull request #518 from arminkazim7/docs/consolidate-markdown
- Total: 1778  ·  passed 1711  ·  failed 58  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (58)

### FAILED: tests.test_campaign :: test_level_one_matches_authored_coral_coast_geometry

- Where: `tests.test_campaign`
- Message: AssertionError: assert 19 == 14

```
def test_level_one_matches_authored_coral_coast_geometry():
        level = create_campaign_level(1)
    
        assert level.id == "level-01"
        assert level.name == "Coral Coast — Dive 1"
        assert level.width == 4_800
>       assert len(level.platforms) == 14
E       AssertionError: assert 19 == 14
E        +  where 19 = len((Platform(x=0, y=480, width=760, height=80, one_way=False, id='reef-west', angle=0.0), Platform(x=920, y=420, width=95...e-step', angle=0.0), Platform(x=1200, y=365, width=220, height=18, one_way=True, id='reef-high-ledge', angle=0.0), ...))
E        +    where (Platform(x=0, y=480, width=760, height=80, one_way=False, id='reef-west', angle=0.0), Platform(x=920, y=420, width=95...e-step', angle=0.0), Platform(x=1200, y=365, width=220, height=18, one_way=True, id='reef-high-ledge', angle=0.0), ...) = CampaignLevel(number=1, id='level-01', name='Coral Coast — Dive 1', world_id='coral-coast', world_name='Coral Coast', ...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).platforms

tests\test_campaign.py:12: AssertionError
```

### FAILED: tests.test_campaign :: test_level_one_pickups_checkpoint_and_badge_positions_are_ported

- Where: `tests.test_campaign`
- Message: AssertionError: assert 7 == 6

```
def test_level_one_pickups_checkpoint_and_badge_positions_are_ported():
        level = create_campaign_level(1)
        by_id = {item.id: item for item in level.collectibles}
    
>       assert len(by_id) == 6
E       AssertionError: assert 7 == 6
E        +  where 7 = len({'sea-berry-1-1': Collectible(id='sea-berry-1-1', kind='powerup', x=520, y=350, power_up='sea-berry'), 'golden-krill-1...=295, power_up='bubble-shell'), 'life-1-4': Collectible(id='life-1-4', kind='life', x=4200, y=360, power_up=None), ...})

tests\test_campaign.py:28: AssertionError
```

### FAILED: tests.test_campaign :: test_coral_coast_level_two_static_layout_matches_source_catalogue

- Where: `tests.test_campaign`
- Message: AssertionError: assert 14 == 9

```
def test_coral_coast_level_two_static_layout_matches_source_catalogue():
        level = create_campaign_level(2)
    
        assert level.id == "level-02"
        assert level.name == "Coral Coast — Dive 2"
        assert level.width == 4_800
        # Includes the authored solid baffle that shields the flee-light source.
        assert len(level.platforms) == 14
        assert len(level.hazards) == 3
>       assert len(level.decorations) == 9
E       AssertionError: assert 14 == 9
E        +  where 14 = len((Decoration(kind='coral', x=240, y=470, scale=1.4), Decoration(kind='fan', x=1080, y=470, scale=1.1), Decoration(kind=...3), Decoration(kind='coral-arch', x=680, y=470, scale=1.3), Decoration(kind='reef-fan', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='coral', x=240, y=470, scale=1.4), Decoration(kind='fan', x=1080, y=470, scale=1.1), Decoration(kind=...3), Decoration(kind='coral-arch', x=680, y=470, scale=1.3), Decoration(kind='reef-fan', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=2, id='level-02', name='Coral Coast — Dive 2', world_id='coral-coast', world_name='Coral Coast', ...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_campaign.py:84: AssertionError
```

### FAILED: tests.test_campaign :: test_coral_coast_level_three_includes_authored_guardian_arena

- Where: `tests.test_campaign`
- Message: AssertionError: assert 13 == 9

```
def test_coral_coast_level_three_includes_authored_guardian_arena():
        level = create_campaign_level(3)
    
        assert level.id == "level-03"
        assert level.name == "Coral Coast — Dive 3"
        assert len(level.platforms) == 13
        assert len(level.hazards) == 3
>       assert len(level.decorations) == 9
E       AssertionError: assert 13 == 9
E        +  where 13 = len((Decoration(kind='coral', x=400, y=470, scale=1.3), Decoration(kind='fan', x=1300, y=470, scale=1.4), Decoration(kind=...4), Decoration(kind='coral-arch', x=680, y=470, scale=1.3), Decoration(kind='reef-fan', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='coral', x=400, y=470, scale=1.3), Decoration(kind='fan', x=1300, y=470, scale=1.4), Decoration(kind=...4), Decoration(kind='coral-arch', x=680, y=470, scale=1.3), Decoration(kind='reef-fan', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=3, id='level-03', name='Coral Coast — Dive 3', world_id='coral-coast', world_name='Coral Coast', ...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_campaign.py:107: AssertionError
```

### FAILED: tests.test_campaign :: test_deep_sea_trench_level_eight_static_layout_matches_authored_source

- Where: `tests.test_campaign`
- Message: AssertionError: assert 13 == 9

```
def test_deep_sea_trench_level_eight_static_layout_matches_authored_source():
        level = create_campaign_level(8)
    
        assert level.id == "level-08"
        assert level.name == "Deep Sea Trench — Dive 2"
        assert level.world_id == "deep-sea-trench"
        assert level.world_name == "Deep Sea Trench"
        assert level.width == 4_800
        assert len(level.platforms) == 4
        assert len(level.hazards) == 3
>       assert len(level.decorations) == 9
E       AssertionError: assert 13 == 9
E        +  where 13 = len((Decoration(kind='crystal', x=160, y=470, scale=1.5), Decoration(kind='angler', x=960, y=315, scale=1.1), Decoration(k...ecoration(kind='rift-spire', x=680, y=470, scale=1.3), Decoration(kind='abyss-crystal', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='crystal', x=160, y=470, scale=1.5), Decoration(kind='angler', x=960, y=315, scale=1.1), Decoration(k...ecoration(kind='rift-spire', x=680, y=470, scale=1.3), Decoration(kind='abyss-crystal', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=8, id='level-08', name='Deep Sea Trench — Dive 2', world_id='deep-sea-trench', world_name='Deep S...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_campaign.py:139: AssertionError
```

### FAILED: tests.test_campaign :: test_kelp_forest_level_ten_static_layout_matches_authored_source

- Where: `tests.test_campaign`
- Message: AssertionError: assert 14 == 9

```
def test_kelp_forest_level_ten_static_layout_matches_authored_source():
        level = create_campaign_level(10)
    
        assert level.id == "level-10"
        assert level.name == "Kelp Forest — Dive 1"
        assert level.world_id == "kelp-forest"
        assert level.world_name == "Kelp Forest"
        assert level.width == 4_800
        assert len(level.platforms) == 4
        assert len(level.hazards) == 3
>       assert len(level.decorations) == 9
E       AssertionError: assert 14 == 9
E        +  where 14 = len((Decoration(kind='kelp', x=260, y=470, scale=1.6), Decoration(kind='kelp', x=1120, y=470, scale=1.4), Decoration(kind=..., Decoration(kind='kelp-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='kelp', x=260, y=470, scale=1.6), Decoration(kind='kelp', x=1120, y=470, scale=1.4), Decoration(kind=..., Decoration(kind='kelp-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=10, id='level-10', name='Kelp Forest — Dive 1', world_id='kelp-forest', world_name='Kelp Forest',...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_campaign.py:188: AssertionError
```

### FAILED: tests.test_campaign :: test_deep_sea_trench_level_nine_static_layout_matches_authored_source

- Where: `tests.test_campaign`
- Message: AssertionError: assert 13 == 9

```
def test_deep_sea_trench_level_nine_static_layout_matches_authored_source():
        level = create_campaign_level(9)
    
        assert level.id == "level-09"
        assert level.name == "Deep Sea Trench — Dive 3"
        assert level.world_id == "deep-sea-trench"
        assert level.world_name == "Deep Sea Trench"
        assert level.width == 4_800
        assert len(level.platforms) == 4
        assert len(level.hazards) == 3
>       assert len(level.decorations) == 9
E       AssertionError: assert 13 == 9
E        +  where 13 = len((Decoration(kind='crystal', x=250, y=470, scale=1.4), Decoration(kind='angler', x=1250, y=315, scale=1.2), Decoration(...ecoration(kind='rift-spire', x=680, y=470, scale=1.3), Decoration(kind='abyss-crystal', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='crystal', x=250, y=470, scale=1.4), Decoration(kind='angler', x=1250, y=315, scale=1.2), Decoration(...ecoration(kind='rift-spire', x=680, y=470, scale=1.3), Decoration(kind='abyss-crystal', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=9, id='level-09', name='Deep Sea Trench — Dive 3', world_id='deep-sea-trench', world_name='Deep S...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_campaign.py:229: AssertionError
```

### FAILED: tests.test_campaign :: test_kelp_forest_level_eleven_static_layout_matches_authored_source

- Where: `tests.test_campaign`
- Message: AssertionError: assert 13 == 9

```
def test_kelp_forest_level_eleven_static_layout_matches_authored_source():
        level = create_campaign_level(11)
    
        assert level.id == "level-11"
        assert level.name == "Kelp Forest — Dive 2"
        assert level.world_id == "kelp-forest"
        assert level.world_name == "Kelp Forest"
        assert level.width == 4_800
        assert [platform.id for platform in level.platforms] == [
            "fern-bank", "root-crossing", "green-basin", "canopy-exit"
        ]
        assert [(platform.x, platform.width) for platform in level.platforms] == [
            (0, 610), (770, 940), (1870, 900), (2930, 1870)
        ]
        assert [hazard.id for hazard in level.hazards] == [
            "thorns-a", "spore-bloom", "thorns-b"
        ]
>       assert len(level.decorations) == 9
E       AssertionError: assert 13 == 9
E        +  where 13 = len((Decoration(kind='kelp', x=180, y=470, scale=1.8), Decoration(kind='flower', x=1030, y=470, scale=1.4), Decoration(kin..., Decoration(kind='kelp-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='kelp', x=180, y=470, scale=1.8), Decoration(kind='flower', x=1030, y=470, scale=1.4), Decoration(kin..., Decoration(kind='kelp-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=11, id='level-11', name='Kelp Forest — Dive 2', world_id='kelp-forest', world_name='Kelp Forest',...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_campaign.py:278: AssertionError
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[6]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AssertionError: (6, 'colossus-upper-current', 'inside')

```
level_number = 6

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
        custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )
        try:
            for zone in document["current_zones"]:
                assert zone.get("requires"), (level_number, zone["id"])
                for game in (campaign, custom):
                    _set_current_gate_states(game, document, zone)
    
                x, y = float(zone["x"]), float(zone["y"])
                width, height = float(zone["w"]), float(zone["h"])
                cases = (
                    ("inside", x + width / 2, y + height / 2),
                    # The player's body overlaps the zone by one pixel, while its
                    # centre remains one pixel outside the left boundary.
                    ("body-overlap-edge", x - campaign.player.width / 2 + 1.0, y + height / 2),
                    # A strict AABB overlap must not count when the body only
                    # touches the zone boundary.
                    ("body-touch-edge", x - campaign.player.width / 2, y + height / 2),
                )
                for case, cx, cy in cases:
                    _place_player_center(campaign, cx, cy)
                    _place_player_center(custom, cx, cy)
                    campaign.puzzle.update_currents(campaign.player)
                    custom._update_custom_currents(custom.player)
                    expected = _source_current_at(document, level_number, campaign)
>                   assert _current_tuple(campaign) == pytest.approx(expected), (
                        level_number, zone["id"
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[1]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)

```
number = 1

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
        imported = to_campaign_level(document)
        assert imported.width == authored.width
        assert imported.height == authored.height
        assert imported.start == authored.start
        assert imported.exit_bounds == authored.exit_bounds
        assert imported.platforms == authored.platforms
        assert imported.hazards == authored.hazards
>       assert imported.collectibles == authored.collectibles
E       AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)
E         
E         At index 5 diff: #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m2740.0#x1B[39;49;00m, y=#x1B[94m378.0#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m1080#x1B[39;49;00m, y=#x1B[94m382#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Right contains one more item: #x1B[0mCollectible(#x1B[...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:209: AssertionError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[4]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)

```
number = 4

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
        imported = to_campaign_level(document)
        assert imported.width == authored.width
        assert imported.height == authored.height
        assert imported.start == authored.start
        assert imported.exit_bounds == authored.exit_bounds
        assert imported.platforms == authored.platforms
        assert imported.hazards == authored.hazards
>       assert imported.collectibles == authored.collectibles
E       AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)
E         
E         At index 5 diff: #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge-4#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m2100.0#x1B[39;49;00m, y=#x1B[94m386.0#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-4#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m1280#x1B[39;49;00m, y=#x1B[94m382#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Right contains one more item: #x1B[0mCollectible(#x1B[...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:209: AssertionError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[7]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)

```
number = 7

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
        imported = to_campaign_level(document)
        assert imported.width == authored.width
        assert imported.height == authored.height
        assert imported.start == authored.start
        assert imported.exit_bounds == authored.exit_bounds
        assert imported.platforms == authored.platforms
        assert imported.hazards == authored.hazards
>       assert imported.collectibles == authored.collectibles
E       AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)
E         
E         At index 5 diff: #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge-7#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m1980.0#x1B[39;49;00m, y=#x1B[94m392.0#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-7#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m1180#x1B[39;49;00m, y=#x1B[94m382#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Right contains one more item: #x1B[0mCollectible(#x1B[...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:209: AssertionError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[10]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)

```
number = 10

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
        imported = to_campaign_level(document)
        assert imported.width == authored.width
        assert imported.height == authored.height
        assert imported.start == authored.start
        assert imported.exit_bounds == authored.exit_bounds
        assert imported.platforms == authored.platforms
        assert imported.hazards == authored.hazards
>       assert imported.collectibles == authored.collectibles
E       AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)
E         
E         At index 5 diff: #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge-10#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m2355.0#x1B[39;49;00m, y=#x1B[94m442.0#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-10#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m1280#x1B[39;49;00m, y=#x1B[94m382#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Right contains one more item: #x1B[0mCollectible(...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:209: AssertionError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[13]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)

```
number = 13

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
        imported = to_campaign_level(document)
        assert imported.width == authored.width
        assert imported.height == authored.height
        assert imported.start == authored.start
        assert imported.exit_bounds == authored.exit_bounds
        assert imported.platforms == authored.platforms
        assert imported.hazards == authored.hazards
>       assert imported.collectibles == authored.collectibles
E       AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)
E         
E         At index 5 diff: #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge-13#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m2305.0#x1B[39;49;00m, y=#x1B[94m442.0#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-13#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m1180#x1B[39;49;00m, y=#x1B[94m382#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Right contains one more item: #x1B[0mCollectible(...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:209: AssertionError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[16]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)

```
number = 16

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
        imported = to_campaign_level(document)
        assert imported.width == authored.width
        assert imported.height == authored.height
        assert imported.start == authored.start
        assert imported.exit_bounds == authored.exit_bounds
        assert imported.platforms == authored.platforms
        assert imported.hazards == authored.hazards
>       assert imported.collectibles == authored.collectibles
E       AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)
E         
E         At index 5 diff: #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge-16#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m2355.0#x1B[39;49;00m, y=#x1B[94m442.0#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-16#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m1280#x1B[39;49;00m, y=#x1B[94m382#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Right contains one more item: #x1B[0mCollectible(...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:209: AssertionError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[19]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)

```
number = 19

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
        imported = to_campaign_level(document)
        assert imported.width == authored.width
        assert imported.height == authored.height
        assert imported.start == authored.start
        assert imported.exit_bounds == authored.exit_bounds
        assert imported.platforms == authored.platforms
        assert imported.hazards == authored.hazards
>       assert imported.collectibles == authored.collectibles
E       AssertionError: assert (Collectible(...ower_up=None)) == (Collectible(...up=None), ...)
E         
E         At index 5 diff: #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge-19#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mbadge#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m2335.0#x1B[39;49;00m, y=#x1B[94m442.0#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0mCollectible(#x1B[96mid#x1B[39;49;00m=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-19#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, kind=#x1B[33m'#x1B[39;49;00m#x1B[33mpearl#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, x=#x1B[94m1180#x1B[39;49;00m, y=#x1B[94m382#x1B[39;49;00m, power_up=#x1B[94mNone#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Right contains one more item: #x1B[0mCollectible(...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:209: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_keyboard_selection_nudge_copy_paste_and_delete

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 8 == 6

```
def test_editor_keyboard_selection_nudge_copy_paste_and_delete() -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.selected = None
        editor.selected_items = set()
        editor.clipboard = []
        editor.grid = 20
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
        editor.select_all()
>       assert len(editor.selected_items) == 6
E       AssertionError: assert 8 == 6
E        +  where 8 = len({('collectibles', 0), ('decorations', 0), ('enemies', 0), ('exit', 0), ('hazards', 0), ('platforms', 0), ...})
E        +    where {('collectibles', 0), ('decorations', 0), ('enemies', 0), ('exit', 0), ('hazards', 0), ('platforms', 0), ...} = <orca_game.editor.app.Editor object at 0x000001142F842810>.selected_items

tests\test_custom_level.py:609: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_draw_order_panel_keyboard_focus_wraps_and_activates

- Where: `tests.test_custom_level`
- Message: assert 7 == 5

```
def test_editor_draw_order_panel_keyboard_focus_wraps_and_activates() -> None:
        pygame = pytest.importorskip("pygame")
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["platforms"] = [
            {"id": "p0", "x": 0, "y": 400, "w": 80, "h": 20},
            {"id": "p1", "x": 100, "y": 400, "w": 80, "h": 20},
        ]
        editor.doc["hazards"] = [{"id": "h0", "kind": "spikes", "x": 200, "y": 400, "w": 20, "h": 20}]
        editor.screen = pygame.Surface((1280, 720))
        editor.layer_focus_index = None
        editor.layer_scroll = 0
        editor.selected = None
        editor.selected_items = set()
        editor.message = ""
    
        assert editor._move_layer_focus(1) is True
        assert editor.layer_focus_index == 0
        assert editor._move_layer_focus(-1) is True
        # The layer panel now includes all five placeable categories.
>       assert editor.layer_focus_index == 5
E       assert 7 == 5
E        +  where 7 = <orca_game.editor.app.Editor object at 0x0000011447912AD0>.layer_focus_index

tests\test_custom_level.py:1324: AssertionError
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[6-ruin-colossus]

- Where: `tests.test_custom_level`
- Message: assert True is False

```
level_number = 6, guardian_id = 'ruin-colossus'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[6]

- Where: `tests.test_custom_level`
- Message: AssertionError: (6, 'colossus-upper-current')

```
number = 6

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
    
        for zone in restored["current_zones"]:
            requirements = zone.get("requires", ())
            for game in (campaign, custom):
                for requirement in requirements:
                    game.puzzle.states[requirement["id"]] = requirement.get("state", True)
                game.player.x = (
                    float(zone["x"]) + float(zone["w"]) / 2 - game.player.width / 2
                )
                game.player.y = (
                    float(zone["y"]) + float(zone["h"]) / 2 - game.player.height / 2
                )
    
            campaign.puzzle.update_currents(campaign.player)
            custom._update_custom_currents(custom.player)
>           assert custom.player.current_flow_x == pytest.approx(
                campaign.player.current_flow_x
            ), (number, zone["id"])
E           AssertionError: (6, 'colossus-upper-current')
E           assert 90.0 == 0.0 ± 1.0e-12
E             
E             comparison failed
E             Obtained: 90.0
E             Expected: 0.0 ± 1.0e-12

tests\test_custom_level.py:5852: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_reverse_tab_cycle_starts_at_last_canvas_object

- Where: `tests.test_custom_level`
- Message: AssertionError: assert ('platforms', 1) == ('puzzle_devices', 1)

```
def test_editor_reverse_tab_cycle_starts_at_last_canvas_object() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["puzzle_devices"] = [
            {"id": "first-switch", "x": 180, "y": 120},
            {"id": "last-switch", "x": 480, "y": 120},
        ]
        editor.selected = None
        editor.selected_items.clear()
    
        editor.cycle_selection(reverse=True)
>       assert editor.selected == ("puzzle_devices", 1)
E       AssertionError: assert ('platforms', 1) == ('puzzle_devices', 1)
E         
E         At index 0 diff: #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mplatforms#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mpuzzle_devices#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:6467: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_predator_prey_hunt_occluder_is_a_native_canvas_object

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_predator_prey_hunt_occluder_is_a_native_canvas_object() -> None:
        editor = Editor(create_window=False)
        try:
            editor._ensure_predator_prey_profile()
            editor.tool = "predator_prey_occluder"
            editor.place_rectangle((320, 180), (520, 300))
            occluder = editor.doc["predator_prey"]["occluders"][0]
            assert (occluder["x"], occluder["y"], occluder["w"], occluder["h"]) == (320, 180, 200, 120)
            assert editor.selected == ("predator_prey_occluders", 0)
            assert hit_test(editor.doc, (400, 220)) == ("predator_prey_occluders", 0)
            editor.nudge_selection(16, 8)
            assert (occluder["x"], occluder["y"]) == (336, 188)
            editor.copy_selection()
            editor.paste_selection()
            assert len(editor.doc["predator_prey"]["occluders"]) == 2
            assert editor.doc["predator_prey"]["occluders"][1]["id"] != occluder["id"]
>           assert validate_level(editor.doc) == []
E           assert [ValidationIs...nter-minnow')] == []
E             
E             Left contains 2 more items, first extra item: #x1B[0mValidationIssue(severity=#x1B[33m'#x1B[39;49;00m#x1B[33mwarning#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, message=#x1B[33m"#x1B[39;49;00m#x1B[33mplatform gap between #x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[33mplatform-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[33m and #x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[33mplatform-2#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[33m is 3740 px; review traversal#x1B[39;49;00m#x1B[33m"#x1B[39;49;00m, object_id=#x1B[33m'#x1B[39;49;00m#x1B[33mplatform-2#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:36: AssertionError

During handling of the above exception, another exception occurred:

    def test_predator_prey_hunt_occluder_is_a_native_canvas_object() -> None:
        editor = Editor(create_window=False)
        try:
            editor._ensure_predator_prey_profile()
            editor.tool = "predator_prey_occluder"
            editor.place_rectangle((320, 180), (520, 300))
            occluder = editor.doc["predator_prey"]["occluders"][0]
            assert (occluder["x"], occluder["y"], occluder["w"], occluder["h"]) == (320, 180, 200, 120)
            assert editor.selected == ("predator_prey_occluders", 
```

### FAILED: tests.test_editor_native_profile_authoring :: test_predator_prey_hunt_occluders_participate_in_keyboard_selection_cycle

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_predator_prey_hunt_occluders_participate_in_keyboard_selection_cycle() -> None:
        editor = Editor(create_window=False)
        try:
            editor._ensure_predator_prey_profile()
            editor.tool = "predator_prey_occluder"
            editor.place_rectangle((100, 100), (180, 160))
            editor.place_rectangle((260, 100), (340, 160))
    
            assert editor.selected == ("predator_prey_occluders", 1)
            editor.cycle_selection()
>           assert editor.selected == ("predator_prey_occluders", 0)
E           AssertionError: assert ('predator_prey_occluders', 1) == ('predator_prey_occluders', 0)
E             
E             At index 1 diff: #x1B[0m#x1B[94m1#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:54: AssertionError

During handling of the above exception, another exception occurred:

    def test_predator_prey_hunt_occluders_participate_in_keyboard_selection_cycle() -> None:
        editor = Editor(create_window=False)
        try:
            editor._ensure_predator_prey_profile()
            editor.tool = "predator_prey_occluder"
            editor.place_rectangle((100, 100), (180, 160))
            editor.place_rectangle((260, 100), (340, 160))
    
            assert editor.selected == ("predator_prey_occluders", 1)
            editor.cycle_selection()
            assert editor.selected == ("predator_prey_occluders", 0)
            editor.cycle_selection(reverse=True)
            assert editor.selected == ("predator_prey_occluders", 1)
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:58: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_keyboard_selection_cycle_follows_horizontal_world_order_across_types

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_keyboard_selection_cycle_follows_horizontal_world_order_across_types() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["platforms"] = [{"id": "p1", "x": 300, "y": 300, "w": 120, "h": 20, "one_way": False, "angle": 0.0}]
            editor.doc["hazards"] = [{"id": "h1", "kind": "spikes", "x": 100, "y": 300, "w": 40, "h": 20}]
            editor.doc["enemies"] = [{"id": "e1", "type": "walker", "x": 400, "y": 260, "platform": "p1"}]
            editor.doc["collectibles"] = [{"id": "c1", "kind": "badge", "x": 200, "y": 260}]
    
            editor.selected = ("platforms", 0)
            editor.cycle_selection()
            assert editor.selected == ("enemies", 0)
            editor.cycle_selection()
>           assert editor.selected == ("hazards", 0)
E           AssertionError: assert ('start', 0) == ('hazards', 0)
E             
E             At index 0 diff: #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mstart#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mhazards#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:73: AssertionError

During handling of the above exception, another exception occurred:

    def test_keyboard_selection_cycle_follows_horizontal_world_order_across_types() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["platforms"] = [{"id": "p1", "x": 300, "y": 300, "w": 120, "h": 20, "one_way": False, "angle": 0.0}]
            editor.doc["hazards"] = [{"id": "h1", "kind": "spikes", "x": 100, "y": 300, "w": 40, "h": 20}]
            editor.doc["enemies"] = [{"id": "e1", "type": "walker", "x": 400, "y": 260, "platform": "p1"}]
            editor.doc["collectibles"] = [{"id": "c1", "kind": "badge", "x": 200, "y": 260}]
    
            editor.selected = ("platforms", 0)
            editor.cycle_selection()
            assert editor.selected == ("enemies", 0)
            editor.cycle_selection()
            assert editor.selected == ("hazards", 0)
            editor.cycle_selection(reverse=True)
            assert editor.selected == ("enemies", 0)
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_autho
```

### FAILED: tests.test_editor_native_profile_authoring :: test_shift_f10_opens_keyboard_context_menu_for_selection

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_shift_f10_opens_keyboard_context_menu_for_selection() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["platforms"] = [{"id": "platform-1", "x": 120, "y": 300, "w": 160, "h": 20, "one_way": False, "angle": 0.0}]
            editor.selected = ("platforms", 0)
            editor.selected_items = {editor.selected}
    
>           editor.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F10, mod=pygame.KMOD_SHIFT, unicode=""))

tests\test_editor_native_profile_authoring.py:87: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\events.py:19: in handle
    self._handle_event(event)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x0000011447F4E150>
event = <Event(768-KeyDown {'key': 1073741891, 'mod': 3, 'unicode': ''})>

    def _handle_event(self, event: pygame.event.Event) -> None:
        errors = self._document_errors()
        if errors and event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.space_pan_held:
                self.drag_start = None
            self.space_pan_held = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.dialog:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            on_canvas = SIDEBAR <= mouse_x < self.screen.get_width() - INSPECTOR and mouse_y >= 42
            if on_canvas and not self.palette_search_focus and self.inspector_focus_index is None:
                self.space_pan_held = True
                return
        if event.type == pygame.QUIT:
            if self.dirty: self._request_action("quit")
            else: self.running = False
        elif self.dialog and event.type == pygame.KEYDOWN:
            if self.dialog == "delete_references":
                if event.key == pygame.K_d:
                    targets = set(self.pending_delete_targets)
                    self.pending_delete_targets.clear()
                    self.pending_delete_dependents.clear()
                    self.dialog = ""
                    self._delete_selection_now(targets, detach=True)
                eli
```

### FAILED: tests.test_editor_native_profile_authoring :: test_layer_panel_scroll_range_includes_native_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: NameError: name 'INSPECTOR' is not defined

```
def test_layer_panel_scroll_range_includes_native_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.screen = pygame.Surface((1280, 720))
            editor.layer_panel_open = True
            editor.doc["predator_prey"] = {
                "occluders": [
                    {"id": f"occluder-{index}", "x": 100.0 + index * 110.0,
                     "y": 180.0, "w": 70.0, "h": 40.0}
                    for index in range(14)
                ],
            }
>           pygame.mouse.set_pos((editor.screen.get_width() - INSPECTOR - 110, 150))
                                                              ^^^^^^^^^
E           NameError: name 'INSPECTOR' is not defined

tests\test_editor_native_profile_authoring.py:842: NameError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prisms_support_complete_selection_copy_paste_and_delete

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_light_prisms_support_complete_selection_copy_paste_and_delete() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "obstacles": [],
                "prisms": [{"id": "prism-a", "x": 240.0, "y": 180.0,
                            "w": 48.0, "h": 48.0, "orientation": 0}],
            }
            target = ("light_prisms", 0)
            assert target in {(key, index) for key, index, _ in editor._layer_items()}
            editor.selected = target
            editor.selected_items = {target}
            editor.cycle_selection()
            assert editor.selected == target
            editor.copy_selection()
            editor.paste_selection()
            prisms = editor.doc["light_network"]["prisms"]
            assert len(prisms) == 2
            assert prisms[1]["id"] != prisms[0]["id"]
            assert prisms[1]["x"] == prisms[0]["x"] + editor.grid
>           editor.delete_selection()

tests\test_editor_native_profile_authoring.py:893: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\editing.py:893: in delete_selection
    self._delete_selection_now(targets)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x0000011447F6BD50>, targets = {('light_prisms', 1)}, detach = False

    def _delete_selection_now(self, targets: set[tuple[str, int]], *, detach: bool = False) -> None:
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        nested_keys = {"predator_prey_roster": "roster", "predator_prey_refuges": "refuges"}
        profile = self.doc.get("predator_prey", {})
        removable_nested = [
            (key, index) for key, index in targets
            if key in nested_keys and isinstance(profile, dict)
            and 0 <= index < len(profile.get(nested_keys[key], []))
        ]
        removable_surface_openings = [
            (key, index) for key, index in targets
            if key == "surface_openings"
            and 0 <= inde
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prism_selection_resolves_inspector_item

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_light_prism_selection_resolves_inspector_item() -> None:
        editor = Editor(create_window=False)
        try:
            prism = {"id": "prism-inspector", "x": 240.0, "y": 180.0,
                     "w": 48.0, "h": 48.0, "orientation": 0}
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "obstacles": [], "prisms": [prism],
            }
            assert editor._selection_item("light_prisms", 0) is prism
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:911: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prism_outputs_are_editable_as_validated_json

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_light_prism_outputs_are_editable_as_validated_json() -> None:
        editor = Editor(create_window=False)
        try:
            prism = {
                "id": "editable-prism", "x": 180, "y": 120, "radius": 22,
                "outputs": [
                    {"angle": -0.5, "color": "#ffcc88", "intensity": 0.6},
                    {"angle": 0.5, "color": "#88ccff", "intensity": 0.4},
                ],
            }
            editor.doc["light_network"] = {"prisms": [prism]}
            editor.selected = ("light_prisms", 0)
    
            outputs = {row[0]: row for row in editor._inspector_specs()}["outputs"]
            assert outputs[2] == '[{"angle":-0.5,"color":"#ffcc88","intensity":0.6},{"angle":0.5,"color":"#88ccff","intensity":0.4}]'
    
            editor._apply_inspector_value("outputs", '[{"angle":-1,"color":"#ffffff"},{"angle":1,"color":"#88ccff"}]')
            assert prism["outputs"] == [
                {"angle": -1, "color": "#ffffff"}, {"angle": 1, "color": "#88ccff"},
            ]
            editor._apply_inspector_value("outputs", '[{"angle":0,"color":"#ffffff"}]')
            assert len(prism["outputs"]) == 2
            assert "2–4" in editor.message
            editor._apply_inspector_value("outputs", '[{"angle":"bad","color":"#ffffff"},{"angle":1,"color":"#88ccff"}]')
            assert len(prism["outputs"]) == 2
            assert "2–4" in editor.message
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:941: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_global_light_network_effects_reject_invalid_targets_actions_and_requirements

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_global_light_network_effects_reject_invalid_targets_actions_and_requirements() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["light_network"] = {
                "sources": [], "mirrors": [], "receivers": [], "prisms": [],
                "obstacles": [], "effects": [{
                    "target": "source", "target_id": "beam-a", "action": "disable",
                }],
            }
            original = list(editor.doc["light_network"]["effects"])
            invalid_effects = [
                '[{"target":"prism","target_id":"p1","action":"disable"}]',
                '[{"target":"source","target_id":"s1","action":"rotate"}]',
                '[{"target":"source","target_id":"s1","action":"set_normal","normal":[1,0]}]',
                '[{"target":"mirror","target_id":"m1","action":"set_normal","normal":[1,"bad"]}]',
                '[{"target":"receiver","target_id":"r1","action":"disable","when":[{"state":true}]}]',
            ]
            for raw in invalid_effects:
                editor._apply_inspector_value("light_network.effects", raw)
                assert editor.doc["light_network"]["effects"] == original
                assert "Light effects" in editor.message
            editor._apply_inspector_value(
                "light_network.effects",
                '[{"target":"mirror","target_id":"m1","action":"set_normal","normal":[1,0],"when":[{"id":"switch-a","state":true}]}]',
            )
            assert editor.doc["light_network"]["effects"][0]["action"] == "set_normal"
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:971: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_global_light_network_effects_json_handler_accepts_and_preserves_values

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_global_light_network_effects_json_handler_accepts_and_preserves_values() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["light_network"] = {
                "sources": [{"id": "beam-a", "x": 0, "y": 0, "dir": [1, 0]}],
                "mirrors": [], "receivers": [], "prisms": [], "obstacles": [],
                "effects": [],
            }
            editor._apply_inspector_value(
                "light_network.effects",
                '[{"target":"source","target_id":"beam-a","when":[{"id":"switch-a","state":true}],"action":"disable"}]',
            )
            assert editor.doc["light_network"]["effects"] == [{
                "target": "source", "target_id": "beam-a",
                "when": [{"id": "switch-a", "state": True}], "action": "disable",
            }]
            editor._apply_inspector_value("light_network.effects", '[{"target":')
            assert editor.doc["light_network"]["effects"][0]["action"] == "disable"
            assert "valid JSON" in editor.message
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:994: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_global_light_network_inspector_can_edit_state_effects

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_global_light_network_inspector_can_edit_state_effects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "prisms": [], "obstacles": [], "effects": [],
            }
            specs = {row[0]: row for row in editor._inspector_specs()}
            assert "light_network.effects" in specs
            editor._apply_inspector_value(
                "light_network.effects",
                '[{"target":"source","target_id":"beam-a","when":[{"id":"switch-a","state":true}],"enabled":false}]',
            )
>           assert editor.doc["light_network"]["effects"] == [{
                "target": "source", "target_id": "beam-a",
                "when": [{"id": "switch-a", "state": True}], "enabled": False,
            }]
E           AssertionError: assert [] == [{'target': '...bled': False}]
E             
E             Right contains one more item: #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mtarget#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33msource#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mtarget_id#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mbeam-a#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mwhen#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [{#x1B[33m'#x1B[39;49;00m#x1B[33mid#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mswitch-a#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mstate#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94mTrue#x1B[39;49;00m}], #x1B[33m'#x1B[39;49;00m#x1B[33menabled#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94mFalse#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:1010: AssertionError

During handling of the above exception, another exception occurred:

    def test_global_light_network_inspector_can_edit_state_effects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "prisms": [], "obstacles": [], "effects": [],
            }
            specs = {row[0]: row for row in editor._inspe
```

### FAILED: tests.test_editor_native_profile_authoring :: test_global_light_network_inspector_can_edit_prism_collection

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_global_light_network_inspector_can_edit_prism_collection() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "prisms": [{"id": "before", "x": 20, "y": 30}],
                "obstacles": [],
            }
            editor._apply_inspector_value(
                "light_network.prisms",
                '[{"id":"after","x":80,"y":90,"radius":24}]',
            )
            assert editor.doc["light_network"]["prisms"] == [
                {"id": "after", "x": 80, "y": 90, "radius": 24},
            ]
            editor._apply_inspector_value("light_network.prisms", '[{"id":')
            assert editor.doc["light_network"]["prisms"][0]["id"] == "after"
            assert "valid JSON" in editor.message
            editor._apply_inspector_value("light_network.prisms", '["not-an-object"]')
            assert editor.doc["light_network"]["prisms"][0]["id"] == "after"
            assert "array of objects" in editor.message
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:1043: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_network_inspector_exposes_prism_collection

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_light_network_inspector_exposes_prism_collection() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "prisms": [{"id": "inspector-prism", "x": 20, "y": 30}],
                "obstacles": [],
            }
            specs = {row[0]: row for row in editor._inspector_specs()}
            assert "light_network.prisms" in specs
            assert '"inspector-prism"' in specs["light_network.prisms"][2]
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:1058: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prism_radius_can_be_resized_from_canvas_handle

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_light_prism_radius_can_be_resized_from_canvas_handle() -> None:
        editor = Editor(create_window=False)
        try:
            prism = {"id": "resizable-prism", "x": 240.0, "y": 180.0, "radius": 22.0}
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "obstacles": [], "prisms": [prism],
            }
            editor.selected = ("light_prisms", 0)
            editor.zoom = 1.0
            editor.camera_x = editor.camera_y = 0.0
            from orca_game.editor.shared import SIDEBAR
            handle_position = (round(SIDEBAR + prism["x"] + prism["radius"]),
                               round(42 + prism["y"]))
            assert editor.resize_handle_at(handle_position) == "radius"
            bounds = editor.object_bounds("light_prisms", 0)
            editor.resize_state = (("light_prisms", 0), "radius", bounds.copy(),
                                   (prism["x"] + prism["radius"], prism["y"]))
            editor.resize_snapshotted = False
            editor._apply_resize((prism["x"] + 64.0, prism["y"]))
            assert prism["radius"] == 64.0
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:1083: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prism_inspector_drag_and_delete_paths

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_light_prism_inspector_drag_and_delete_paths() -> None:
        editor = Editor(create_window=False)
        try:
            prism = {"id": "prism-interactions", "x": 240.0, "y": 180.0,
                     "w": 48.0, "h": 48.0, "orientation": 0}
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "obstacles": [], "prisms": [prism],
            }
>           assert editor._item("light_prisms", 0) is prism
                   ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute '_item'

tests\test_editor_native_profile_authoring.py:1095: AttributeError

During handling of the above exception, another exception occurred:

    def test_light_prism_inspector_drag_and_delete_paths() -> None:
        editor = Editor(create_window=False)
        try:
            prism = {"id": "prism-interactions", "x": 240.0, "y": 180.0,
                     "w": 48.0, "h": 48.0, "orientation": 0}
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "obstacles": [], "prisms": [prism],
            }
            assert editor._item("light_prisms", 0) is prism
            editor.screen = pygame.Surface((1280, 720))
            editor.zoom = 1.0
            editor.camera_x = editor.camera_y = 0.0
            from orca_game.editor.shared import SIDEBAR
            editor.tool = "select"
            start = (SIDEBAR + 240, 42 + 180)
            end = (SIDEBAR + 264, 42 + 192)
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=start,
            ))
            assert editor.selected == ("light_prisms", 0)
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONUP, button=1, pos=end,
            ))
            assert (prism["x"], prism["y"]) == (264.0, 192.0)
    
            editor.selected = ("light_prisms", 0)
            editor.selected_items = {editor.selected}
            editor.nudge_selection(16, 8)
            assert (prism["x"], prism["y"]) == (280.0, 200.0)
            editor.delete_selection()
            assert editor.doc["light_network"]["prisms"] == []
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Ed
```

### FAILED: tests.test_editor_native_profile_authoring :: test_deleting_puzzle_device_detaches_light_network_effect_requirements

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_deleting_puzzle_device_detaches_light_network_effect_requirements() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["puzzle_devices"] = [_device("switch-a")]
            editor.doc["light_network"] = {
                "sources": [{"id": "beam-a", "x": 0, "y": 0, "direction": [1, 0]}],
                "mirrors": [], "receivers": [], "prisms": [], "obstacles": [],
                "effects": [{
                    "target": "source", "target_id": "beam-a", "action": "disable",
                    "when": [{"id": "switch-a", "state": True},
                             {"device_id": "switch-b", "state": False}],
                }],
            }
            editor.selected = ("puzzle_devices", 0)
            editor.selected_items = {editor.selected}
            editor.delete_selection()
    
            assert editor.doc["puzzle_devices"] == []
>           assert editor.doc["light_network"]["effects"] == [{
                "target": "source", "target_id": "beam-a", "action": "disable",
                "when": [{"device_id": "switch-b", "state": False}],
            }]
E           AssertionError: assert [{'target': '...te': False}]}] == [{'target': '...te': False}]}]
E             
E             At index 0 diff: #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mtarget#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33msource#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mtarget_id#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mbeam-a#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33maction#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mdisable#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mwhen#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [{#x1B[33m'#x1B[39;49;00m#x1B[33mid#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mswitch-a#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mstate#x1B[3...
E             
E             ...Full output truncated, use '-vv' to show

tests\test_editor_native_profile_authoring.py:1140: AssertionError

During handling of the above exception, another exception occurred:

    def test_deleting_puzzle_device_detaches_light_network_effect_requirements() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc[
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_network_obstacles_require_object_reference_or_valid_rectangle

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_light_network_obstacles_require_object_reference_or_valid_rectangle() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["movable_objects"] = [{"id": "crate-a", "x": 10, "y": 20, "w": 30, "h": 40}]
            editor.doc["light_network"] = {
                "sources": [], "mirrors": [], "receivers": [], "prisms": [],
                "obstacles": [{"x": 10, "y": 20, "w": 30, "h": 40}],
            }
            valid = '[{"object_id":"crate-a","blocksLight":true},{"x":1,"y":2,"w":3,"h":4}]'
            editor._apply_inspector_value("light_network.obstacles", valid)
            assert editor.doc["light_network"]["obstacles"] == [
                {"object_id": "crate-a", "blocksLight": True},
                {"x": 1, "y": 2, "w": 3, "h": 4},
            ]
            previous = list(editor.doc["light_network"]["obstacles"])
            for invalid in ('[{"x":1,"y":2,"w":0,"h":4}]', '[{"object_id":""}]', '[{"object_id":"missing-crate"}]', '[{"x":1,"y":2,"w":"wide","h":4}]'):
                editor._apply_inspector_value("light_network.obstacles", invalid)
                assert editor.doc["light_network"]["obstacles"] == previous
                assert "Light obstacles must" in editor.message
        finally:
>           editor.close()
            ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute 'close'

tests\test_editor_native_profile_authoring.py:1168: AttributeError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_obstacles_are_native_canvas_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: AttributeError: 'Editor' object has no attribute 'close'

```
def test_light_obstacles_are_native_canvas_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.tool = "light_obstacle"
            editor.place((320.0, 240.0))
            obstacles = editor.doc["light_network"]["obstacles"]
            assert len(obstacles) == 1
            obstacle = obstacles[0]
            target = ("light_obstacles", 0)
    
            assert obstacle["id"].startswith("light-obstacle-")
            assert (obstacle["x"], obstacle["y"], obstacle["w"], obstacle["h"]) == (
                288.0, 216.0, 64.0, 48.0,
            )
            assert editor.object_bounds(*target) == pygame.Rect(288, 216, 64, 48)
            assert editor.hit_test((300.0, 230.0)) == target
>           assert editor._item(*target) is obstacle
                   ^^^^^^^^^^^^
E           AttributeError: 'Editor' object has no attribute '_item'

tests\test_editor_native_profile_authoring.py:1188: AttributeError

During handling of the above exception, another exception occurred:

    def test_light_obstacles_are_native_canvas_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.tool = "light_obstacle"
            editor.place((320.0, 240.0))
            obstacles = editor.doc["light_network"]["obstacles"]
            assert len(obstacles) == 1
            obstacle = obstacles[0]
            target = ("light_obstacles", 0)
    
            assert obstacle["id"].startswith("light-obstacle-")
            assert (obstacle["x"], obstacle["y"], obstacle["w"], obstacle["h"]) == (
                288.0, 216.0, 64.0, 48.0,
            )
            assert editor.object_bounds(*target) == pygame.Rect(288, 216, 64, 48)
            assert editor.hit_test((300.0, 230.0)) == target
            assert editor._item(*target) is obstacle
            assert [item[:2] for item in editor._layer_items()].count(target) == 1
    
            editor.select_all()
            assert target in editor.selected_items
    
            editor.screen = pygame.Surface((1280, 720))
            editor.zoom = 1.0
            editor.camera_x = editor.camera_y = 0.0
            from orca_game.editor.shared import SIDEBAR
            editor.tool = "select"
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=(SIDEBAR + 320, 42 + 240),
            ))
            edi
```

### FAILED: tests.test_editor_smoke :: test_background_flora_are_placeable_editable_and_visible_in_editor

- Where: `tests.test_editor_smoke`
- Message: NameError: name '_decoration_kinds' is not defined

```
make_editor = <function make_editor.<locals>.factory at 0x0000011447D38CC0>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-29/test_background_flora_are_plac0')

    def test_background_flora_are_placeable_editable_and_visible_in_editor(make_editor, tmp_path) -> None:
        """All 21 realm flora tools can be placed, adjusted, selected and saved."""
        from orca_game.editor.app import PALETTE, new_document
        from orca_game.custom_level import load_level
    
        expected = {
            "flora-fan-coral", "flora-sea-anemone", "flora-reef-sponge",
            "flora-temple-kelp", "flora-stone-anemone", "flora-ruin-sponge",
            "flora-abyss-vine", "flora-ghost-coral", "flora-void-sponge",
            "flora-giant-kelp", "flora-ribbon-grass", "flora-kelp-bloom",
            "flora-ice-algae", "flora-frost-kelp", "flora-snow-anemone",
            "flora-vent-tubeweed", "flora-sulfur-fan", "flora-thermal-moss",
            "flora-rune-kelp", "flora-aurora-reed", "flora-fjord-bloom",
        }
        flora_tools = {
            tool.split(":", 1)[1]
            for label, tool in PALETTE
            if tool.startswith("decoration:flora-") and label.startswith("Background flora:")
        }
        assert flora_tools == expected
    
        editor = make_editor()
        editor.doc = new_document()
        try:
            for index, kind in enumerate(sorted(expected)):
                editor.tool = f"decoration:{kind}"
                editor.place((220 + index * 36, 300))
                assert editor.selected == ("decorations", index)
                decoration = editor.doc["decorations"][index]
                assert decoration["kind"] == kind
                editor._apply_property("scale=1.5")
                assert decoration["scale"] == 1.5
                assert editor.hit_test((decoration["x"], decoration["y"])) == ("decorations", index)
    
>           editor.draw()

tests\test_editor_smoke.py:149: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\rendering.py:80: in draw
    self._draw_inspector(sw, sh)
orca_game\editor\inspector.py:1848: in _draw_inspector
    specs = self._inspector_specs()
            ^^^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\typed_collections.py:525: in inspector_specs
    specs = original(
```

### FAILED: tests.test_editor_smoke :: test_friendly_creatures_are_placeable_and_visible_in_editor

- Where: `tests.test_editor_smoke`
- Message: NameError: name '_decoration_kinds' is not defined

```
make_editor = <function make_editor.<locals>.factory at 0x0000011447D39A80>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-29/test_friendly_creatures_are_pl0')

    def test_friendly_creatures_are_placeable_and_visible_in_editor(make_editor, tmp_path) -> None:
        """All campaign friendly creatures have named palette tools and editable previews."""
        from orca_game.editor.app import PALETTE, new_document
        from orca_game.custom_level import load_level
    
        expected = {
            "friendly-reef-seahorse", "friendly-bubble-ray", "friendly-ruin-shrimp",
            "friendly-ruin-turtle", "friendly-abyss-jelly", "friendly-echo-squid",
            "friendly-kelp-seahorse", "friendly-leaf-ray", "friendly-ice-seal",
            "friendly-snow-jelly", "friendly-vent-crab", "friendly-glow-squid",
            "friendly-rune-fox", "friendly-aurora-ray", "friendly-reef-octopus",
            "friendly-ruin-seahorse", "friendly-glass-eel", "friendly-kelp-otter",
            "friendly-ice-penguin", "friendly-vent-shrimp", "friendly-fjord-whale",
        }
        tools = {
            tool.split(":", 1)[1]
            for label, tool in PALETTE
            if tool.startswith("decoration:friendly-") and label.startswith("Friendly creature:")
        }
        assert tools == expected
    
        editor = make_editor()
        editor.doc = new_document()
        try:
            for index, kind in enumerate(sorted(expected)):
                editor.tool = f"decoration:{kind}"
                editor.place((260 + index * 42, 340))
                assert editor.selected == ("decorations", index)
                assert editor.doc["decorations"][index]["kind"] == kind
                editor._apply_property("scale=1.5")
                assert editor.doc["decorations"][index]["scale"] == 1.5
                assert editor.hit_test((editor.doc["decorations"][index]["x"], editor.doc["decorations"][index]["y"])) == ("decorations", index)
>           editor.draw()

tests\test_editor_smoke.py:192: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\rendering.py:80: in draw
    self._draw_inspector(sw, sh)
orca_game\editor\inspector.py:1848: in _draw_inspector
    specs = self._inspector_specs()
            ^^^^^^^^^^^^^^^^^^^^^^^
orca_game\ed
```

### FAILED: tests.test_enemies :: test_level_one_spawns_four_source_authored_reef_walkers

- Where: `tests.test_enemies`
- Message: assert [(300, 360), ..., (4500, 320)] == [(300, 360), ..., (4500, 320)]

```
def test_level_one_spawns_four_source_authored_reef_walkers():
        level = create_campaign_level(1)
        walkers = WalkerSystem(level)
    
        assert len(walkers.enemies) == 4
>       assert [(round(enemy.x), round(enemy.y)) for enemy in walkers.enemies] == [
            (300, 360), (1100, 365), (2600, 315), (4500, 320)
        ]
E       assert [(300, 360), ..., (4500, 320)] == [(300, 360), ..., (4500, 320)]
E         
E         At index 1 diff: #x1B[0m(#x1B[94m1100#x1B[39;49;00m, #x1B[94m305#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0m(#x1B[94m1100#x1B[39;49;00m, #x1B[94m365#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_enemies.py:11: AssertionError
```

### FAILED: tests.test_journal :: test_realm_progress_awards_marking_only_when_every_entry_is_logged

- Where: `tests.test_journal`
- Message: AssertionError: assert (0, 11, 'Cora...', '✿', False) == (0, 10, 'Cora...', '✿', False)

```
def test_realm_progress_awards_marking_only_when_every_entry_is_logged():
        empty = realm_progress([])
>       assert empty[0][1:] == (0, 10, "Coral Bloom", "✿", False)
E       AssertionError: assert (0, 11, 'Cora...', '✿', False) == (0, 10, 'Cora...', '✿', False)
E         
E         At index 1 diff: #x1B[0m#x1B[94m11#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m10#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_journal.py:32: AssertionError
```

### FAILED: tests.test_level_eighteen :: test_level_eighteen_matches_authored_pressure_throne_layout

- Where: `tests.test_level_eighteen`
- Message: AssertionError: assert 13 == 9

```
def test_level_eighteen_matches_authored_pressure_throne_layout():
        level = create_campaign_level(18)
    
        assert level.id == "level-18"
        assert level.name == "Hadal Depths — Dive 3"
        assert level.world_id == "hadal-depths"
        assert [(p.id, p.x, p.width) for p in level.platforms] == [
            ("abyss-threshold", 0, 800),
            ("biolume-cavern", 960, 900),
            ("leviathan-rise", 2020, 900),
            ("hadal-throne", 3080, 1720),
        ]
        assert [(h.id, h.kind, h.x) for h in level.hazards] == [
            ("throne-vent-a", "vent", 720),
            ("throne-spines", "spikes", 1900),
            ("throne-vent-b", "vent", 2900),
        ]
>       assert len(level.decorations) == 9
E       AssertionError: assert 13 == 9
E        +  where 13 = len((Decoration(kind='angler', x=350, y=300, scale=1.5), Decoration(kind='crystal', x=1280, y=470, scale=1.7), Decoration(...ecoration(kind='vent-stack', x=680, y=470, scale=1.3), Decoration(kind='hadal-chimney', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='angler', x=350, y=300, scale=1.5), Decoration(kind='crystal', x=1280, y=470, scale=1.7), Decoration(...ecoration(kind='vent-stack', x=680, y=470, scale=1.3), Decoration(kind='hadal-chimney', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=18, id='level-18', name='Hadal Depths — Dive 3', world_id='hadal-depths', world_name='Hadal Depth...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_level_eighteen.py:37: AssertionError
```

### FAILED: tests.test_level_five :: test_sunken_ruins_level_five_matches_authored_layout

- Where: `tests.test_level_five`
- Message: AssertionError: assert 16 == 9

```
def test_sunken_ruins_level_five_matches_authored_layout():
        level = create_campaign_level(5)
    
        assert level.id == "level-05"
        assert level.name == "Sunken Ruins — Dive 2"
        assert level.world_id == "sunken-ruins"
        assert level.width == 4_800
        assert len(level.platforms) == 13
        assert len(level.hazards) == 3
>       assert len(level.decorations) == 9
E       AssertionError: assert 16 == 9
E        +  where 16 = len((Decoration(kind='urn', x=200, y=470, scale=1.1), Decoration(kind='pillar', x=1020, y=470, scale=1.4), Decoration(kind...Decoration(kind='ruin-arch', x=680, y=470, scale=1.3), Decoration(kind='broken-column', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='urn', x=200, y=470, scale=1.1), Decoration(kind='pillar', x=1020, y=470, scale=1.4), Decoration(kind...Decoration(kind='ruin-arch', x=680, y=470, scale=1.3), Decoration(kind='broken-column', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=5, id='level-05', name='Sunken Ruins — Dive 2', world_id='sunken-ruins', world_name='Sunken Ruins...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_level_five.py:43: AssertionError
```

### FAILED: tests.test_level_five :: test_flooded_archives_required_sequence_opens_archive_lift

- Where: `tests.test_level_five`
- Message: assert 2601.6651727372887 == 2600 ± 1

```
def test_flooded_archives_required_sequence_opens_archive_lift():
        puzzle = LevelFivePuzzle()
    
        _interact_at(puzzle, "reservoir-gate")
        _interact_at(puzzle, "west-current-gate")
        _interact_at(puzzle, "archive-polarity-control")
        _interact_at(puzzle, "archive-polarity-control")
        assert puzzle.states["archive-polarity-control"] == 2
    
        _interact_at(puzzle, "archive-iron-relic")
        assert puzzle.states["archive-iron-relic"] == 0, "the relic is no longer teleported by interaction"
        _settle_relic(puzzle)
        assert puzzle.states["archive-iron-relic"] == 1
        assert puzzle.states["archive-magnetic-cradle"] is True
>       assert puzzle.relic_x == pytest.approx(2600, abs=1.0)
E       assert 2601.6651727372887 == 2600 ± 1
E         
E         comparison failed
E         Obtained: 2601.6651727372887
E         Expected: 2600 ± 1

tests\test_level_five.py:99: AssertionError
```

### FAILED: tests.test_level_five :: test_waterwheel_magnetic_assist_guides_weight_into_cradle_without_pushing

- Where: `tests.test_level_five`
- Message: assert 3860.0 == 4250.0 ± 34

```
def test_waterwheel_magnetic_assist_guides_weight_into_cradle_without_pushing():
        puzzle = LevelFivePuzzle()
        _interact_at(puzzle, "east-waterwheel-gate")
        far = Player(x=10.0, y=10.0)
    
        for _ in range(180):
            puzzle.update(1 / 60, far)
    
>       assert puzzle.weight_x == pytest.approx(4250.0, abs=34.0)
E       assert 3860.0 == 4250.0 ± 34
E         
E         comparison failed
E         Obtained: 3860.0
E         Expected: 4250.0 ± 34

tests\test_level_five.py:280: AssertionError
```

### FAILED: tests.test_level_five :: test_stone_weight_is_locked_until_the_waterwheel_opens_then_pushed_continuously

- Where: `tests.test_level_five`
- Message: assert 1 == -1

```
def test_stone_weight_is_locked_until_the_waterwheel_opens_then_pushed_continuously():
        puzzle = LevelFivePuzzle()
        _push_weight(puzzle, 60)
        assert puzzle.weight_x == 3860, "locked while the east waterwheel sluice is closed"
        puzzle.states["east-waterwheel-gate"] = True
        _push_weight(puzzle, 30)
        assert 3860 < puzzle.weight_x < 4250
>       assert puzzle.states["archive-weight"] == -1
E       assert 1 == -1

tests\test_level_five.py:292: AssertionError
```

### FAILED: tests.test_level_four :: test_sunken_ruins_level_four_matches_authored_static_layout

- Where: `tests.test_level_four`
- Message: AssertionError: assert 17 == 9

```
def test_sunken_ruins_level_four_matches_authored_static_layout():
        level = create_campaign_level(4)
    
        assert level.id == "level-04"
        assert level.name == "Sunken Ruins — Dive 1"
        assert level.world_id == "sunken-ruins"
        assert level.width == 4_800
        assert len(level.platforms) == 13
        assert len(level.hazards) == 3
>       assert len(level.decorations) == 9
E       AssertionError: assert 17 == 9
E        +  where 17 = len((Decoration(kind='pillar', x=260, y=470, scale=1.3), Decoration(kind='urn', x=1130, y=470, scale=1.0), Decoration(kind...Decoration(kind='ruin-arch', x=680, y=470, scale=1.3), Decoration(kind='broken-column', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='pillar', x=260, y=470, scale=1.3), Decoration(kind='urn', x=1130, y=470, scale=1.0), Decoration(kind...Decoration(kind='ruin-arch', x=680, y=470, scale=1.3), Decoration(kind='broken-column', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=4, id='level-04', name='Sunken Ruins — Dive 1', world_id='sunken-ruins', world_name='Sunken Ruins...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_level_four.py:50: AssertionError
```

### FAILED: tests.test_level_four :: test_sunken_ruins_level_four_pickup_checkpoint_and_badge_coordinates

- Where: `tests.test_level_four`
- Message: AssertionError: assert 7 == 6

```
def test_sunken_ruins_level_four_pickup_checkpoint_and_badge_coordinates():
        level = create_campaign_level(4)
        items = {item.id: item for item in level.collectibles}
    
>       assert len(items) == 6
E       AssertionError: assert 7 == 6
E        +  where 7 = len({'sea-berry-4-1': Collectible(id='sea-berry-4-1', kind='powerup', x=540, y=350, power_up='sea-berry'), 'golden-krill-4...=350, power_up='bubble-shell'), 'life-4-4': Collectible(id='life-4-4', kind='life', x=3960, y=410, power_up=None), ...})

tests\test_level_four.py:64: AssertionError
```

### FAILED: tests.test_level_nineteen :: test_level_nineteen_matches_authored_rune_fjords_layout

- Where: `tests.test_level_nineteen`
- Message: AssertionError: assert 14 == 9

```
def test_level_nineteen_matches_authored_rune_fjords_layout():
        level = create_campaign_level(19)
    
        assert level.id == "level-19"
        assert level.name == "Nordic Realms — Dive 1"
        assert level.world_id == "nordic-realms"
        assert level.world_name == "Nordic Realms"
        assert level.boss_id is None
        assert [(p.id, p.x, p.width) for p in level.platforms] == [
            ("fjord-shore", 0, 700),
            ("rune-bridge", 860, 880),
            ("frozen-rootway", 1900, 900),
            ("valhalla-road", 2960, 1840),
        ]
        assert [(h.id, h.kind, h.x) for h in level.hazards] == [
            ("rune-thorns", "spikes", 620),
            ("frost-geyser", "vent", 1510),
            ("broken-rune", "spikes", 2760),
        ]
>       assert len(level.decorations) == 9
E       AssertionError: assert 14 == 9
E        +  where 14 = len((Decoration(kind='iceberg', x=220, y=470, scale=1.5), Decoration(kind='snowflake', x=1080, y=210, scale=1.4), Decorati..., Decoration(kind='rune-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='iceberg', x=220, y=470, scale=1.5), Decoration(kind='snowflake', x=1080, y=210, scale=1.4), Decorati..., Decoration(kind='rune-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=19, id='level-19', name='Nordic Realms — Dive 1', world_id='nordic-realms', world_name='Nordic Re...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_level_nineteen.py:40: AssertionError
```

### FAILED: tests.test_level_six :: test_sunken_ruins_level_six_has_authored_colossus_arena

- Where: `tests.test_level_six`
- Message: AssertionError: assert 16 == 9

```
def test_sunken_ruins_level_six_has_authored_colossus_arena():
        level = create_campaign_level(6)
    
        assert level.id == "level-06"
        assert level.name == "Sunken Ruins — Dive 3"
        assert level.world_id == "sunken-ruins"
        assert level.width == 8_200
        assert len(level.platforms) == 5
        assert len(level.hazards) == 3
>       assert len(level.decorations) == 9
E       AssertionError: assert 16 == 9
E        +  where 16 = len((Decoration(kind='pillar', x=300, y=470, scale=1.4), Decoration(kind='statue', x=1250, y=470, scale=1.5), Decoration(k...ecoration(kind='ruin-arch', x=2000, y=470, scale=1.3), Decoration(kind='broken-column', x=3300, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='pillar', x=300, y=470, scale=1.4), Decoration(kind='statue', x=1250, y=470, scale=1.5), Decoration(k...ecoration(kind='ruin-arch', x=2000, y=470, scale=1.3), Decoration(kind='broken-column', x=3300, y=470, scale=1.4), ...) = CampaignLevel(number=6, id='level-06', name='Sunken Ruins — Dive 3', world_id='sunken-ruins', world_name='Sunken Ruins...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_level_six.py:48: AssertionError
```

### FAILED: tests.test_level_sixteen :: test_level_sixteen_authored_layout_and_runtime_selection

- Where: `tests.test_level_sixteen`
- Message: AssertionError: assert 14 == 9

```
def test_level_sixteen_authored_layout_and_runtime_selection():
        level = create_campaign_level(16)
        game = Game(level_number=16)
    
        assert level.id == "level-16"
        assert level.name == "Hadal Depths — Dive 1"
        assert level.world_id == "hadal-depths"
        assert [platform.id for platform in level.platforms] == [
            "hadal-entry", "vent-field", "abyssal-shelf", "trench-floor"
        ]
        assert [hazard.id for hazard in level.hazards] == [
            "hadal-vent-a", "hadal-spines", "hadal-vent-b"
        ]
>       assert len(level.decorations) == 9
E       AssertionError: assert 14 == 9
E        +  where 14 = len((Decoration(kind='crystal', x=220, y=470, scale=1.6), Decoration(kind='angler', x=1030, y=300, scale=1.3), Decoration(...ecoration(kind='vent-stack', x=680, y=470, scale=1.3), Decoration(kind='hadal-chimney', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='crystal', x=220, y=470, scale=1.6), Decoration(kind='angler', x=1030, y=300, scale=1.3), Decoration(...ecoration(kind='vent-stack', x=680, y=470, scale=1.3), Decoration(kind='hadal-chimney', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=16, id='level-16', name='Hadal Depths — Dive 1', world_id='hadal-depths', world_name='Hadal Depth...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_level_sixteen.py:149: AssertionError
```

### FAILED: tests.test_level_twenty :: test_level_twenty_matches_authored_roots_of_yggdrasil_layout

- Where: `tests.test_level_twenty`
- Message: AssertionError: assert 13 == 9

```
def test_level_twenty_matches_authored_roots_of_yggdrasil_layout():
        level = create_campaign_level(20)
        assert level.id == "level-20"
        assert level.name == "Nordic Realms — Dive 2"
        assert level.world_id == "nordic-realms"
        assert level.width == 4800
        assert [(p.id, p.x, p.width) for p in level.platforms] == [
            ("yggdrasil-root", 0, 620), ("bifrost-span", 780, 940),
            ("frost-giant-court", 1850, 900), ("rune-cavern", 2910, 1890),
        ]
        assert [(h.id, h.kind, h.x) for h in level.hazards] == [
            ("bifrost-crack", "spikes", 500),
            ("niflheim-mist", "vent", 1740),
            ("giant-spines", "spikes", 2720),
        ]
>       assert len(level.decorations) == 9
E       AssertionError: assert 13 == 9
E        +  where 13 = len((Decoration(kind='pillar', x=190, y=470, scale=1.5), Decoration(kind='statue', x=1040, y=470, scale=1.4), Decoration(k..., Decoration(kind='rune-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='pillar', x=190, y=470, scale=1.5), Decoration(kind='statue', x=1040, y=470, scale=1.4), Decoration(k..., Decoration(kind='rune-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=20, id='level-20', name='Nordic Realms — Dive 2', world_id='nordic-realms', world_name='Nordic Re...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_level_twenty.py:31: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_level_twenty_one_matches_authored_ragnarok_sanctum_layout

- Where: `tests.test_level_twenty_one`
- Message: AssertionError: assert 13 == 9

```
def test_level_twenty_one_matches_authored_ragnarok_sanctum_layout():
        level = create_campaign_level(21)
        assert level.id == "level-21"
        assert level.name == "Nordic Realms — Dive 3: Ragnarok Sanctum"
        assert level.world_id == "nordic-realms"
        assert level.boss_id == "frost-jotunn"
        assert level.width == 4800
        assert [(p.id, p.x, p.width) for p in level.platforms] == [
            ("valhalla-gate", 0, 820),
            ("storm-bifrost", 980, 900),
            ("world-tree-court", 2040, 900),
            ("nordic-throne", 3100, 1700),
        ]
        assert [(h.id, h.kind, h.x) for h in level.hazards] == [
            ("thor-spark", "vent", 730),
            ("world-root-spikes", "spikes", 1930),
            ("storm-surge", "vent", 2920),
        ]
>       assert len(level.decorations) == 9
E       AssertionError: assert 13 == 9
E        +  where 13 = len((Decoration(kind='statue', x=280, y=470, scale=1.7), Decoration(kind='snowflake', x=1260, y=190, scale=1.5), Decoratio..., Decoration(kind='rune-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='statue', x=280, y=470, scale=1.7), Decoration(kind='snowflake', x=1260, y=190, scale=1.5), Decoratio..., Decoration(kind='rune-arch', x=680, y=470, scale=1.3), Decoration(kind='root-pillar', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=21, id='level-21', name='Nordic Realms — Dive 3: Ragnarok Sanctum', world_id='nordic-realms', wor...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_level_twenty_one.py:36: AssertionError
```

### FAILED: tests.test_presentation :: test_journal_hotkeys_navigation_and_screen_reader_field_notes

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'Entry 2 of 5' in 'Expedition Journal. 0 of 64 discoveries recorded. Coral Coast. 0 of 11 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'

```
def test_journal_hotkeys_navigation_and_screen_reader_field_notes():
        pygame.init()
        ui = Presentation()
    
        # The title screen and atlas both provide a direct Journal entry point.
        ui.handle_event(key(pygame.K_j))
        assert ui.mode == "journal"
        assert "Coral Coast" in ui.narration_text()
        assert "Unknown creature" in ui.narration_text()
        assert "Sideways locomotion" not in ui.narration_text()
    
        # Browsing moves the narrated entry; changing realm resets its scroll.
        ui.handle_event(key(pygame.K_DOWN))
        assert ui.journal_scroll == 1
>       assert "Entry 2 of 5" in ui.narration_text()
E       AssertionError: assert 'Entry 2 of 5' in 'Expedition Journal. 0 of 64 discoveries recorded. Coral Coast. 0 of 11 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'
E        +  where 'Expedition Journal. 0 of 64 discoveries recorded. Coral Coast. 0 of 11 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.' = narration_text()
E        +    where narration_text = <orca_game.presentation.Presentation object at 0x0000011447AEB1D0>.narration_text

tests\test_presentation.py:27: AssertionError
```

### FAILED: tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'10:easy': [....}, ...], ...} == {'1:easy': [{...0, ...}], ...}

```
def test_campaign_spawn_snapshot_matches_pre_editor_commit() -> None:
        """Compare every campaign spawn against the pre-editor engine, not a hand-copied fixture."""
        root = Path(__file__).resolve().parents[1]
        env = os.environ.copy()
        env.setdefault("SDL_VIDEODRIVER", "dummy")
        env.setdefault("SDL_AUDIODRIVER", "dummy")
        script = r"""
    import json
    from orca_game.enemies import WalkerSystem
    from orca_game.world import create_campaign_level
    result = {}
    for difficulty in ("easy", "hard"):
        for number in range(1, 22):
            system = WalkerSystem(create_campaign_level(number), difficulty=difficulty)
            result[f"{number}:{difficulty}"] = [
                {
                    "type": enemy.type,
                    "x": round(enemy.x, 6),
                    "y": round(enemy.y, 6),
                    "patrol_min": round(enemy.patrol_min, 6),
                    "patrol_max": round(enemy.patrol_max, 6),
                }
                for enemy in system.enemies
            ]
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    """
        with tempfile.TemporaryDirectory(prefix="orca-pre-editor-") as directory:
            baseline = Path(directory) / "baseline"
            subprocess.run(
                ["git", "worktree", "add", "--detach", str(baseline), PRE_EDITOR_COMMIT],
                cwd=root, check=True, capture_output=True, text=True,
            )
            try:
                completed = subprocess.run(
                    [sys.executable, "-c", script],
                    cwd=baseline / "ports" / "pygame",
                    env=env, check=True, capture_output=True, text=True,
                )
            finally:
                subprocess.run(
                    ["git", "worktree", "remove", "--force", str(baseline)],
                    cwd=root, check=False, capture_output=True, text=True,
                )
>       assert json.loads(completed.stdout) == _spawn_snapshot()
E       AssertionError: assert {'10:easy': [....}, ...], ...} == {'1:easy': [{...0, ...}], ...}
E         
E         Omitting 38 identical items, use -vv to show
E         Differing items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33m1:easy#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [{#x1B[33m'#x1B[39;49;00m#x1B[33mpatrol_max#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'custom_leve...d.py': 1, ...} == {'game.py': 8...r.py': 2, ...}

```
def test_game_level_number_branches_are_fully_audited() -> None:
        """Pin the complete set of number comparisons; a new branch requires an explicit audit."""
        game_source = (Path(__file__).resolve().parents[1] / "orca_game" / "game.py").read_text()
        actual = {}
        for owner, number in re.findall(
            r"\b(level_number|self\.world\.number)\s*==\s*(\d+)", game_source
        ):
            key = f"{owner}=={number}"
            actual[key] = actual.get(key, 0) + 1
        expected = {
            "level_number==1": 2, "level_number==2": 2, "level_number==3": 2,
            "level_number==4": 2, "level_number==5": 2, "level_number==6": 2,
            "level_number==7": 1, "level_number==8": 2, "level_number==9": 2,
            "level_number==10": 2, "level_number==11": 2, "level_number==12": 2,
            "level_number==13": 2, "level_number==14": 2, "level_number==15": 2,
            "level_number==16": 2, "level_number==17": 2, "level_number==18": 4,
            "level_number==19": 4, "level_number==20": 2, "level_number==21": 2,
            "self.world.number==1": 1, "self.world.number==2": 2,
            "self.world.number==3": 1, "self.world.number==4": 2,
            "self.world.number==5": 2, "self.world.number==6": 2,
            "self.world.number==8": 1, "self.world.number==9": 2,
            "self.world.number==10": 3, "self.world.number==11": 3,
            "self.world.number==12": 2, "self.world.number==13": 1,
            "self.world.number==14": 3, "self.world.number==15": 1,
            "self.world.number==16": 2, "self.world.number==17": 3,
            "self.world.number==18": 3, "self.world.number==19": 2,
            "self.world.number==20": 1, "self.world.number==21": 1,
        }
        assert actual == expected
    
        package_root = Path(__file__).resolve().parents[1] / "orca_game"
        audited_sites = {}
        for path in package_root.rglob("*.py"):
            source = path.read_text(encoding="utf-8")
            matches = re.findall(
                r"\b(?:level_number|(?:self\.)?world\.number|(?:self\.)?level\.number)\s*==\s*\d+",
                source,
            )
            if matches:
                audited_sites[path.relative_to(package_root).as_posix()] = len(matches)
        # Reviewed 2026-12-15. Custom levels use number 0, so every `== N` below is False for them.
        #   ga
```

## Slowest tests

- 7.89s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 1.93s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.50s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.49s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.20s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]

## Skipped (9)

- tests.test_puzzle_data_parity :: test_fixture_is_fresh_from_javascript_source
- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

