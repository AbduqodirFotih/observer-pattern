# MM3 · Memento · easy: pay all the bills, or none (Python)
# Run: python3 mm3_wallet.py        (Python 3.8 or newer, nothing to install)
# Edit only the YOUR CODE parts. Run again until every line says PASS.

# ======================= GIVEN: do NOT edit =============================
class WalletState:
    """The memento: a copy of a wallet's state. Nobody can change it."""

    def __init__(self, balance, paid):
        object.__setattr__(self, "balance", balance)
        object.__setattr__(self, "paid", paid)

    def __setattr__(self, name, value):
        raise AttributeError("a wallet state can't be changed")


# ======================= TODAY'S CODE (works, but look at it) ===========
# Pays the bills one by one. When one fails, the ones before it stay paid:
# half the bills are paid, and that money is gone.
def pay_all_legacy(wallet, bills):
    for name, amount in bills:
        if not wallet.pay(name, amount):
            return False
    return True


# ======================= YOUR CODE ======================================
class Wallet:
    """A bill is (name, amount), for example ("internet", 120000)."""

    def __init__(self, balance):
        self._balance = balance
        self._paid = []

    def pay(self, name, amount):
        """given: pay one bill. False, and nothing changes, when there isn't enough money."""
        if amount > self._balance:
            return False
        self._balance -= amount
        self._paid.append(name)
        return True

    def balance(self):  # given
        return self._balance

    def paid(self):  # given
        return list(self._paid)

    def snapshot(self):
        """A WalletState with the balance and a COPY of the paid list."""
        # TODO 1: return WalletState(self._balance, list(self._paid)).
        return WalletState(self._balance, list(self._paid))

    def restore(self, state):
        """Go back to the state. Copy the list again."""
        # TODO 2: put the balance back, and a COPY of state.paid into self._paid.
        self._balance = state.balance
        self._paid = list(state.paid)


def pay_all(wallet, bills):
    """All or nothing: take a snapshot first. If any bill fails, restore the
    snapshot and return False. If every bill is paid, return True."""
    # TODO 3: before = wallet.snapshot(); then pay every (name, amount).
    # One fails? wallet.restore(before) and return False. All paid? True.
    before = wallet.snapshot()
    for name, amount in bills:
        if not wallet.pay(name, amount):
            wallet.restore(before)
            return False
    return True


def transaction(wallet, action):
    """STRETCH: run any action(wallet) all or nothing. If it raises an error,
    restore the snapshot and return False; otherwise return True."""
    # STRETCH: snapshot; try: action(wallet); return True
    # except Exception: restore the snapshot; return False.
    before = wallet.snapshot()
    try:
        action(wallet)
        return True
    except Exception:
        wallet.restore(before)
        return False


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


BILLS = [("internet", 120000), ("phone", 50000)]


def run():
    def t1():
        w = Wallet(500000)
        s = w.snapshot()
        w.pay("internet", 120000)
        w.restore(s)
        eq(500000, w.balance())
        eq([], w.paid())
    check("1. snapshot and restore", False, t1)

    def t2():
        w = Wallet(500000)
        w.pay("phone", 50000)
        s = w.snapshot()
        w.pay("gas", 80000)
        w.restore(s)
        eq(["phone"], w.paid())
        eq(450000, w.balance())
    check("2. the paid list is copied", False, t2)

    def t3():
        w = Wallet(500000)
        eq(True, pay_all(w, BILLS))
        eq(330000, w.balance())
        eq(["internet", "phone"], w.paid())
    check("3. pay_all with enough money pays every bill", False, t3)

    def t4():
        old = Wallet(150000)
        eq(False, pay_all_legacy(old, BILLS))
        eq(30000, old.balance())
        w = Wallet(150000)
        eq(False, pay_all(w, BILLS))
        eq(150000, w.balance())
        eq([], w.paid())
    check("4. not enough money: nothing is paid (today: half is paid)", False, t4)

    def t5():
        w = Wallet(200000)
        w.pay("rent", 100000)
        eq(False, pay_all(w, [("internet", 50000), ("phone", 80000)]))
        eq(100000, w.balance())
        eq(["rent"], w.paid())
    check("5. a failed pay_all leaves earlier payments alone", False, t5)

    def t6():
        w = Wallet(100000)

        def power_cut(x):
            x.pay("taxi", 30000)
            raise RuntimeError("power cut")
        eq(False, transaction(w, power_cut))
        eq(100000, w.balance())
        eq(True, transaction(w, lambda x: x.pay("taxi", 30000)))
        eq(70000, w.balance())
    check("6. stretch: transaction", True, t6)
    summary()


if __name__ == "__main__":
    run()
