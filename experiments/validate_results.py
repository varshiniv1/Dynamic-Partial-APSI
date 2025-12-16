import pandas as pd
import numpy as np

CSV_PATH = "results.csv"   # run this from experiments/ directory


def monotonic_non_decreasing(x):
    x = np.array(x, dtype=float)
    return np.all(np.diff(x) >= -1e-12)


def r2(y, yhat):
    y = np.array(y, dtype=float)
    yhat = np.array(yhat, dtype=float)
    ss_res = np.sum((y - yhat) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    return 1.0 - (ss_res / ss_tot if ss_tot > 0 else 0.0)


def linear_fit_r2(x, y):
    x = np.array(x, dtype=float)
    y = np.array(y, dtype=float)
    if len(x) < 2 or np.allclose(x, x[0]):
        return None, None
    a, b = np.polyfit(x, y, 1)  # y ≈ a*x + b
    yhat = a * x + b
    return (a, b), r2(y, yhat)


def main():
    df = pd.read_csv(CSV_PATH)

    required = {"n", "delta", "full_runtime_ms", "delta_runtime_ms"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in results.csv: {missing}")

    df = df.sort_values(["n", "delta"]).reset_index(drop=True)

    print("\n=== Basic summary ===")
    print("Rows:", len(df))
    print("n values:", sorted(df["n"].unique().tolist()))
    print("delta values:", sorted(df["delta"].unique().tolist()))

    # ---- 1) For fixed delta: Full runtime should increase with n ----
    print("\n=== Check A: Full PSI increases with n for each fixed Δ ===")
    for d in sorted(df["delta"].unique()):
        sub = df[df["delta"] == d].sort_values("n")
        ok = monotonic_non_decreasing(sub["full_runtime_ms"])
        print(f"Δ={d}: monotone(full_runtime vs n) = {ok} | points={len(sub)}")

        (fit, fit_r2) = linear_fit_r2(sub["n"], sub["full_runtime_ms"])
        if fit is not None:
            a, b = fit
            print(f"   Linear fit full_runtime ~ a*n+b: a={a:.6g}, R²={fit_r2:.4f}")

    # ---- 2) For fixed n: Delta runtime should increase with delta ----
    print("\n=== Check B: Delta PSI increases with Δ for each fixed n ===")
    for n in sorted(df["n"].unique()):
        sub = df[df["n"] == n].sort_values("delta")
        ok = monotonic_non_decreasing(sub["delta_runtime_ms"])
        print(f"n={n}: monotone(delta_runtime vs Δ) = {ok} | points={len(sub)}")

        (fit, fit_r2) = linear_fit_r2(sub["delta"], sub["delta_runtime_ms"])
        if fit is not None:
            a, b = fit
            print(f"   Linear fit delta_runtime ~ a*Δ+b: a={a:.6g}, R²={fit_r2:.4f}")

    # ---- 3) Speedup factor: Full / Delta ----
    print("\n=== Check C: Speedup (Full PSI / Delta PSI) ===")
    df["speedup"] = df["full_runtime_ms"] / df["delta_runtime_ms"]
    print("Speedup stats:")
    print(df["speedup"].describe(percentiles=[0.1, 0.5, 0.9]).to_string())

    # Show worst/best cases
    worst = df.sort_values("speedup").head(3)[["n", "delta", "full_runtime_ms", "delta_runtime_ms", "speedup"]]
    best = df.sort_values("speedup", ascending=False).head(3)[["n", "delta", "full_runtime_ms", "delta_runtime_ms", "speedup"]]
    print("\nWorst 3 speedups:")
    print(worst.to_string(index=False))
    print("\nBest 3 speedups:")
    print(best.to_string(index=False))

    # ---- 4) Global scaling indicators (rough) ----
    # Full runtime vs n, delta runtime vs delta, across all points
    print("\n=== Check D: Global linear scaling indicators ===")
    (fit_full, r2_full) = linear_fit_r2(df["n"], df["full_runtime_ms"])
    if fit_full is not None:
        a, b = fit_full
        print(f"Global full_runtime ~ a*n+b: a={a:.6g}, R²={r2_full:.4f}")

    (fit_delta, r2_delta) = linear_fit_r2(df["delta"], df["delta_runtime_ms"])
    if fit_delta is not None:
        a, b = fit_delta
        print(f"Global delta_runtime ~ a*Δ+b: a={a:.6g}, R²={r2_delta:.4f}")

    print("\n=== Interpretation guide ===")
    print("- If Check A is mostly True and R² is reasonably high: Full PSI grows with n (expected).")
    print("- If Check B is mostly True and R² is reasonably high: Delta PSI grows with Δ (expected).")
    print("- If median speedup > 1: Delta PSI is faster than Full PSI (expected).")


if __name__ == "__main__":
    main()
