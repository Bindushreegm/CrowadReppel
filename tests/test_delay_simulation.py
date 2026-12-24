from src.propagation import propagate_delay
from src.interventions import compare_interventions


def test_delay_propagation():
    assert propagate_delay(5, [1, 2, 0], 0.5) == [5.5, 7.0, 6.5]


def test_intervention_comparison():
    baseline, intervention = compare_interventions(5, [1, 2, 0], 0.5, 0.25)
    assert baseline == [5.5, 7.0, 6.5]
    assert intervention == [5.25, 6.25, 5.75]
