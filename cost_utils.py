def calculate_cost_increase(previous, current):

    increase = current - previous

    if previous == 0:
        percentage = None
    else:
        percentage = (increase / previous) * 100

    return increase, percentage