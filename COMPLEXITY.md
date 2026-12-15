# Complexity of algorithms.py

n = number of items, V = towns, E = roads, k = how many heavy parcels are asked for.

| Function | Time | Space | Reason |
|---|---|---|---|
| binary_search | O(log n) | O(1) | Each step halves the part of the list still to search; only a few index variables are kept. |
| merge_sort | O(n log n) | O(n) | The list is halved log n times and every level merges n items; the merged lists need extra memory. |
| find_duplicates | O(n log d) (about O(n)) | O(n) | One pass with a set gives O(n) look-ups; the final sort is only on the d repeated ids. The sets hold up to n ids. |
| top_k_heaviest | O(n log n) | O(n) | It sorts the whole list by weight and then takes the first k. |
| shortest_route | O((V + E) log V) | O(V + E) | Each road can push one entry on the heap (cost log V); the distance, previous and graph dicts hold every town and road. |
