"""Core algorithms for Vaigai Parcel Service (standard library only)."""
import heapq


def binary_search(sorted_items, target):
    """Return the index of target in a sorted list (no repeats), or -1 if absent."""
    low, high = 0, len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid
        if sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def merge_sort(items, key=None):
    """Return a new list sorted ascending by key(item); stable, input unchanged."""
    if key is None:
        def key(x):
            return x
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # "<=" takes from the left on ties, which keeps the sort stable
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def find_duplicates(ids):
    """Return ids that appear more than once, each once, sorted A-Z."""
    seen = set()
    repeated = set()
    for item in ids:
        if item in seen:
            repeated.add(item)
        else:
            seen.add(item)
    return sorted(repeated)


def top_k_heaviest(parcels, k):
    """Return ids of the k heaviest parcels, heaviest first, ties by smaller id."""
    if k <= 0:
        return []
    ordered = sorted(parcels, key=lambda p: (-p[1], p[0]))
    return [parcel_id for parcel_id, _ in ordered[:k]]


def build_graph(rows):
    """Build a two-way graph {town: {neighbour: km}} from (a, b, km) rows."""
    graph = {}
    for town_a, town_b, km in rows:
        graph.setdefault(town_a, {})[town_b] = km
        graph.setdefault(town_b, {})[town_a] = km
    return graph


def shortest_route(graph, start, end):
    """Return (total_km, [towns]) using Dijkstra; (None, []) if no route."""
    for town in (start, end):
        if town not in graph:
            raise ValueError(f"Unknown town: {town}")
    if start == end:
        return (0, [start])
    best = {start: 0}
    previous = {}
    heap = [(0, start)]
    done = set()
    while heap:
        dist, town = heapq.heappop(heap)
        if town in done:
            continue
        done.add(town)
        if town == end:
            break
        for neighbour, km in graph[town].items():
            new_dist = dist + km
            if neighbour not in best or new_dist < best[neighbour]:
                best[neighbour] = new_dist
                previous[neighbour] = town
                heapq.heappush(heap, (new_dist, neighbour))
    if end not in done:
        return (None, [])
    path = [end]
    while path[-1] != start:
        path.append(previous[path[-1]])
    path.reverse()
    return (best[end], path)
