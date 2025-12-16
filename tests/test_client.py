from src.client import Client


def test_delta_update():
    c = Client({"a", "b", "c"})
    add, rem = c.update_dataset({"b", "c", "d"})

    assert add == {"d"}
    assert rem == {"a"}
    assert c.version == 2


def test_epoch_unlinkability():
    c = Client({"x"})
    h1 = c.hash_set({"x"})
    c.rotate_epoch()
    h2 = c.hash_set({"x"})

    assert h1 != h2
