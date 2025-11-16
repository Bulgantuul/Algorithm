from flask import Flask, request, jsonify, render_template
import json
import heapq
from collections import deque
import random
import traceback
import time

app = Flask(__name__)

try:
    with open("nodes.json") as f:
        nodes = json.load(f)

    with open("edges_indexed.json") as f:
        edges = json.load(f)

    if isinstance(nodes, list):
        node_coords = {i: v for i, v in enumerate(nodes)}
    elif isinstance(nodes, dict):
        node_coords = {int(k): v for k, v in nodes.items()}
    else:
        raise TypeError("nodes.json must contain a List or a Dictionary.")

    n_nodes = len(node_coords)

    if n_nodes == 0 or not edges:
        raise ValueError("nodes.json or edges_indexed.json is empty or invalid.")

except Exception as e:
    print(f"FATAL ERROR график өгөгдлийг ачаалж байна: {e}")
    raise SystemExit("Өгөгдлийг ачаалж чадсангүй. Зөв форматтай эсэхийг nodes.json болон edges_indexed.json шалгана уу.")

graph = {i: [] for i in range(n_nodes)}
for u, v, w in edges:
    u = int(u)
    v = int(v)
    w = float(w) if isinstance(w, (int, float, str)) else 1.0
    
    if u in graph and v in graph:
        graph[u].append((v, w))
        graph[v].append((u, w))

def get_path_coordinates(path_nodes):
    return [[node_coords[n][1], node_coords[n][0]] for n in path_nodes if n in node_coords]

def dijkstra(start, end):
    dist = [float('inf')] * n_nodes
    prev = [-1] * n_nodes
    dist[start] = 0.0
    pq = [(0.0, start)]

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        if u == end:
            break
        for v, w in graph[u]:
            nd = dist[u] + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))

    if dist[end] == float('inf'):
        return [], None

    path = []
    v = end
    while v != -1:
        path.append(v)
        v = prev[v]
    path.reverse()
    return path, dist[end]

def bfs_fewest_steps(start, end):
    prev = [-1] * n_nodes
    q = deque([start])
    visited = {start}

    while q:
        u = q.popleft()
        if u == end:
            break
        for v, _ in graph[u]:
            if v not in visited:
                visited.add(v)
                prev[v] = u
                q.append(v)
    
    path = []
    v = end
    if v not in visited and v != start:
        return []

    while v != -1:
        path.append(v)
        v = prev[v]
    path.reverse()
    return path

def dfs_multiple_paths_iterative(start, end, max_paths=3, max_depth=100, tries_factor=10):
    all_paths = []
    tries = 0
    while len(all_paths) < max_paths and tries < max_paths * tries_factor:
        stack = [(start, [start])]
        while stack and len(all_paths) < max_paths:
            u, path = stack.pop()
            if u == end:
                if path not in all_paths:
                    all_paths.append(path)
                continue
            if len(path) >= max_depth:
                continue
            neigh = [v for v, _ in graph[u] if v not in path]
            random.shuffle(neigh)
            for v in neigh:
                stack.append((v, path + [v]))
        tries += 1
    return all_paths

@app.route("/")
def index():
    start_node_id = list(node_coords.keys())[0]

    end_node_id = list(node_coords.keys())[min(10, n_nodes - 1)]

    initial_lat = node_coords[start_node_id][1]
    initial_lon = node_coords[start_node_id][0]

    return render_template(
        "index.html",
        initial_lat=initial_lat,
        initial_lon=initial_lon,
        start_id_default=start_node_id,
        end_id_default=end_node_id,
        node_count=n_nodes
    )


@app.route("/path", methods=["GET"])
def get_path():
    start_time = time.perf_counter()

    try:
        start = int(request.args.get("start"))
        end = int(request.args.get("end"))
    except Exception:
        return jsonify({"error": "start and end must be integers"}), 400

    if not (0 <= start < n_nodes and 0 <= end < n_nodes):
        return jsonify({"error": f"start/end out of range (0 to {n_nodes-1})"}), 400

    algo = request.args.get("algo", "dijkstra").lower()

    try:
        if algo == "dijkstra":
            path, dist = dijkstra(start, end)
            path_coords = get_path_coordinates(path) 
            end_time = time.perf_counter()
            exec_time = end_time - start_time
            
            return jsonify({
                "path": path,
                "coordinates": path_coords,
                "distance": dist,
                "exec_time": exec_time,
                "output": f"🔴 Dijkstra (Shortest Dist): {dist:.6f} | Time: {exec_time:.4f}s" if path else "No path found"
            }), 200

        elif algo == "bfs":
            path = bfs_fewest_steps(start, end)
            path_coords = get_path_coordinates(path)

            end_time = time.perf_counter()
            exec_time = end_time - start_time

            return jsonify({
                "path": path,
                "coordinates": path_coords,
                "steps": len(path)-1 if path else 0,
                "exec_time": exec_time,
                "output": f"🔵 BFS (Fewest Steps): {len(path)-1} | Time: {exec_time:.4f}s" if path else "No path found"
            }), 200

        elif algo == "dfs":
            paths = dfs_multiple_paths_iterative(start, end, max_paths=3, max_depth=100, tries_factor=10)
            all_paths_coords = [get_path_coordinates(p) for p in paths]

            end_time = time.perf_counter()
            exec_time = end_time - start_time
            
            return jsonify({
                "paths": paths,
                "coordinates": all_paths_coords,
                "count": len(paths),
                "exec_time": exec_time,
                "output": f"🟢 DFS found {len(paths)} paths (max 3). | Time: {exec_time:.4f}s" if paths else "No path found"
            }), 200

        else:
            return jsonify({"error": "Unknown algorithm"}), 400

    except Exception as e:
        tb = traceback.format_exc(limit=5)
        print("Exception in /path:", tb) 
        return jsonify({"error": "internal server error", "exception": str(e), "trace": tb}), 500

if __name__ == "__main__":
    app.run(debug=True)