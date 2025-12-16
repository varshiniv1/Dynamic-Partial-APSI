from src.dataset_adapter import load_dataset


def test_txt_dataset(tmp_path):
    p = tmp_path / "data.txt"
    p.write_text("Alice\nBob\nCharlie\n")

    data = load_dataset(p)
    assert data == {"alice", "bob", "charlie"}


def test_csv_dataset(tmp_path):
    p = tmp_path / "data.csv"
    p.write_text("id\n1\n2\n3\n")

    data = load_dataset(p, column="id")
    assert data == {"1", "2", "3"}


def test_json_dataset(tmp_path):
    p = tmp_path / "data.json"
    p.write_text('["X","Y","Z"]')

    data = load_dataset(p)
    assert data == {"x", "y", "z"}
