"""python3 -m unittest: compares the store with a plain dictionary, and cuts the power at every possible moment."""
import os
import random
import shutil
import tempfile
import unittest
from unittest import mock

import kv


class PowerCut(Exception):
    pass


def play(store, seed, steps, state, confirmed=None):
    """Random puts and deletes on a store and on a dictionary. `confirmed` receives the state after every step that returned."""
    rng = random.Random(seed)
    for n in range(steps):
        key = f"k{rng.randrange(12)}"
        if rng.random() < 0.3:
            after = {k: v for k, v in state.items() if k != key}
            if confirmed is not None:
                confirmed[1:] = [after]
            store.delete(key)
        else:
            after = {**state, key: b"%d" % n * rng.randrange(1, 9)}
            if confirmed is not None:
                confirmed[1:] = [after]                              # it may survive although put() did not return
            store.put(key, after[key])
        state = after
        if confirmed is not None:
            confirmed[:] = [after]
    return state


class Folder(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        self.a = os.path.join(self.dir, "a")


class Behaviour(Folder):
    def test_like_a_dictionary(self):
        for seed in range(20):
            shutil.rmtree(self.a, ignore_errors=True)
            store = kv.Store(self.a, limit=7, merge_at=3, careful=False)
            want = play(store, seed, 200, {})
            for _ in range(2):                                       # once as it is, once after opening it again
                self.assertEqual(dict(store.scan()), want)
                self.assertEqual({k: store.get(k) for k in want}, want)
                self.assertIsNone(store.get("never"))
                self.assertEqual(list(store.scan("k1", "k3")), sorted((k, v) for k, v in want.items() if "k1" <= k < "k3"))
                store.close()
                store = kv.Store(self.a, limit=7, merge_at=3, careful=False)
            store.close()

    def test_many_keys(self):
        store = kv.Store(self.a, limit=500, careful=False)
        for n in range(3000):
            store.put(f"{n * 7919 % 3000:05}", b"x" * (n % 50))
        self.assertEqual([k for k, _ in store.scan()], [f"{n:05}" for n in range(3000)])
        self.assertEqual(sum(f"no{n}" in t.bloom for t in store.tables for n in range(1000)) < 60 * len(store.tables), True)
        store.close()


class Accidents(Folder):
    def test_log_cut_at_every_byte(self):
        store = kv.Store(self.a, careful=False)
        states = [{}]
        for n in range(6):
            store.put(f"k{n % 4}", b"v%d" % n)
            states.append(dict(store.scan()))
        store.close()
        log = open(os.path.join(self.a, "log"), "rb").read()
        seen = set()
        for size in range(len(log) + 1):
            with open(os.path.join(self.a, "log"), "wb") as f:
                f.write(log[:size])
            again = kv.Store(self.a)
            state = dict(again.scan())
            self.assertIn(state, states)
            seen.add(states.index(state))
            again.close()
        self.assertEqual(seen, set(range(7)))

    def test_power_cut_at_every_step(self):
        """Lets the power fail at the 1st, 2nd, 3rd ... contact with the disk. Whatever was not synchronised is lost, wholly or in part."""
        cuts = 0
        for at in range(1, 10_000):
            shutil.rmtree(self.dir)
            os.mkdir(self.dir)
            safe, count, rng, confirmed = {}, 0, random.Random(at), [{}]

            def contact(real, *args):
                nonlocal count
                count += 1
                if count == at:
                    raise PowerCut
                return real(*args)

            def sync(file):
                file.flush()
                contact(lambda: safe.update({file.name.removesuffix(".new"): os.path.getsize(file.name)}))

            replace, remove = os.replace, os.remove
            finished = False
            with mock.patch.object(kv, "sync", sync), mock.patch.object(kv.os, "replace", lambda *a: contact(replace, *a)), \
                    mock.patch.object(kv.os, "remove", lambda *a: contact(remove, *a)):
                try:
                    play(kv.Store(self.a, limit=4, merge_at=3), 5, 60, {}, confirmed)
                    finished = True
                except PowerCut:
                    cuts += 1
            b = os.path.join(self.dir, "b")
            shutil.copytree(self.a, b)
            for name in os.listdir(b):
                size, sure = os.path.getsize(os.path.join(b, name)), safe.get(os.path.join(self.a, name), 0)
                if size > sure:
                    os.truncate(os.path.join(b, name), rng.randint(sure, size))
            again = kv.Store(b)
            self.assertIn(dict(again.scan()), confirmed, f"power cut at contact {at}")
            again.close()
            if finished:
                break
        self.assertGreater(cuts, 80)
        print(f"{cuts} power cuts survived", end=" ")


if __name__ == "__main__":
    unittest.main()
