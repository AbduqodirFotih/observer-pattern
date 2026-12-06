# OB1 · Observer · easy: a Telegram-style channel (Python)
# Run: python3 ob1_channel.py        (Python 3.8 or newer, nothing to install)
# Edit only the YOUR CODE parts. Run again until every line says PASS.

# ======================= GIVEN: do NOT edit =============================
class Student:
    """A subscriber is anything with update(post). A student keeps a feed."""

    def __init__(self, name):
        self.name = name
        self.feed = []

    def update(self, post):
        self.feed.append(post)


class CounterBot:
    """Another kind of subscriber: a bot that only counts the posts."""

    def __init__(self):
        self.count = 0

    def update(self, post):
        self.count += 1


# ======================= TODAY'S CODE (works, but look at it) ===========
# The channel knows its two readers by name. A third reader means editing
# the channel.
class LegacyChannel:
    def __init__(self, aziz, malika):
        self.aziz = aziz
        self.malika = malika

    def publish(self, post):
        self.aziz.update(post)
        self.malika.update(post)


# ======================= YOUR CODE ======================================
class Channel:
    """The subject: it keeps a list of subscribers and knows nothing else about them."""

    def __init__(self):
        self._subscribers = []

    def subscribe(self, subscriber):
        # TODO 1: append the subscriber to self._subscribers.
        self._subscribers.append(subscriber)

    def unsubscribe(self, subscriber):
        # TODO 2: remove it from self._subscribers.
        if subscriber in self._subscribers:
            self._subscribers.remove(subscriber)

    def publish(self, post):
        """Tell every subscriber: call update(post) on each one, in the order they subscribed."""
        # TODO 3: call s.update(post) on every subscriber.
        for s in list(self._subscribers):
            s.update(post)

    def subscribe_once(self, subscriber):
        """STRETCH: the subscriber gets only the NEXT post, then is removed.
        Hint: subscribe a small wrapper object whose update calls
        subscriber.update(post) and then unsubscribes the wrapper itself.
        publish must loop over a COPY of the list: list(self._subscribers)."""
        # STRETCH: a small class Once with update(self, post): subscriber.update(post),
        # then channel.unsubscribe(self). Subscribe an instance of it.
        channel = self

        class Once:
            def update(self, post):
                subscriber.update(post)
                channel.unsubscribe(self)

        self.subscribe(Once())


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
        ch = Channel()
        aziz, malika = Student("Aziz"), Student("Malika")
        ch.subscribe(aziz)
        ch.subscribe(malika)
        ch.publish("exam on Monday")
        eq(["exam on Monday"], aziz.feed)
        eq(["exam on Monday"], malika.feed)
    check("1. every subscriber gets the post", False, t1)

    def t2():
        ch = Channel()
        a = Student("Aziz")
        ch.subscribe(a)
        ch.publish("1")
        ch.unsubscribe(a)
        ch.publish("2")
        eq(["1"], a.feed)
    check("2. after unsubscribe, no more posts", False, t2)

    def t3():
        ch = Channel()
        a, b = Student("Aziz"), Student("Bekzod")
        ch.subscribe(a)
        ch.publish("old")
        ch.subscribe(b)
        ch.publish("new")
        eq(["old", "new"], a.feed)
        eq(["new"], b.feed)
    check("3. a new subscriber gets only the new posts", False, t3)

    def t4():
        ch = Channel()
        bot = CounterBot()
        a = Student("Aziz")
        ch.subscribe(bot)
        ch.subscribe(a)
        for post in ["1", "2", "3"]:
            ch.publish(post)
        eq(3, bot.count)
        eq(3, len(a.feed))
    check("4. any kind of subscriber works", False, t4)

    def t5():
        x, y = Student("Aziz"), Student("Malika")
        LegacyChannel(x, y).publish("hi")
        eq(1, len(x.feed))
        ch = Channel()
        ten = [Student(f"student {i}") for i in range(1, 11)]
        for s in ten:
            ch.subscribe(s)
        ch.publish("hi")
        for s in ten:
            eq(["hi"], s.feed)
    check("5. ten readers, no change to the channel (today: exactly two)", False, t5)

    def t6():
        ch = Channel()
        a, b = Student("Aziz"), Student("Bekzod")
        ch.subscribe_once(a)
        ch.subscribe(b)
        ch.publish("1")
        ch.publish("2")
        eq(["1"], a.feed)
        eq(["1", "2"], b.feed)
    check("6. stretch: subscribe_once", True, t6)
    summary()


if __name__ == "__main__":
    run()
