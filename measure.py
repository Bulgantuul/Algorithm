import time
import json
import tracemalloc
import statistics
from api import dijkstra, bfs_fewest_steps, dfs_multiple_paths_iterative, n_nodes 

def measure_func(func, args=(), runs=5):
    times = []
    mem_peaks = []
    for _ in range(runs):
        tracemalloc.start()
        t0 = time.perf_counter()
        result = func(*args)
        t1 = time.perf_counter()
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        times.append(t1 - t0)
        mem_peaks.append(peak)
    return {
        "times": times,
        "time_mean": statistics.mean(times),
        "time_median": statistics.median(times),
        "mem_peak_bytes_mean": int(statistics.mean(mem_peaks)),
        "mem_peak_bytes_median": int(statistics.median(mem_peaks)),
        "sample_result_len": (len(result) if hasattr(result, "__len__") else 0)
    }

def run_all(start, end, runs=5):
    results = {}

    def run_dij(s, e):
        path, dist = dijkstra(s, e)
        return path, dist
    results['dijkstra'] = measure_func(lambda s=start, e=end: run_dij(s, e), runs=runs)

    results['bfs'] = measure_func(lambda s=start, e=end: bfs_fewest_steps(s, e), runs=runs)

    results['dfs'] = measure_func(lambda s=start, e=end: dfs_multiple_paths_iterative(s, e, max_paths=3, max_depth=100), runs=runs)

    results['meta'] = {
        "start": start,
        "end": end,
        "runs": runs,
        "n_nodes": n_nodes
    }
    return results

if __name__ == "__main__":
    start = 0
    end = 10
    runs = 5
    print(f"Measuring algorithms for start={start} end={end} (runs={runs})")
    res = run_all(start, end, runs=runs)
    with open("perf_results.json", "w") as f:
        json.dump(res, f, indent=2)

    import csv
    with open("perf_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["algorithm", "time_mean_s", "time_median_s", "mem_peak_bytes_mean", "mem_peak_bytes_median"])
        for alg in ["dijkstra", "bfs", "dfs"]:
            r = res[alg]
            w.writerow([alg, r["time_mean"], r["time_median"], r["mem_peak_bytes_mean"], r["mem_peak_bytes_median"]])
    print("Results saved to perf_results.json and perf_summary.csv")
    print("Summary:")
    for alg in ["dijkstra","bfs","dfs"]:
        print(alg, res[alg]["time_mean"], "s mean,", res[alg]["mem_peak_bytes_mean"], "bytes mean")
