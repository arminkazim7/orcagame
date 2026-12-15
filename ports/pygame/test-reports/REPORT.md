# Orca Adventure Pygame port test report

- Generated: 2026-12-15T08:40:21+00:00
- Commit: `eb286f53f52efc757ce9f120b95f2c6ebf56c575` (`main`)
- Commit subject: Merge pull request #191 from testuserforme123777-byte/fix/pygame-report-followup-7-failures
- Total: 1358  ·  passed 1356  ·  failed 2  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (2)

### FAILED: tests.test_custom_level :: test_rw4_imported_environment_profiles_match_campaign_system[13]

- Where: `tests.test_custom_level`
- Message: assert (0.0, 0.0, 4800.0, 540.0) == (0.0, 70.0, 4800.0, 770.0)

```
number = 13

    @pytest.mark.parametrize("number", [13, 18])
    def test_rw4_imported_environment_profiles_match_campaign_system(number: int) -> None:
        """Imported breath/pressure profiles preserve campaign geometry and responses."""
        authored = Game(level_number=number)
        document = from_campaign_level(create_campaign_level(number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
            custom_puzzle_devices=tuple(restored["puzzle_devices"]),
        )
    
        if number == 13:
            campaign_system = authored.breath_system
            custom_system = custom.breath_system
            assert campaign_system is not None and custom_system is not None
>           assert custom_system.zone == campaign_system.zone
E           assert (0.0, 0.0, 4800.0, 540.0) == (0.0, 70.0, 4800.0, 770.0)
E             At index 1 diff: 0.0 != 70.0
E             Use -v to get more diff

tests/test_custom_level.py:3412: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_twenty_one_duet_roles_and_solo_release_match_campaign

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'sanctum-duet-cache' in set()

```
def test_level_twenty_one_duet_roles_and_solo_release_match_campaign() -> None:
        document = from_campaign_level(create_campaign_level(21))
        assert len(document["objective"]["diver_plates"]) == 2
        assert document["objective"]["duet"]["min_players"] == 2
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        campaign = Game(level_number=21, coop=True)
        custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
            coop=True,
        )
        assert campaign.partner is not None and custom.partner is not None
        for game in (campaign, custom):
            game.player.x = 3750.0 - game.player.width / 2
            game.player.y = 330.0 - game.player.height / 2
            game.partner.x = 4000.0 - game.partner.width / 2
            game.partner.y = 330.0 - game.partner.height / 2
    
        campaign.puzzle.update(0.0, campaign.player, campaign.partner)
        custom.puzzle.update_diver_occupancy((custom.player, custom.partner))
        for device_id in ("sanctum-dawn-role", "sanctum-dusk-role"):
            assert custom.puzzle.states[device_id] == campaign.puzzle.states[device_id]
        assert custom.puzzle.duet_ready is True
        assert custom.puzzle.duet_ready == campaign.puzzle.duet_ready
        assert custom.puzzle.states["sanctum-duet-cache"] == (
            campaign.puzzle.states["sanctum-duet-cache"]
        )
>       assert "sanctum-duet-cache" in custom.puzzle.revealed
E       AssertionError: assert 'sanctum-duet-cache' in set()
E        +  where set() = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x70c3e4db34d0>.revealed
E        +    where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x70c3e4db34d0> = <orca_game.game.Game object at 0x70c3e4db0680>.puzzle

tests/test_custom_level.py:4430: AssertionError
```

## Slowest tests

- 4.87s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 4.30s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 3.22s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]
- 3.21s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 3.01s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

