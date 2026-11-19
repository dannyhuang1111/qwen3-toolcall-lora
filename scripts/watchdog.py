"""Run a command under hardware guards for a 16GB Apple Silicon laptop.

Guards (checked every few seconds):
  * refuse to start on battery
  * kill if available RAM drops below --min-avail-gb
  * kill if swap grows more than --max-swap-growth-gb since launch
  * kill if the process tree RSS exceeds --max-rss-gb
  * pause (SIGSTOP) when macOS reports CPU speed limiting, resume after cooldown

Every sample is appended to a CSV so peak memory can be reported in results.

Usage:
  python scripts/watchdog.py --log results/run.csv -- mlx_lm.lora ...
"""

import argparse
import csv
import os
import re
import signal
import subprocess
import sys
import time

import psutil

GB = 1024**3


def swap_used_gb():
    out = subprocess.run(["sysctl", "vm.swapusage"], capture_output=True, text=True).stdout
    m = re.search(r"used = ([\d.]+)M", out)
    return float(m.group(1)) / 1024 if m else 0.0


def cpu_speed_limit():
    out = subprocess.run(["pmset", "-g", "therm"], capture_output=True, text=True).stdout
    m = re.search(r"CPU_Speed_Limit\s*=\s*(\d+)", out)
    return int(m.group(1)) if m else 100


def on_ac_power():
    out = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
    return "AC Power" in out


def tree_rss_gb(proc):
    try:
        procs = [proc] + proc.children(recursive=True)
        return sum(p.memory_info().rss for p in procs if p.is_running()) / GB
    except psutil.Error:
        return 0.0


def kill_tree(proc, reason):
    print(f"\n[watchdog] STOP: {reason}", file=sys.stderr, flush=True)
    try:
        for p in proc.children(recursive=True) + [proc]:
            p.send_signal(signal.SIGCONT)
            p.terminate()
        proc.wait(timeout=20)
    except psutil.Error:
        pass
    except psutil.TimeoutExpired:
        for p in proc.children(recursive=True) + [proc]:
            p.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-avail-gb", type=float, default=1.5)
    ap.add_argument("--max-swap-growth-gb", type=float, default=2.0)
    ap.add_argument("--max-rss-gb", type=float, default=12.0)
    ap.add_argument("--min-start-avail-gb", type=float, default=7.0)
    ap.add_argument("--throttle-limit", type=int, default=80)
    ap.add_argument("--cooldown-s", type=int, default=90)
    ap.add_argument("--interval-s", type=float, default=3.0)
    ap.add_argument("--log", required=True)
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd

    if not on_ac_power():
        sys.exit("[watchdog] refuse: not on AC power")
    avail = psutil.virtual_memory().available / GB
    if avail < a.min_start_avail_gb:
        sys.exit(f"[watchdog] refuse: only {avail:.1f} GB available, need {a.min_start_avail_gb}")

    swap0 = swap_used_gb()
    os.makedirs(os.path.dirname(a.log) or ".", exist_ok=True)
    f = open(a.log, "w", newline="")
    w = csv.writer(f)
    w.writerow(["t", "avail_gb", "rss_gb", "swap_growth_gb", "cpu_speed_limit", "paused"])

    popen = subprocess.Popen(cmd)
    proc = psutil.Process(popen.pid)
    t0 = time.time()
    peak_rss, min_avail, paused_s, status = 0.0, avail, 0.0, "ok"
    try:
        while popen.poll() is None:
            time.sleep(a.interval_s)
            avail = psutil.virtual_memory().available / GB
            rss = tree_rss_gb(proc)
            dswap = swap_used_gb() - swap0
            limit = cpu_speed_limit()
            peak_rss, min_avail = max(peak_rss, rss), min(min_avail, avail)
            w.writerow([round(time.time() - t0, 1), round(avail, 2), round(rss, 2),
                        round(dswap, 2), limit, 0])
            f.flush()
            if avail < a.min_avail_gb:
                status = f"available RAM {avail:.2f} GB < {a.min_avail_gb}"
            elif dswap > a.max_swap_growth_gb:
                status = f"swap grew {dswap:.2f} GB"
            elif rss > a.max_rss_gb:
                status = f"process RSS {rss:.2f} GB > {a.max_rss_gb}"
            if status != "ok":
                kill_tree(proc, status)
                break
            if limit < a.throttle_limit:
                print(f"\n[watchdog] CPU speed limit {limit}%, pausing {a.cooldown_s}s",
                      file=sys.stderr, flush=True)
                for p in [proc] + proc.children(recursive=True):
                    p.send_signal(signal.SIGSTOP)
                time.sleep(a.cooldown_s)
                paused_s += a.cooldown_s
                for p in [proc] + proc.children(recursive=True):
                    p.send_signal(signal.SIGCONT)
                w.writerow([round(time.time() - t0, 1), "", "", "", cpu_speed_limit(), 1])
    except KeyboardInterrupt:
        kill_tree(proc, "interrupted")
        status = "interrupted"
    f.close()
    rc = popen.wait()
    print(f"[watchdog] done status={status} rc={rc} wall={time.time()-t0:.0f}s "
          f"peak_rss={peak_rss:.2f}GB min_avail={min_avail:.2f}GB paused={paused_s:.0f}s",
          file=sys.stderr, flush=True)
    sys.exit(rc if status == "ok" else 99)


if __name__ == "__main__":
    main()
