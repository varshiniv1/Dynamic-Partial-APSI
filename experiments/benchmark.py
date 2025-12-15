import time
import csv
import random
import os
import matplotlib.pyplot as plt
import pandas as pd

from src.aa import AuthorizationAuthority
from src.client import Client
from src.server import Server


def measure_time(func, *args, **kwargs):
    start = time.perf_counter()
    result = func(*args, **kwargs)
    end = time.perf_counter()
    return (end - start) * 1000.0, result  # ms


def compute_bandwidth_full(hashed_set, salt):
    size = 0
    for h in hashed_set:
        size += len(h.encode("utf-8"))
    size += len(salt)
    return size


def compute_bandwidth_delta(delta_add, delta_remove, salt):
    size = 0
    for h in delta_add:
        size += len(h.encode("utf-8"))
    for h in delta_remove:
        size += len(h.encode("utf-8"))
    size += len(salt)
    return size


def run_benchmark():
    # Optional: set seed for reproducibility, or comment this out for different runs each time
    random.seed(42)

    results = []

    sizes = [10_000, 50_000, 100_000]
    change_rates = [0.05, 0.10]   # 5%, 10%
    num_updates = 5               # how many dynamic updates per scenario

    for n in sizes:
        print(f"\n=== DATASET SIZE: {n} elements ===")

        # Universe for sampling
        universe_max = 4 * n
        universe = list(range(universe_max))

        # Initial sets A and B (random, overlapping)
        A = set(random.sample(universe, n))
        B = set(random.sample(universe, n))

        for rate in change_rates:
            print(f"\n  -- Change rate: {int(rate * 100)}% --")
            k = max(1, int(n * rate))  # number of elements to change per update

            # Setup AA, client, server for DYNAMIC run
            aa = AuthorizationAuthority()
            token = aa.issue_token("client", "read", epoch=1, ttl=300)
            client = Client(list(A))

            # Hash server dataset using client's salt
            server_dataset_hashed = client.hash_set(B)
            server = Server(aa.verify_key, server_dataset_hashed)

            # Initial full intersection (both static + dynamic)
            init_req = client.prepare_initial_request(token)

            # Dynamic path: server.initial_intersection
            dyn_init_runtime, dyn_intersection = measure_time(
                server.initial_intersection,
                init_req["hashed_set"],
                init_req["salt"],
            )

            # Static path: full recompute from scratch (ground truth)
            static_init_runtime, static_init_intersection = measure_time(
                lambda: init_req["hashed_set"].intersection(server_dataset_hashed)
            )

            # Correctness check for initial step
            assert dyn_intersection == static_init_intersection

            full_bw_init = compute_bandwidth_full(init_req["hashed_set"], init_req["salt"])

            print(f"    Initial: full_runtime={static_init_runtime:.2f} ms, "
                  f"delta_runtime={dyn_init_runtime:.2f} ms, "
                  f"full_bw={full_bw_init} bytes")

            # For averages over updates
            sum_full_rt = static_init_runtime
            sum_delta_rt = dyn_init_runtime
            sum_full_bw = full_bw_init
            sum_delta_bw = 0  # no delta bandwidth on initial

            current_A = set(A)

            # Dynamic updates
            for upd in range(1, num_updates + 1):
                # Pick elements to remove and to add
                to_remove = set(random.sample(list(current_A), k))
                available = list(set(universe) - current_A)
                to_add = set(random.sample(available, k))

                new_A = (current_A - to_remove) + to_add if False else (current_A - to_remove) | to_add

                # Client update (computes Δ_add, Δ_remove and updates internal dataset)
                Δ_add_raw, Δ_remove_raw = client.update_dataset(list(new_A))
                current_A = new_A

                # Hash A_new for static full PSI
                hashed_A_new = client.hash_set(client.dataset)

                # STATIC: full recomputation from scratch
                full_rt, full_intersection = measure_time(
                    lambda: hashed_A_new.intersection(server_dataset_hashed)
                )

                # DYNAMIC: send only deltas
                delta_req = client.prepare_delta_request(token, Δ_add_raw, Δ_remove_raw)
                delta_rt, dyn_intersection = measure_time(
                    server.delta_update,
                    delta_req["Δ_add"],
                    delta_req["Δ_remove"],
                    delta_req["version"],
                )

                # Correctness: both intersections must match
                assert dyn_intersection == full_intersection

                full_bw = compute_bandwidth_full(hashed_A_new, delta_req["salt"])
                delta_bw = compute_bandwidth_delta(
                    delta_req["Δ_add"], delta_req["Δ_remove"], delta_req["salt"]
                )

                sum_full_rt += full_rt
                sum_delta_rt += delta_rt
                sum_full_bw += full_bw
                sum_delta_bw += delta_bw

                print(f"    Update {upd}: full_runtime={full_rt:.2f} ms, "
                      f"delta_runtime={delta_rt:.2f} ms, "
                      f"full_bw={full_bw} bytes, delta_bw={delta_bw} bytes")

            # Average over (num_updates + 1) steps
            steps = num_updates + 1
            avg_full_rt = sum_full_rt / steps
            avg_delta_rt = sum_delta_rt / steps
            avg_full_bw = sum_full_bw / steps
            avg_delta_bw = sum_delta_bw / steps  # initial step has 0 delta_bw

            results.append([
                n,
                rate,
                avg_full_rt,
                avg_delta_rt,
                avg_full_bw,
                avg_delta_bw,
            ])

    # Write CSV
    out_csv = "experiments/results.csv"
    with open(out_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "dataset_size",
            "change_rate",
            "avg_full_runtime_ms",
            "avg_delta_runtime_ms",
            "avg_full_bw_bytes",
            "avg_delta_bw_bytes",
        ])
        writer.writerows(results)

    print(f"\nSaved CSV => {out_csv}")
    return results


