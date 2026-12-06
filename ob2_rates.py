# OB2 · Observer · easy: screens that watch the dollar rate (Python)
# Run: python3 ob2_rates.py        (Python 3.8 or newer, nothing to install)
# Edit only the YOUR CODE parts. Run again until every line says PASS.

# ======================= GIVEN: do NOT edit =============================
class RateBoard:
    """The subject: it keeps a list of observers and tells each one the new rate
    (so'm for 1 USD). This time the subject is given: you write the observers."""

    def __init__(self):
        self._observers = []

    def subscribe(self, observer):
        self._observers.append(observer)

    def set_rate(self, rate):
        for o in self._observers:
            o.update(rate)


# ======================= TODAY'S CODE (works, but look at it) ===========
# The board knows every screen and how to draw it. A new screen means
# editing the board.
class LegacyScreen:
    def __init__(self):
        self.text = ""


class LegacyRateBoard:
    def __init__(self, widget, history):
        self.widget = widget
        self.history = history

    def set_rate(self, rate):
        self.widget.text = f"1 USD = {rate} so'm"
        self.history.append(rate)


# ======================= YOUR CODE ======================================
# Three observers. Each one has update(rate) and decides for itself what to do.
class PhoneWidget:
    """Shows the last rate, like "1 USD = 12650 so'm"."""

    def __init__(self):
        self.text = "no rate yet"

    def update(self, rate):
        # TODO 1: self.text = f"1 USD = {rate} so'm".
        self.text = f"1 USD = {rate} so'm"


class PriceAlert:
    """When the rate is ABOVE the limit, add an alert like "USD above 13000: 13050"."""

    def __init__(self, limit):
        self.limit = limit
        self.alerts = []

    def update(self, rate):
        # TODO 2: rate > self.limit? append f"USD above {self.limit}: {rate}" to self.alerts.
        if rate > self.limit:
            self.alerts.append(f"USD above {self.limit}: {rate}")


class RateHistory:
    """Keeps every rate. average() is the average of them, rounded (0 when empty)."""

    def __init__(self):
        self.rates = []

    def update(self, rate):
        # TODO 3: keep the rate in self.rates.
        self.rates.append(rate)

    def average(self):
        # TODO 3: no rates? 0. Otherwise round(sum(...) / len(...)).
        if not self.rates:
            return 0
        return round(sum(self.rates) / len(self.rates))


class Change:
    """STRETCH: the change from the previous rate, like "+50" or "-30".
    The first rate gives "first rate"."""

    def __init__(self):
        self.text = ""
        self._last = None

    def update(self, rate):
        # STRETCH: no self._last yet? "first rate". Otherwise the difference with a sign:
        # "+50" or "-30". Then remember this rate in self._last.
        if self._last is None:
            self.text = "first rate"
        else:
            self.text = f"{rate - self._last:+}"
        self._last = rate


# ======================= CHECKS: do NOT edit ============================
_counts = {"pass": 0, "fail": 0, "skip": 0}


def eq(expected, actual):
    if expected != actual:
        raise AssertionError(f"expected <{expected!r}> but got <{actual!r}>")


def same(a, b, what):
    if a is not b:
        raise AssertionError(what)


def check(name, stretch, fn):
    try:
        fn()
        _counts["pass"] += 1
        print(f"PASS  {name}")
    except NotImplementedError as e:
        if stretch:
            _counts["skip"] += 1
            print(f"SKIP  {name} (stretch not done)")
        else:
            _counts["fail"] += 1
            print(f"FAIL  {name}  -> {e}")
    except Exception as e:
        _counts["fail"] += 1
        print(f"FAIL  {name}  -> {type(e).__name__}: {e}")


def summary():
    print()
    print(f"{_counts['pass']} passed, {_counts['fail']} failed, {_counts['skip']} skipped")


def run():
    def t1():
        board = RateBoard()
        w = PhoneWidget()
        board.subscribe(w)
        board.set_rate(12650)
        eq("1 USD = 12650 so'm", w.text)
        board.set_rate(12700)
        eq("1 USD = 12700 so'm", w.text)
    check("1. the widget shows the last rate", False, t1)

    def t2():
        board = RateBoard()
        a = PriceAlert(13000)
        board.subscribe(a)
        board.set_rate(12900)
        board.set_rate(13000)
        eq([], a.alerts)
        board.set_rate(13050)
        eq(["USD above 13000: 13050"], a.alerts)
    check("2. the alert fires only above the limit", False, t2)

    def t3():
        board = RateBoard()
        h = RateHistory()
        eq(0, h.average())
        board.subscribe(h)
        for r in [12600, 12700, 12800]:
            board.set_rate(r)
        eq([12600, 12700, 12800], h.rates)
        eq(12700, h.average())
    check("3. the history keeps every rate and the average", False, t3)

    def t4():
        board = RateBoard()
        w, a, h = PhoneWidget(), PriceAlert(12750), RateHistory()
        for o in (w, a, h):
            board.subscribe(o)
        for r in [12700, 12800]:
            board.set_rate(r)
        eq("1 USD = 12800 so'm", w.text)
        eq(["USD above 12750: 12800"], a.alerts)
        eq(12750, h.average())
    check("4. one board, three different observers", False, t4)

    def t5():
        old_widget, old_history = LegacyScreen(), []
        LegacyRateBoard(old_widget, old_history).set_rate(12500)
        board = RateBoard()
        w, h = PhoneWidget(), RateHistory()
        board.subscribe(w)
        board.subscribe(h)
        board.set_rate(12500)
        eq(old_widget.text, w.text)
        eq(old_history, h.rates)
    check("5. the same screens as today, and the board doesn't know them", False, t5)

    def t6():
        board = RateBoard()
        c = Change()
        board.subscribe(c)
        board.set_rate(12600)
        eq("first rate", c.text)
        board.set_rate(12650)
        eq("+50", c.text)
        board.set_rate(12620)
        eq("-30", c.text)
    check("6. stretch: Change", True, t6)
    summary()


if __name__ == "__main__":
    run()
