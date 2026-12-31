from cost_utils import calculate_cost_increase


def test_cost_increase():

    increase, percentage = calculate_cost_increase(
        100, 150
    )

    assert increase == 50
    assert percentage == 50


def test_cost_decrease():

    increase, percentage = calculate_cost_increase(
        200, 150
    )

    assert increase == -50
    assert percentage == -25


def test_zero_previous_cost():

    increase, percentage = calculate_cost_increase(
        0, 100
    )

    assert increase == 100
    assert percentage is None