def generate_plots():
    df = pd.read_csv("experiments/results.csv")

    # Runtime plot
    plt.figure(figsize=(10, 6))
    for rate in sorted(df["change_rate"].unique()):
        sub = df[df["change_rate"] == rate]
        plt.plot(sub["dataset_size"], sub["avg_full_runtime_ms"],
                 marker="o", label=f"Full PSI ({int(rate*100)}% change)")
        plt.plot(sub["dataset_size"], sub["avg_delta_runtime_ms"],
                 marker="o", linestyle="--",
                 label=f"Delta PSI ({int(rate*100)}% change)")

    plt.xlabel("Dataset Size (n)")
    plt.ylabel("Average Runtime (ms)")
    plt.title("Full PSI vs. Delta PSI (Average Runtime)")
    plt.legend()
    plt.grid(True)
    plt.savefig("experiments/plot_runtime.png")
    plt.close()
    print("Saved plot => experiments/plot_runtime.png")

    # Bandwidth plot
    plt.figure(figsize=(10, 6))
    for rate in sorted(df["change_rate"].unique()):
        sub = df[df["change_rate"] == rate]
        plt.plot(sub["dataset_size"], sub["avg_full_bw_bytes"],
                 marker="o", label=f"Full PSI ({int(rate*100)}% change)")
        plt.plot(sub["dataset_size"], sub["avg_delta_bw_bytes"],
                 marker="o", linestyle="--",
                 label=f"Delta PSI ({int(rate*100)}% change)")

    plt.xlabel("Dataset Size (n)")
    plt.ylabel("Average Bandwidth (bytes)")
    plt.title("Full PSI vs. Delta PSI (Average Bandwidth)")
    plt.legend()
    plt.grid(True)
    plt.savefig("experiments/plot_bandwidth.png")
    plt.close()
    print("Saved plot => experiments/plot_bandwidth.png")


if __name__ == "__main__":
    run_benchmark()
    generate_plots()
