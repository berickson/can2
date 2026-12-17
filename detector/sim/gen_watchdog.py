"""Run gen_cans.py for several seeds, restarting Isaac Sim when it hangs or crashes.

RTX occasionally hits a GPU page fault and hangs instead of exiting. This watches the
output folder and, if no new frame appears for --stall seconds, kills the container and
starts it again; gen_cans.py skips frames already written.

    python detector/sim/gen_watchdog.py --name train --seeds 1 2 3 4 --frames 2500
    python detector/sim/gen_watchdog.py --name val --seeds 101 --frames 500
    python detector/sim/gen_watchdog.py --name eval --seeds 201 --frames 1000 --extra=--eval
"""

import argparse
import os
import subprocess
import time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--seeds", type=int, nargs="+", required=True)
ap.add_argument("--frames", type=int, required=True)
ap.add_argument("--stall", type=int, default=150)
ap.add_argument("--startup", type=int, default=1200)
ap.add_argument("--extra", default="")
ap.add_argument("--max-restarts", type=int, default=6)
args = ap.parse_args()

here = Path(__file__).resolve().parent
data = Path(os.environ.get("CAN_DATA", Path.home() / "can_data"))

for seed in args.seeds:
    run = f"{args.name}_s{seed}"
    out = data / "sim" / run
    restarts = 0
    while restarts <= args.max_restarts:
        restarts += 1
        done = len(list((out / "labels").glob("*.json"))) if out.exists() else 0
        if done >= args.frames:
            break
        cname = f"cangen_{run}"
        subprocess.run(["docker", "rm", "-f", cname], capture_output=True)
        log = open(data / "sim" / f"{run}.log", "a")
        cmd = [str(here / "run_gen.sh"), "--out", f"/data/sim/{run}", "--frames", str(args.frames), "--seed", str(seed)]
        cmd += args.extra.split()
        env = dict(os.environ, DOCKER_NAME=cname)
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
        last, last_t, started = done, time.time(), False
        while p.poll() is None:
            time.sleep(10)
            n = len(list((out / "labels").glob("*.json"))) if out.exists() else 0
            if n != last:
                last, last_t, started = n, time.time(), True
            limit = args.stall if started else args.startup
            if time.time() - last_t > limit:
                print(f"[watchdog] {run}: stalled at {n}, restarting", flush=True)
                subprocess.run(["docker", "kill", cname], capture_output=True)
                p.wait()
        print(f"[watchdog] {run}: container exited at {last}/{args.frames}", flush=True)
    done = len(list((out / "labels").glob("*.json"))) if out.exists() else 0
    print(f"[watchdog] {run}: {'complete' if done >= args.frames else 'GAVE UP'} at {done}/{args.frames}", flush=True)
