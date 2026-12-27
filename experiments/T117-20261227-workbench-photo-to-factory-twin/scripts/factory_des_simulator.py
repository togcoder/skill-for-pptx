#!/usr/bin/env python3
"""
5-Station Acoustic Transducer Factory Discrete-Event Simulator (SimPy) for T117,
plus Holdout H2 4-Station Packaging & Checkweigher Line with NG Rework Loop.

Guarantees exact integer material conservation at every timestamp:
    total_entered(t) == total_wip(t) + pass_out(t) + ng_out(t)
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional

import numpy as np
import simpy


STATION_NAMES = [
    "St1_Feeder_PreAlign",
    "St2_Magnet_Insert",
    "St3_Press_QC",
    "St4_Acoustic_Sweep",
    "St5_Laser_Pack",
]


def run_5station_factory_des(
    st3_cycle_s: float = 4.0,
    ng_rate: float = 0.05,
    n_parts: int = 240,
    seed: int = 42,
    inter_arrival_s: float = 4.3,
    record_events: bool = False,
) -> Dict:
    """
    Simulate N parts flowing through the 5-station acoustic speaker assembly line:
      St1: Automated Feeder & Vision Pre-Align (~3.0 s)
      St2: Magnet Pot & Baffle Insertion       (~3.2 s)
      St3: Pneumatic Press & Fixture Clamp     (st3_cycle_s, default 4.0 s; inspects PASS/NG)
           -> NG parts divert immediately to NG Reject Bin at Station 3 exit!
      St4: Acoustic Frequency Sweep Test       (~3.4 s, PASS parts only)
      St5: Laser Serialization & Pallet Pack   (~3.1 s, PASS parts only)
    """
    rng = np.random.default_rng(seed)
    env = simpy.Environment()

    resources = {name: simpy.Resource(env, capacity=1) for name in STATION_NAMES}
    busy_time = {name: 0.0 for name in STATION_NAMES}
    queue_len = {name: 0 for name in STATION_NAMES}
    in_service = {name: 0 for name in STATION_NAMES}

    # Exact integral tracking of Station 3 queue WIP over continuous time
    st3_q_integral = 0.0
    st3_q_last_t = 0.0
    st3_q_max = 0

    state = {
        "entered": 0,
        "wip": 0,
        "pass_out": 0,
        "ng_out": 0,
    }
    conservation_trace: List[Dict] = []
    part_events: List[Dict] = []
    part_lead_times: List[float] = []

    def update_st3_queue_integral(now: float) -> None:
        nonlocal st3_q_integral, st3_q_last_t, st3_q_max
        dt = now - st3_q_last_t
        if dt > 0.0:
            st3_q_integral += queue_len["St3_Press_QC"] * dt
            st3_q_last_t = now
        if queue_len["St3_Press_QC"] > st3_q_max:
            st3_q_max = queue_len["St3_Press_QC"]

    def snapshot(tag: str) -> None:
        conservation_trace.append({
            "t": round(float(env.now), 3),
            "tag": tag,
            "entered": int(state["entered"]),
            "wip": int(state["wip"]),
            "pass_out": int(state["pass_out"]),
            "ng_out": int(state["ng_out"]),
            "st3_q": int(queue_len["St3_Press_QC"]),
        })

    def sample_cycle(mean_s: float, rel_cv: float = 0.06) -> float:
        # Bounded lognormal/normal cycle perturbation around physical machine cycle time
        val = float(rng.normal(mean_s, mean_s * rel_cv))
        return max(mean_s * 0.78, min(mean_s * 1.25, val))

    def process_station(part_id: int, st_name: str, mean_s: float) -> simpy.events.Event:
        if st_name == "St3_Press_QC":
            update_st3_queue_integral(env.now)
        queue_len[st_name] += 1
        if st_name == "St3_Press_QC":
            update_st3_queue_integral(env.now)
        t_arr = env.now
        with resources[st_name].request() as req:
            yield req
            if st_name == "St3_Press_QC":
                update_st3_queue_integral(env.now)
            queue_len[st_name] -= 1
            in_service[st_name] += 1
            t_start = env.now
            dur = sample_cycle(mean_s)
            yield env.timeout(dur)
            t_end = env.now
            busy_time[st_name] += (t_end - t_start)
            in_service[st_name] -= 1
            if record_events:
                part_events.append({
                    "part_id": part_id,
                    "station": st_name,
                    "t_arrive": round(t_arr, 3),
                    "t_start": round(t_start, 3),
                    "t_end": round(t_end, 3),
                })

    def part_flow(part_id: int):
        t0 = env.now
        state["entered"] += 1
        state["wip"] += 1
        snapshot("enter")

        # St1 -> St2 -> St3
        yield env.process(process_station(part_id, "St1_Feeder_PreAlign", 3.0))
        yield env.process(process_station(part_id, "St2_Magnet_Insert", 3.2))
        yield env.process(process_station(part_id, "St3_Press_QC", float(st3_cycle_s)))

        # Quality gate at Station 3 Press & Fixture QC
        is_ng = bool(rng.random() < float(ng_rate))
        if is_ng:
            state["wip"] -= 1
            state["ng_out"] += 1
            part_lead_times.append(float(env.now - t0))
            snapshot("ng_exit")
            if record_events:
                part_events.append({"part_id": part_id, "station": "NG_Bin", "t_arrive": round(env.now, 3), "t_start": round(env.now, 3), "t_end": round(env.now, 3)})
            return

        # PASS path: St4 -> St5
        yield env.process(process_station(part_id, "St4_Acoustic_Sweep", 3.4))
        yield env.process(process_station(part_id, "St5_Laser_Pack", 3.1))

        state["wip"] -= 1
        state["pass_out"] += 1
        part_lead_times.append(float(env.now - t0))
        snapshot("pass_exit")

    def source_generator():
        for i in range(int(n_parts)):
            env.process(part_flow(i + 1))
            dt = float(rng.normal(inter_arrival_s, inter_arrival_s * 0.05))
            dt = max(inter_arrival_s * 0.80, min(inter_arrival_s * 1.20, dt))
            yield env.timeout(dt)

    env.process(source_generator())
    env.run()
    sim_end = max(1e-6, float(env.now))
    update_st3_queue_integral(sim_end)

    total_out = state["pass_out"] + state["ng_out"]
    st3_avg_q = st3_q_integral / sim_end
    util_pct = {st: round(100.0 * busy_time[st] / sim_end, 3) for st in STATION_NAMES}
    bottleneck_st = max(util_pct.items(), key=lambda kv: kv[1])[0]

    # Sample compact 60-point KPI time series for viewer & charts
    step_idx = np.linspace(0, max(0, len(conservation_trace) - 1), min(80, len(conservation_trace)), dtype=int)
    compact_series = [conservation_trace[int(i)] for i in step_idx]

    return {
        "regime_params": {
            "st3_cycle_s": float(st3_cycle_s),
            "ng_rate": float(ng_rate),
            "n_parts": int(n_parts),
            "inter_arrival_s": float(inter_arrival_s),
            "seed": int(seed),
        },
        "sim_duration_s": round(sim_end, 3),
        "total_entered": int(state["entered"]),
        "final_wip": int(state["wip"]),
        "pass_count": int(state["pass_out"]),
        "ng_count": int(state["ng_out"]),
        "throughput_ppm": round(60.0 * total_out / sim_end, 4),
        "pass_throughput_ppm": round(60.0 * state["pass_out"] / sim_end, 4),
        "ng_rate_observed_pct": round(100.0 * state["ng_out"] / max(1, total_out), 3),
        "mean_lead_time_s": round(float(np.mean(part_lead_times)), 3),
        "p95_lead_time_s": round(float(np.percentile(part_lead_times, 95)), 3),
        "st3_avg_queue_wip": round(float(st3_avg_q), 4),
        "st3_max_queue_wip": int(st3_q_max),
        "station_utilization_pct": util_pct,
        "bottleneck_station": bottleneck_st,
        "conservation_trace": conservation_trace,
        "compact_series": compact_series,
        "part_events": part_events if record_events else [],
    }


def run_h2_packaging_rework_des(
    checkweigher_cycle_s: float = 3.5,
    reject_rate: float = 0.14,
    rework_success_rate: float = 0.85,
    max_rework: int = 2,
    n_parts: int = 240,
    seed: int = 77,
    inter_arrival_s: float = 4.0,
) -> Dict:
    """
    Holdout H2: Unseen 4-Station Packaging & Checkweigher Line with NG Rework Loop:
      Pkg1_Cartoner (3.1 s) -> Pkg2_Filler_Seal (3.3 s) -> Pkg3_Checkweigher (checkweigher_cycle_s)
      If out-of-spec weight (prob=reject_rate):
        - If rework_count < max_rework: route to PkgR_Rework_Bench (5.2 s) and loop back into Pkg3_Checkweigher!
        - Else: scrap to NG bin!
      Else: proceed to Pkg4_Case_Palletizer (3.0 s) -> PASS out!
    Exact conservation: entered == wip + pass_out + scrap_out at every single timestamp!
    """
    rng = np.random.default_rng(seed)
    env = simpy.Environment()

    st_names = ["Pkg1_Cartoner", "Pkg2_Filler_Seal", "Pkg3_Checkweigher", "PkgR_Rework_Bench", "Pkg4_Case_Palletizer"]
    res = {s: simpy.Resource(env, capacity=1) for s in st_names}
    busy = {s: 0.0 for s in st_names}
    qlen = {s: 0 for s in st_names}
    cw_q_int = 0.0
    cw_q_last = 0.0

    state = {"entered": 0, "wip": 0, "pass_out": 0, "scrap_out": 0, "rework_loops": 0}
    trace: List[Dict] = []
    lead_times: List[float] = []

    def upd_cw(now: float) -> None:
        nonlocal cw_q_int, cw_q_last
        dt = now - cw_q_last
        if dt > 0.0:
            cw_q_int += qlen["Pkg3_Checkweigher"] * dt
            cw_q_last = now

    def snap(tag: str) -> None:
        trace.append({
            "t": round(float(env.now), 3),
            "tag": tag,
            "entered": state["entered"],
            "wip": state["wip"],
            "pass_out": state["pass_out"],
            "scrap_out": state["scrap_out"],
            "cw_q": qlen["Pkg3_Checkweigher"],
        })

    def svc(st: str, mean_s: float):
        if st == "Pkg3_Checkweigher":
            upd_cw(env.now)
        qlen[st] += 1
        if st == "Pkg3_Checkweigher":
            upd_cw(env.now)
        with res[st].request() as req:
            yield req
            if st == "Pkg3_Checkweigher":
                upd_cw(env.now)
            qlen[st] -= 1
            t0 = env.now
            dur = max(mean_s * 0.8, min(mean_s * 1.25, float(rng.normal(mean_s, mean_s * 0.06))))
            yield env.timeout(dur)
            busy[st] += env.now - t0

    def flow(pid: int):
        t0 = env.now
        state["entered"] += 1
        state["wip"] += 1
        snap("enter")
        yield env.process(svc("Pkg1_Cartoner", 3.1))
        yield env.process(svc("Pkg2_Filler_Seal", 3.3))

        reworks = 0
        passed_cw = False
        while True:
            yield env.process(svc("Pkg3_Checkweigher", float(checkweigher_cycle_s)))
            fail_prob = float(reject_rate) if reworks == 0 else (1.0 - float(rework_success_rate))
            if rng.random() >= fail_prob:
                passed_cw = True
                break
            if reworks < int(max_rework):
                reworks += 1
                state["rework_loops"] += 1
                snap("rework_loop")
                yield env.process(svc("PkgR_Rework_Bench", 5.2))
            else:
                break

        if not passed_cw:
            state["wip"] -= 1
            state["scrap_out"] += 1
            lead_times.append(float(env.now - t0))
            snap("scrap")
            return

        yield env.process(svc("Pkg4_Case_Palletizer", 3.0))
        state["wip"] -= 1
        state["pass_out"] += 1
        lead_times.append(float(env.now - t0))
        snap("pass")

    def gen():
        for i in range(int(n_parts)):
            env.process(flow(i + 1))
            yield env.timeout(max(inter_arrival_s * 0.8, float(rng.normal(inter_arrival_s, inter_arrival_s * 0.05))))

    env.process(gen())
    env.run()
    sim_end = max(1e-6, float(env.now))
    upd_cw(sim_end)

    max_err = max(abs(s["entered"] - (s["wip"] + s["pass_out"] + s["scrap_out"])) for s in trace)
    util = {s: round(100.0 * busy[s] / sim_end, 2) for s in st_names}
    return {
        "sim_duration_s": round(sim_end, 3),
        "total_entered": state["entered"],
        "final_wip": state["wip"],
        "pass_count": state["pass_out"],
        "scrap_count": state["scrap_out"],
        "rework_loops_total": state["rework_loops"],
        "max_conservation_error": int(max_err),
        "throughput_ppm": round(60.0 * (state["pass_out"] + state["scrap_out"]) / sim_end, 4),
        "pass_throughput_ppm": round(60.0 * state["pass_out"] / sim_end, 4),
        "cw_avg_queue_wip": round(cw_q_int / sim_end, 4),
        "mean_lead_time_s": round(float(np.mean(lead_times)), 3),
        "station_utilization_pct": util,
        "trace_samples": len(trace),
    }


if __name__ == "__main__":
    import json
    from immutable_3d_twin_evaluator import evaluate_gate4_factory_des
    g4 = evaluate_gate4_factory_des(run_5station_factory_des)
    print("GATE 4 AUDIT:", json.dumps(g4, indent=2))
    h2_nom = run_h2_packaging_rework_des(checkweigher_cycle_s=3.5, reject_rate=0.14)
    h2_shk = run_h2_packaging_rework_des(checkweigher_cycle_s=3.5, reject_rate=0.38)
    print("H2 NOMINAL:", json.dumps(h2_nom, indent=2))
    print("H2 REJECT SHOCK:", json.dumps(h2_shk, indent=2))
