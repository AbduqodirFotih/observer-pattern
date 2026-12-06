# MM1 · Memento · easy: undo in a text editor (Python)
# Run: python3 mm1_editor.py        (Python 3.8 or newer, nothing to install)
# Edit only the YOUR CODE parts. Run again until every line says PASS.

# ======================= GIVEN: do NOT edit =============================
class Snapshot:
    """The memento: a snapshot of the editor at one moment. Nobody can change it."""

    def __init__(self, text, cursor):
        object.__setattr__(self, "text", text)
        object.__setattr__(self, "cursor", cursor)

    def __setattr__(self, name, value):
        raise AttributeError("a snapshot can't be changed")


# ======================= TODAY'S CODE (works, but look at it) ===========
# The history copies the editor's fields from outside, so the editor's
# fields must be public. The cursor was added later, and nobody updated the
# history: undo brings the text back, but not the cursor.
class LegacyEditor:
    def __init__(self):
        self.text = ""
        self.cursor = 0

    def type(self, words):
        self.text = self.text[:self.cursor] + words + self.text[self.cursor:]
        self.cursor += len(words)

    def move_to(self, position):
        self.cursor = position


class LegacyHistory:
    def __init__(self, editor):
        self.editor = editor
        self._saved = []

    def backup(self):
        self._saved.append(self.editor.text)

    def undo(self):
        if not self._saved:
            return False
        self.editor.text = self._saved.pop()
        return True


# ======================= YOUR CODE ======================================
class Editor:
    """The originator: its fields are private (by the underscore). Only the
    editor makes snapshots and only the editor reads them."""

    def __init__(self):
        self._text = ""
        self._cursor = 0

    def type(self, words):  # given: types at the cursor
        self._text = self._text[:self._cursor] + words + self._text[self._cursor:]
        self._cursor += len(words)

    def move_to(self, position):  # given
        self._cursor = position

    def text(self):  # given
        return self._text

    def cursor(self):  # given
        return self._cursor

    def save(self):
        """A snapshot of everything the editor needs to come back to this moment."""
        # TODO 1: return Snapshot(self._text, self._cursor).
        return Snapshot(self._text, self._cursor)

    def restore(self, snapshot):
        """Go back to the moment of the snapshot."""
        # TODO 2: copy the snapshot's text and cursor back into self._text and self._cursor.
        self._text = snapshot.text
        self._cursor = snapshot.cursor


class History:
    """The caretaker: it keeps snapshots, but never looks inside them."""

    def __init__(self, editor):
        self.editor = editor
        self._undo = []
        self._redo = []

    def backup(self):
        """given: call before every change. A new change also clears the redo list."""
        self._undo.append(self.editor.save())
        self._redo = []

    def undo(self):
        """Go back to the last backup. Returns False when there is nothing to undo."""
        # TODO 3: nothing in self._undo? return False.
        # Otherwise self.editor.restore(self._undo.pop()) and return True.
        if not self._undo:
            return False
        self._redo.append(self.editor.save())
        self.editor.restore(self._undo.pop())
        return True

    def redo(self):
        """STRETCH: undo the last undo. Returns False when there is nothing to redo.
        (In undo, before you restore, append self.editor.save() to self._redo.)"""
        # STRETCH: like undo, but from self._redo (and append the current state to self._undo).
        if not self._redo:
            return False
        self._undo.append(self.editor.save())
        self.editor.restore(self._redo.pop())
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
        e = Editor()
        e.type("hello")
        s = e.save()
        e.type(" world")
        e.restore(s)
        eq("hello", e.text())
        eq(5, e.cursor())
    check("1. save and restore bring the text back", False, t1)

    def t2():
        e = Editor()
        e.type("hello world")
        e.move_to(5)
        s = e.save()
        e.type(",")
        eq("hello, world", e.text())
        e.restore(s)
        eq("hello world", e.text())
        eq(5, e.cursor())
    check("2. the cursor comes back too", False, t2)

    def t3():
        e = Editor()
        e.type("a")
        s1 = e.save()
        e.type("b")
        s2 = e.save()
        e.restore(s1)
        eq("a", e.text())
        e.restore(s2)
        eq("ab", e.text())
        try:
            s1.text = "hacked"
            raise AssertionError("changing a snapshot should raise AttributeError")
        except AttributeError:
            pass
    check("3. snapshots are separate, and nobody can change one", False, t3)

    def t4():
        e = Editor()
        h = History(e)
        h.backup()
        e.type("a")
        h.backup()
        e.type("b")
        eq("ab", e.text())
        eq(True, h.undo())
        eq("a", e.text())
        eq(True, h.undo())
        eq("", e.text())
        eq(False, h.undo())
        eq("", e.text())
    check("4. undo goes back one step at a time", False, t4)

    def t5():
        le = LegacyEditor()
        lh = LegacyHistory(le)
        le.type("hello world")
        lh.backup()
        le.move_to(0)
        le.type(">> ")
        lh.undo()
        eq("hello world", le.text)
        eq(3, le.cursor)
        e = Editor()
        h = History(e)
        e.type("hello world")
        h.backup()
        e.move_to(0)
        e.type(">> ")
        h.undo()
        eq("hello world", e.text())
        eq(11, e.cursor())
    check("5. undo brings the cursor back (today's history loses it)", False, t5)

    def t6():
        e = Editor()
        h = History(e)
        h.backup()
        e.type("a")
        h.undo()
        eq("", e.text())
        eq(True, h.redo())
        eq("a", e.text())
        eq(False, h.redo())
    check("6. stretch: redo", True, t6)
    summary()


if __name__ == "__main__":
    run()
