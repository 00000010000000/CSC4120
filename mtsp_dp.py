import networkx as nx
from itertools import combinations

def mtsp_dp(G):
    """
    Solve the Traveling Salesman Problem (TSP) using dynamic programming.
    (Held-Karp Algorithm)

    Parameters:
        G (nx.Graph): A NetworkX graph representing the city. Complete graph with triangle inequality.

    Returns:
        list: A list of nodes representing the computed tour (e.g., [0, 1, 2, 0]).
    """
    
    # 1. Initialization
    n = G.number_of_nodes()
    
    # Handle edge case: only one node. If there is only one node, the tour is [0, 0]
    if n == 1:
        return [0, 0]

    # Precompute edge weights into a 2D array for performance
    dist = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(0)
            else:
                # Ensure an edge exists between i and j.
                row.append(G[i][j]['weight'])
        dist.append(row)

    # memo dictionary stores the DP table
    # Key: (mask, last_node), Value: min_cost
    # mask is an integer, the i-th bit is 1 if node i has been visited
    memo = {}
    
    # parent dictionary stores the previous node for backtracking
    # Key: (mask, last_node), Value: prev_node (the node visited before last_node)
    parent = {}

    # 2. Base case: subsets of size 2 (start node 0 + another node i)
    for i in range(1, n):
        mask = (1 << 0) | (1 << i)
        memo[(mask, i)] = dist[0][i]
        parent[(mask, i)] = 0

    # 3. DP iteration: subsets of size 3 to n
    for size in range(3, n + 1):
        for subset in combinations(range(1, n), size - 1):
            mask = 1 << 0
            for node in subset:
                mask |= (1 << node)
            
            for v in subset:
                prev_mask = mask & ~(1 << v)
                
                min_cost = float('inf')
                best_u = -1
                
                for u in subset:
                    if u == v: continue
                    
                    # Transition
                    if (prev_mask, u) in memo:
                        cost = memo[(prev_mask, u)] + dist[u][v]
                        
                        if cost < min_cost:
                            min_cost = cost
                            best_u = u
                
                if best_u != -1:
                    memo[(mask, v)] = min_cost
                    parent[(mask, v)] = best_u

    # 4. Compute the cost to return to start and find the optimal tour
    full_mask = (1 << n) - 1
    min_total_cost = float('inf')
    last_node = -1
    
    for v in range(1, n):
        if (full_mask, v) in memo:
            # Add distance from v back to 0
            cost = memo[(full_mask, v)] + dist[v][0]
            if cost < min_total_cost:
                min_total_cost = cost
                last_node = v

    if last_node == -1:
        return [0, 0]

    # 5. Reconstruct the tour (backtracking)
    tour = []
    curr_mask = full_mask
    curr_node = last_node
    
    # Backtrack from endpoint to start
    while curr_node != 0:
        tour.append(curr_node)
        prev = parent[(curr_mask, curr_node)]
        curr_mask = curr_mask & ~(1 << curr_node) # 从 mask 中移除当前节点
        curr_node = prev
        
    # Add the start node
    tour.append(0)
    # Reverse the list to get the correct order (0 -> ... -> last_node)
    tour.reverse()
    # Append 0 at the end to complete the tour
    tour.append(0)

    return tour