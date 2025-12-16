from src.aa import AuthorizationAuthority
from src.client import Client
from src.server import Server
from src.dataset_adapter import load_dataset


def main():
    aa = AuthorizationAuthority()

    print("Dataset mode:")
    print("1) Manual")
    print("2) Load from file")

    mode = input("> ").strip()

    if mode == "2":
        cpath = input("Client dataset path: ")
        spath = input("Server dataset path: ")
        col = input("Column (press Enter if not CSV): ").strip() or None
        client_data = load_dataset(cpath, column=col)
        server_data = load_dataset(spath, column=col)
    else:
        client_data = set(input("Client items (comma): ").split(","))
        server_data = set(input("Server items (comma): ").split(","))

    # Initialize
    client = Client(client_data)
    server = Server(aa.verify_key, server_data)

    # Initial PSI
    subset = client.choose_subset(None)
    commit = client.subset_commitment(subset)
    token = aa.issue_token(client.client_id, "read", client.epoch, commit, ttl=60)

    init = client.prepare_initial_request(token, subset)
    inter = server.initial_intersection(aa, init)
    print("Initial intersection size:", len(inter))

    while True:
        print("\n1) Add  2) Remove  3) Rotate epoch  4) Exit")
        ch = input("> ").strip()

        if ch == "4":
            break

        if ch == "3":
            client.rotate_epoch()
            subset = client.choose_subset(None)
            commit = client.subset_commitment(subset)
            token = aa.issue_token(client.client_id, "read", client.epoch, commit)
            init = client.prepare_initial_request(token, subset)
            inter = server.initial_intersection(aa, init)
            print("Epoch rotated. Intersection:", len(inter))
            continue

        # ----- FIX STARTS HERE -----
        raw = input("Element(s) (comma-separated): ").strip()
        elems = {x.strip() for x in raw.split(",") if x.strip()}

        if ch == "1":
            new_dataset = client.dataset | elems
        else:
            new_dataset = client.dataset - elems

        Δa, Δr = client.update_dataset(new_dataset)

        subset = client.choose_subset(None)
        commit = client.subset_commitment(subset)
        token = aa.issue_token(client.client_id, "read", client.epoch, commit)

        req = client.prepare_delta_request(token, Δa, Δr)
        inter = server.delta_update(aa, req)

        print("Updated intersection:", len(inter))


if __name__ == "__main__":
    main()
