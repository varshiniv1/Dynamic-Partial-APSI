import csv
import time
from src.aa import AuthorizationAuthority
from src.client import Client
from src.server import Server
from src.dataset_adapter import load_dataset


def get_sizes(base_client, base_server):
    MAX_N = min(len(base_client), len(base_server))
    return [50, 100, 200, MAX_N]


def bytes_of_set(s):
    return sum(len(x.encode("utf-8")) for x in s)


def run():
    base_client = list(load_dataset(
        "datasets/movielens/client.csv",
        column="userId"
    ))
    base_server = list(load_dataset(
        "datasets/movielens/server.csv",
        column="userId"
    ))

    SIZES = get_sizes(base_client, base_server)
    aa = AuthorizationAuthority()

    with open("experiments/results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "n",
            "delta",
            "full_runtime_ms",
            "delta_runtime_ms",
            "full_bandwidth_bytes",
            "delta_bandwidth_bytes"
        ])

        for n in SIZES:
            if n > len(base_client) or n > len(base_server):
                continue

            client_set = set(base_client[:n])
            server_set = set(base_server[:n])

            for rate in [0.01, 0.05]:
                delta = max(1, int(n * rate))

                # ---------- FULL PSI ----------
                client = Client(client_set, "bench")
                server = Server(aa.verify_key, server_set)

                subset = client.choose_subset(None)
                commit = client.subset_commitment(subset)
                token = aa.issue_token("bench", "read", client.epoch, commit)

                init = client.prepare_initial_request(token, subset)

                t0 = time.perf_counter()
                server.initial_intersection(aa, init)
                t1 = time.perf_counter()
                full_time = (t1 - t0) * 1000

                full_bandwidth = bytes_of_set(init["hashed_set"])

                # ---------- DELTA PSI ----------
                new_items = set(base_client[n:n + delta])
                add, rem = client.update_dataset(client_set | new_items)

                commit = client.subset_commitment(client.dataset)
                token = aa.issue_token("bench", "read", client.epoch, commit)

                req = client.prepare_delta_request(token, add, rem)

                t0 = time.perf_counter()
                server.delta_update(aa, req)
                t1 = time.perf_counter()
                delta_time = (t1 - t0) * 1000

                # ✅ FIXED KEY NAMES (Unicode Δ)
                delta_bandwidth = (
                    bytes_of_set(req["Δ_add"]) +
                    bytes_of_set(req["Δ_remove"])
                )

                writer.writerow([
                    n,
                    delta,
                    full_time,
                    delta_time,
                    full_bandwidth,
                    delta_bandwidth
                ])

    print("Benchmark complete: experiments/results.csv")


if __name__ == "__main__":
    run()
