import pytest
from src.aa import AuthorizationAuthority
from src.client import Client
from src.server import Server


def test_subset_authorization():
    aa = AuthorizationAuthority()
    client = Client({"a", "b", "c"}, "c1")
    server = Server(aa.verify_key, {"b", "c"})

    subset = {"b"}
    commit = client.subset_commitment(subset)
    token = aa.issue_token("c1", "read", client.epoch, commit)

    init = client.prepare_initial_request(token, subset)
    inter = server.initial_intersection(aa, init)

    assert len(inter) == 1


def test_version_mismatch():
    aa = AuthorizationAuthority()
    client = Client({"a", "b"}, "c1")
    server = Server(aa.verify_key, {"b"})

    subset = {"a", "b"}
    commit = client.subset_commitment(subset)
    token = aa.issue_token("c1", "read", client.epoch, commit)

    init = client.prepare_initial_request(token, subset)
    server.initial_intersection(aa, init)

    with pytest.raises(ValueError):
        server.delta_update(aa, {
            "token": token,
            "client_id": "c1",
            "epoch": client.epoch,
            "version": 99,
            "Δ_add": set(),
            "Δ_remove": set()
        })
