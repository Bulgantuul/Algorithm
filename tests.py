from api import dijkstra, bfs_fewest_steps, dfs_multiple_paths_iterative

start = 0
end = 10

print(f"Testing with start={start}, end={end}")

path_dij, dist_dij = dijkstra(start, end)
print("Dijkstra path length:", len(path_dij), "distance:", dist_dij)

path_bfs = bfs_fewest_steps(start, end)
print("BFS path length:", len(path_bfs))

paths_dfs = dfs_multiple_paths_iterative(start, end, max_paths=3, max_depth=100)
print("DFS returned", len(paths_dfs), "paths")
if paths_dfs:
    for i,p in enumerate(paths_dfs):
        print(f"DFS path {i+1} length {len(p)}:", p[:10], "...")


assert path_dij[0] == start and path_dij[-1] == end, "Dijkstra wrong endpoints"
assert path_bfs[0] == start and path_bfs[-1] == end, "BFS wrong endpoints"
if paths_dfs:
    assert all(p[0]==start and p[-1]==end for p in paths_dfs), "DFS wrong endpoints"

print("All algorithms returned valid paths.")
