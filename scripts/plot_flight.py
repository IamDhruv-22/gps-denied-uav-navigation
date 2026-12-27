#!/usr/bin/env python3
"""Plot a flight log CSV: top-down path, altitude, attitude, yaw.

Usage: python scripts/plot_flight.py [results/flight_xxx.csv]
If no file is given, the newest CSV in results/ is used.
"""

import csv
import glob
import os
import sys

import matplotlib
matplotlib.use("Agg")  # save to a file; no display needed
import matplotlib.pyplot as plt


def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    cols = {}
    for key in rows[0].keys():
        cols[key] = [float(r[key]) if r[key] != "" else float("nan") for r in rows]
    return cols


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        files = sorted(glob.glob("results/flight_*.csv"))
        if not files:
            sys.exit("No flight CSV found in results/")
        path = files[-1]

    d = load(path)
    t = d["t_s"]
    alt = [-x for x in d["d_m"]]  # NED down -> altitude up

    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    fig.suptitle(os.path.basename(path))

    ax[0][0].plot(d["e_m"], d["n_m"])
    ax[0][0].set_title("Top-down path")
    ax[0][0].set_xlabel("East (m)")
    ax[0][0].set_ylabel("North (m)")
    ax[0][0].set_aspect("equal", adjustable="datalim")
    ax[0][0].grid(True)

    ax[0][1].plot(t, alt)
    ax[0][1].set_title("Altitude")
    ax[0][1].set_xlabel("Time (s)")
    ax[0][1].set_ylabel("Altitude (m)")
    ax[0][1].grid(True)

    ax[1][0].plot(t, d["roll_deg"], label="roll")
    ax[1][0].plot(t, d["pitch_deg"], label="pitch")
    ax[1][0].set_title("Attitude")
    ax[1][0].set_xlabel("Time (s)")
    ax[1][0].set_ylabel("Degrees")
    ax[1][0].legend()
    ax[1][0].grid(True)

    ax[1][1].plot(t, d["yaw_deg"])
    ax[1][1].set_title("Yaw (heading)")
    ax[1][1].set_xlabel("Time (s)")
    ax[1][1].set_ylabel("Degrees")
    ax[1][1].grid(True)

    fig.tight_layout()
    out = path.replace(".csv", ".png")
    fig.savefig(out, dpi=120)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
