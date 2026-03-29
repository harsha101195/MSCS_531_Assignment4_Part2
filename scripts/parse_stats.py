#!/usr/bin/env python3
import sys

def parse_stats(path):
    stats = {}
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "Begin Simulation Statistics" in line or "End Simulation Statistics" in line:
                continue
            parts = line.split()
            if len(parts) >= 2:
                key, value = parts[0], parts[1]
                try:
                    stats[key] = float(value)
                except ValueError:
                    continue
    return stats

def first_present(stats, keys, default=0.0):
    for k in keys:
        if k in stats:
            return stats[k], k
    return default, None

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 parse_stats.py m5out/stats.txt")
        raise SystemExit(1)

    stats = parse_stats(sys.argv[1])

    insts, inst_key = first_present(stats, [
        "simInsts",
        "system.cpu.committedInsts",
        "system.cpu.numInsts",
        "system.cpu.commitStats0.numInsts",
    ])
    cycles, cycle_key = first_present(stats, [
        "system.cpu.numCycles",
        "numCycles",
        "simTicks",  # fallback if no explicit cycle counter is present
    ])

    if insts == 0 or cycles == 0:
        print("Could not find enough statistics to compute IPC/CPI.")
        print(f"Detected instruction key: {inst_key}")
        print(f"Detected cycle key: {cycle_key}")
        raise SystemExit(2)

    ipc = insts / cycles
    cpi = cycles / insts

    print("=== Parsed gem5 statistics ===")
    print(f"instructions = {insts:.0f} ({inst_key})")
    print(f"cycles       = {cycles:.0f} ({cycle_key})")
    print(f"IPC          = {ipc:.6f}")
    print(f"CPI          = {cpi:.6f}")
    print()
    print("Interpretation:")
    print("- Throughput  -> IPC")
    print("- Avg latency -> CPI (cycles per instruction, workload-level average)")

if __name__ == "__main__":
    main()
