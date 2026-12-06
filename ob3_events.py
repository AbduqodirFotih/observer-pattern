# OB3 · Observer · easy: an event bus for an online shop (Python)
# Run: python3 ob3_events.py        (Python 3.8 or newer, nothing to install)
# Edit only the YOUR CODE parts. Run again until every line says PASS.

# ======================= GIVEN: do NOT edit =============================
sent = []  # what the services did, so the checks can see it


# The services. Each one is just a function that takes the order number.
def email(order_id):
    sent.append(f"email: order {order_id} paid")


def stock(order_id):
    sent.append(f"stock: order {order_id} packed")


def bonus(order_id):
    sent.append(f"bonus: +100 points for order {order_id}")


def refund(order_id):
    sent.append(f"refund: order {order_id}")


# ======================= TODAY'S CODE (works, but look at it) ===========
# Paying calls every service by hand. A new service (SMS, bonus points...)
# means editing this function.
def pay_legacy(order_id):
    email(order_id)
    stock(order_id)


def pay(bus, order_id):
    """given: with the bus, paying only announces that it happened."""
    bus.emit("paid", order_id)


# ======================= YOUR CODE ======================================
class EventBus:
    """Listeners sign up for an event by its name, like "paid" or "cancelled".
    The same idea as addEventListener in the browser."""

    def __init__(self):
        self._listeners = {}  # event name -> list of listener functions

    def on(self, event, listener):
        # TODO 1: self._listeners.setdefault(event, []).append(listener).
        self._listeners.setdefault(event, []).append(listener)

    def emit(self, event, data):
        """Call every listener of this event with data, in the order they signed up.
        An event nobody listens to does nothing."""
        # TODO 2: call listener(data) for every listener of this event.
        # No list for the event? do nothing (self._listeners.get(event, [])).
        for listener in list(self._listeners.get(event, [])):
            listener(data)

    def off(self, event, listener):
        # TODO 3: remove the listener from this event's list (if it is there).
        listeners = self._listeners.get(event, [])
        if listener in listeners:
            listeners.remove(listener)

    def once(self, event, listener):
        """STRETCH: the listener runs only for the NEXT time the event happens.
        Hint: sign up a small wrapper function that calls self.off(...) on
        itself, then calls the listener. emit must loop over a COPY of the list."""
        # STRETCH: def wrapper(data): self.off(event, wrapper); listener(data)
        # then self.on(event, wrapper).
        def wrapper(data):
            self.off(event, wrapper)
            listener(data)

        self.on(event, wrapper)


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
        sent.clear()
        bus = EventBus()
        bus.on("paid", email)
        bus.emit("paid", 7)
        eq(["email: order 7 paid"], sent)
    check("1. on, then emit", False, t1)

    def t2():
        sent.clear()
        bus = EventBus()
        bus.on("paid", email)
        bus.on("paid", stock)
        bus.emit("paid", 7)
        eq(["email: order 7 paid", "stock: order 7 packed"], sent)
    check("2. many listeners, in the order they signed up", False, t2)

    def t3():
        sent.clear()
        bus = EventBus()
        bus.on("paid", email)
        bus.on("cancelled", refund)
        bus.emit("cancelled", 7)
        eq(["refund: order 7"], sent)
        bus.emit("shipped", 7)
        eq(["refund: order 7"], sent)
    check("3. only the listeners of THAT event", False, t3)

    def t4():
        sent.clear()
        bus = EventBus()
        bus.on("paid", email)
        bus.on("paid", stock)
        bus.off("paid", email)
        bus.emit("paid", 7)
        eq(["stock: order 7 packed"], sent)
    check("4. off removes one listener", False, t4)

    def t5():
        sent.clear()
        pay_legacy(7)
        today = list(sent)
        sent.clear()
        bus = EventBus()
        bus.on("paid", email)
        bus.on("paid", stock)
        pay(bus, 7)
        eq(today, sent)
        sent.clear()
        bus.on("paid", bonus)
        pay(bus, 8)
        eq(["email: order 8 paid", "stock: order 8 packed", "bonus: +100 points for order 8"], sent)
    check("5. the same as today, and a new service without editing pay", False, t5)

    def t6():
        sent.clear()
        bus = EventBus()
        bus.once("paid", email)
        bus.emit("paid", 1)
        bus.emit("paid", 2)
        eq(["email: order 1 paid"], sent)
    check("6. stretch: once", True, t6)
    summary()


if __name__ == "__main__":
    run()
