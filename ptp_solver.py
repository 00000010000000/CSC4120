import networkx as nx
import random
import math
import time

def ptp_solver(G: nx.DiGraph, H: list, alpha: float):
    """
    Elite PTP Solver: ILS-inspired structure with Domain-Specific Operators.
    Targeting top 10% performance.
    """
    
    # 1. Efficient pre-computation
    dist_matrix = dict(nx.all_pairs_dijkstra_path_length(G, weight='weight'))
    path_matrix = dict(nx.all_pairs_dijkstra_path(G, weight='weight'))
    
    def get_dist(u, v):
        return dist_matrix[u][v]

    def get_path(u, v):
        return path_matrix[u][v]

    # Precompute valid pickup locations for each friend
    valid_pickups = {}
    for friend in H:
        neighbors = list(G.neighbors(friend))
        valid_set = set(neighbors)
        valid_set.add(friend)
        valid_pickups[friend] = valid_set

    # Precompute adjacency list for all nodes (used in Slide operator)
    adj_list = {node: list(G.neighbors(node)) for node in G.nodes()}

    # 2. Fast evaluation function
    def evaluate_tour(tour):
        if not tour: return float('inf'), False
        
        # Drive Cost
        drive_cost = 0
        for i in range(len(tour) - 1):
            drive_cost += get_dist(tour[i], tour[i+1])
        drive_cost *= alpha
        
        # Walk Cost (Greedy Assignment)
        walk_cost = 0
        feasible = True
        tour_set = set(tour)
        
        for friend in H:
            # Quickly find intersection: where friend can go vs where car passes
            options = valid_pickups[friend].intersection(tour_set)
            
            if options:
                # Find nearest pickup point
                min_w = float('inf')
                for node in options:
                    w = get_dist(friend, node)
                    if w < min_w: min_w = w
                walk_cost += min_w
            else:
                feasible = False
                # Penalty: distance to closest node in tour + extra penalty
                min_dist = float('inf')
                for node in tour:
                    d = get_dist(friend, node)
                    if d < min_dist: min_dist = d
                walk_cost += (min_dist * 2 + 1000) # dynamic penalty
        
        return drive_cost + walk_cost, feasible

    # 3. Initial solution generation (Smart Initialization)
    # Since alpha has a large influence, generate two extreme solutions and choose the better
    
    # Init A: Greedy TSP visiting all H
    tour_A = [0]
    unvisited = set(H)
    if 0 in unvisited: unvisited.remove(0)
    curr = 0
    while unvisited:
        nearest = min(unvisited, key=lambda x: get_dist(curr, x))
        tour_A.append(nearest)
        unvisited.remove(nearest)
        curr = nearest
    tour_A.append(0)
    
    # Init B: Only visit a central friend (simple, suitable for large alpha)
    # Choose friend with highest degree
    center_node = max(H, key=lambda x: G.degree[x])
    tour_B = [0, center_node, 0]

    cost_A, _ = evaluate_tour(tour_A)
    cost_B, _ = evaluate_tour(tour_B)
    
    current_tour = list(tour_A) if cost_A < cost_B else list(tour_B)
    current_cost, _ = evaluate_tour(current_tour)
    
    best_tour = list(current_tour)
    best_cost = current_cost

    # 4. Core optimization loop (Simulated Annealing + Structural Moves) 
    # Parameter tuning: slow cooling, more iterations
    T = 2000.0
    T_min = 0.01
    alpha_cooling = 0.997 # slow cooling to ensure thorough search
    
    start_time = time.time()
    time_limit = 28
    
    iter_count = 0
    
    while T > T_min and (time.time() - start_time) < time_limit:
        iter_count += 1
        new_tour = list(current_tour)
        
        # Dynamically adjust operator weights: high temperature -> big structural moves, low -> fine adjustments
        r = random.random()
        
        # --- Operator selection ---
        if r < 0.15: 
            # [Smart Slide] Move a stop to one of its neighbors
            if len(new_tour) > 2:
                idx = random.randint(1, len(new_tour)-2)
                old_node = new_tour[idx]
                nbs = adj_list[old_node]
                if nbs:
                    new_tour[idx] = random.choice(nbs)
                    
        elif r < 0.35:
            # [2-Opt] Remove tour crossings
            if len(new_tour) > 4:
                i, j = sorted(random.sample(range(1, len(new_tour)-1), 2))
                new_tour[i:j+1] = reversed(new_tour[i:j+1])
                
        elif r < 0.55:
            # [Insert] Try inserting a friend or neighbor
            candidates = list(H) 
            if candidates:
                node = random.choice(candidates)
                if node not in new_tour:
                    idx = random.randint(1, len(new_tour)-1)
                    new_tour.insert(idx, node)
                    
        elif r < 0.75:
            # [Delete] Remove redundant nodes
            if len(new_tour) > 3:
                idx = random.randint(1, len(new_tour)-2)
                new_tour.pop(idx)
                
        else:
            # [Swap] Swap the order of two nodes
            if len(new_tour) > 3:
                i, j = random.sample(range(1, len(new_tour)-1), 2)
                new_tour[i], new_tour[j] = new_tour[j], new_tour[i]

        # --- Evaluate ---
        new_cost, new_feasible = evaluate_tour(new_tour)
        
        # --- Acceptance logic ---
        delta = new_cost - current_cost
        if delta < 0 or random.random() < math.exp(-delta / T):
            current_tour = new_tour
            current_cost = new_cost
            
            if new_feasible and new_cost < best_cost:
                best_tour = list(new_tour)
                best_cost = new_cost
                # print(f"New Best: {best_cost:.2f} at iter {iter_count}") 

        # Cooling
        T *= alpha_cooling
        
        # [Restart/Kick] If stuck in local optimum for too long (low temperature), perform major shake
        if T < 10 and iter_count % 500 == 0:
             # Double Bridge Kick: randomly shuffle second half
             if len(current_tour) > 6:
                 cut = len(current_tour) // 2
                 part1 = current_tour[1:cut]
                 part2 = current_tour[cut:-1]
                 random.shuffle(part1)
                 random.shuffle(part2)
                 current_tour = [0] + part1 + part2 + [0]
                 current_cost, _ = evaluate_tour(current_tour)
                 T += 50 

    # 5. Final polishing
    # Greedily try to remove each node; if cost decreases, remove it
    polishing = True
    while polishing:
        polishing = False
        for i in range(1, len(best_tour)-1):
            test_tour = best_tour[:i] + best_tour[i+1:]
            c, f = evaluate_tour(test_tour)
            if f and c < best_cost - 1e-6:
                best_tour = test_tour
                best_cost = c
                polishing = True
                break

    # 6. Reconstruct physical path
    final_tour_physical = [best_tour[0]]
    for i in range(len(best_tour) - 1):
        u = best_tour[i]
        v = best_tour[i+1]
        final_tour_physical.extend(get_path(u, v)[1:])
        
    # 7. Build output
    pick_up_locs_dict = {}
    stops_set = set(best_tour)
    phys_set = set(final_tour_physical)

    for friend in H:
        # Find nearest feasible pickup point
        valid = valid_pickups[friend]
        
        # Find nearest feasible pickup point
        opts = valid.intersection(stops_set)
        best_loc = -1
        min_w = float('inf')
        
        if opts:
            for loc in opts:
                d = get_dist(friend, loc)
                if d < min_w:
                    min_w = d
                    best_loc = loc
        else:
            # Otherwise, check physical path
            opts2 = valid.intersection(phys_set)
            for loc in opts2:
                d = get_dist(friend, loc)
                if d < min_w:
                    min_w = d
                    best_loc = loc
            # Fallback
            if best_loc == -1:
                 for loc in final_tour_physical:
                    d = get_dist(friend, loc)
                    if d < min_w:
                        min_w = d
                        best_loc = loc
                        
        if best_loc not in pick_up_locs_dict:
            pick_up_locs_dict[best_loc] = []
        pick_up_locs_dict[best_loc].append(friend)

    return final_tour_physical, pick_up_locs_dict