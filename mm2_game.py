# MM2 · Memento · easy: save points in a game (Python)
# Run: python3 mm2_game.py        (Python 3.8 or newer, nothing to install)
# Edit only the YOUR CODE parts. Run again until every line says PASS.


# ======================= TODAY'S CODE (works, but look at it) ===========
# The game "saves" by keeping the player object itself. The save is the
# same object as the player, so it changes along with the player.
def checkpoint_legacy(player):
    return player


# ======================= YOUR CODE ======================================
class Save:
    """The memento: a copy of the player's state at one moment."""

    def __init__(self, hp, level, items):  # given
        object.__setattr__(self, "hp", hp)
        object.__setattr__(self, "level", level)
        object.__setattr__(self, "items", items)  # careful: the list itself can still change

    def __setattr__(self, name, value):  # given
        raise AttributeError("a save can't be changed")

    def label(self):
        """STRETCH: a label for the load menu, like "level 2, 70 hp"."""
        # STRETCH: return f"level {self.level}, {self.hp} hp".
        return f"level {self.level}, {self.hp} hp"


class Player:
    """The originator."""

    def __init__(self):
        self._hp = 100
        self._level = 1
        self._items = []

    def hit(self, damage):  # given
        self._hp -= damage

    def level_up(self):  # given
        self._level += 1

    def pick_up(self, item):  # given
        self._items.append(item)

    def hp(self):  # given
        return self._hp

    def level(self):  # given
        return self._level

    def items(self):  # given
        return list(self._items)

    def checkpoint(self):
        """A Save with the hp, the level and a COPY of the items."""
        # TODO 1: return Save(self._hp, self._level, list(self._items)): a COPY of the items.
        return Save(self._hp, self._level, list(self._items))

    def load(self, save):
        """Put everything back from the save. Copy the items again, so the same
        save can be loaded twice."""
        # TODO 2: put hp and level back, and a COPY of save.items into self._items.
        self._hp = save.hp
        self._level = save.level
        self._items = list(save.items)


class SaveSlots:
    """The caretaker: named save slots. It never looks inside a Save."""

    def __init__(self, player):
        self.player = player
        self._slots = {}

    def save(self, name):
        """Keep a checkpoint of the player under this name."""
        # TODO 3: self._slots[name] = self.player.checkpoint().
        self._slots[name] = self.player.checkpoint()

    def load(self, name):
        """Load the slot. Returns False when there is no slot with this name."""
        # TODO 3: no slot with this name? return False.
        # Otherwise self.player.load(<the save>) and return True.
        if name not in self._slots:
            return False
        self.player.load(self._slots[name])
        return True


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
        p = Player()
        p.hit(30)
        s = p.checkpoint()
        p.hit(50)
        p.level_up()
        p.load(s)
        eq(70, p.hp())
        eq(1, p.level())
    check("1. load brings back hp and level", False, t1)

    def t2():
        p = Player()
        p.pick_up("sword")
        s = p.checkpoint()
        p.pick_up("shield")
        p.load(s)
        eq(["sword"], p.items())
    check("2. the save keeps its OWN copy of the items", False, t2)

    def t3():
        p = Player()
        s = p.checkpoint()
        p.load(s)
        p.pick_up("key")
        p.load(s)
        eq([], p.items())
    check("3. the same save can be loaded twice", False, t3)

    def t4():
        p = Player()
        legacy = checkpoint_legacy(p)
        p.hit(50)
        eq(50, legacy.hp())
        s = p.checkpoint()
        p.hit(20)
        p.load(s)
        eq(50, p.hp())
    check("4. today's save changes along with the player", False, t4)

    def t5():
        p = Player()
        slots = SaveSlots(p)
        slots.save("before boss")
        p.hit(90)
        eq(True, slots.load("before boss"))
        eq(100, p.hp())
        eq(False, slots.load("nope"))
    check("5. save slots by name", False, t5)

    def t6():
        p = Player()
        p.hit(30)
        p.level_up()
        eq("level 2, 70 hp", p.checkpoint().label())
    check("6. stretch: Save.label", True, t6)
    summary()


if __name__ == "__main__":
    run()
