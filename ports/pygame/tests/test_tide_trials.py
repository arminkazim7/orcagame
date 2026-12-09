from orca_game.tide_trials import TRIALS, TideTrialRun


def test_trial_clock_counts_down_and_awards_score_medals():
    run = TideTrialRun(TRIALS[0], starting_score=100)
    run.update(30, 1800)
    assert run.remaining == 120
    assert run.final_score == 1700
    assert run.complete(2300) == "gold"
    assert run.complete(0) == "gold"


def test_trial_expiry_prevents_medal_even_with_high_score():
    run = TideTrialRun(TRIALS[1])
    run.update(TRIALS[1].time_limit + 5, 5000)
    assert run.remaining == 0
    assert run.complete(5000) == "none"


def test_trial_specs_reference_three_distinct_campaign_stages():
    assert [trial.level for trial in TRIALS] == [3, 12, 21]
    assert len({trial.id for trial in TRIALS}) == 3
