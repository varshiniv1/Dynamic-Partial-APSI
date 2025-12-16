import pandas as pd
import matplotlib.pyplot as plt

# Load benchmark results
df = pd.read_csv("experiments/results.csv")


# Sort for clean plotting
df = df.sort_values(by=["n", "delta"])


# Plot 1: Runtime vs Dataset Size

plt.figure(figsize=(8, 5))

for delta in sorted(df["delta"].unique()):
    subset = df[df["delta"] == delta]
    plt.plot(
        subset["n"],
        subset["full_runtime_ms"],
        marker="o",
        label=f"Full PSI (Δ={delta})"
    )
    plt.plot(
        subset["n"],
        subset["delta_runtime_ms"],
        marker="o",
        linestyle="--",
        label=f"Delta PSI (Δ={delta})"
    )

plt.xlabel("Dataset Size (n)")
plt.ylabel("Runtime (ms)")
plt.title("Full Re-computation vs Delta-Based Dynamic PSI")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("runtime_vs_dataset_size.png", dpi=300)
plt.close()

# ---------------------------
# Plot 2: Runtime vs Update Size
# ---------------------------
plt.figure(figsize=(8, 5))

for n in sorted(df["n"].unique()):
    subset = df[df["n"] == n]
    plt.plot(
        subset["delta"],
        subset["full_runtime_ms"],
        marker="o",
        label=f"Full PSI (n={n})"
    )
    plt.plot(
        subset["delta"],
        subset["delta_runtime_ms"],
        marker="o",
        linestyle="--",
        label=f"Delta PSI (n={n})"
    )

plt.xlabel("Update Size (Δ)")
plt.ylabel("Runtime (ms)")
plt.title("Effect of Update Size on Dynamic PSI")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("runtime_vs_delta_size.png", dpi=300)
plt.close()

print("Plots generated:")
print(" - runtime_vs_dataset_size.png")
print(" - runtime_vs_delta_size.png")
