from timing import timer


@timer
def add_prices(a, b):
    return a + b


def test_timer_returns_result():
    assert add_prices(100, b=200) == 300
