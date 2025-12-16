from src.aa import AuthorizationAuthority
from src.client import Client
from src.server import Server


def test_dynamic_partial_apsi_end_to_end():
    aa = AuthorizationAuthority()

    client_data = {"a", "b", "c"}
    server_data = {"b", "c", "d"}

    client = Client(client_data, "c1")
    server = Server(aa.verify_key, server_data)

    subset = {"b", "c"}
    commit = client.subset_commitment(subset)
    token = aa.issue_token("c1", "read", client.epoch, commit)

    init = client.prepare_initial_request(token, subset)
    inter = server.initial_intersection(aa, init)
    assert len(inter) == 2

    add, rem = client.update_dataset({"b", "c", "d"})
    subset = {"b", "c", "d"}
    commit = client.subset_commitment(subset)
    token = aa.issue_token("c1", "read", client.epoch, commit)

    req = client.prepare_delta_request(token, add, rem)
    inter2 = server.delta_update(aa, req)

    assert len(inter2) == 3
