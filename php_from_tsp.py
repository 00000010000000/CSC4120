import networkx as nx
from mtsp_dp import mtsp_dp

def php_solver_from_tsp(G, H):
    """
    PHP solver via reduction to Euclidean TSP.
    Ref: Project Description Section 4, Page 6.
    """
    
    # 1. Determine the set of nodes of interest 
    targets = sorted(list(set([0] + H)))
    num_targets = len(targets)
    
    # 2. Build index mapping 
    real_node_map = {i: node_id for i, node_id in enumerate(targets)}
    
    # 3. Compute shortest paths in the original graph
    # Use Dijkstra's algorithm
    path_dict = dict(nx.all_pairs_dijkstra_path(G, weight='weight'))
    dist_dict = dict(nx.all_pairs_dijkstra_path_length(G, weight='weight'))
    
    # 4. Construct the reduced complete graph G'
    reduced_graph = nx.Graph()
    
    # Add virtual nodes 0 to num_targets-1
    reduced_graph.add_nodes_from(range(num_targets))
    
    # Add edges: weight between any two virtual nodes = shortest distance between their corresponding real nodes
    for i in range(num_targets):
        for j in range(i + 1, num_targets):
            u_real = real_node_map[i]
            v_real = real_node_map[j]
            
            # Get shortest distance
            weight = dist_dict[u_real][v_real]
            
            # Add edge (undirected)
            reduced_graph.add_edge(i, j, weight=weight)
            
    # 5. Solve TSP 
    tsp_indices_tour = mtsp_dp(reduced_graph)
    
    # 6. Reconstruct the full path
    final_tour = []
    
    # Handle the start node
    start_node_real = real_node_map[tsp_indices_tour[0]]
    final_tour.append(start_node_real)
    
    # Traverse
    for k in range(len(tsp_indices_tour) - 1):
        u_virtual = tsp_indices_tour[k]
        v_virtual = tsp_indices_tour[k+1]
        
        u_real = real_node_map[u_virtual]
        v_real = real_node_map[v_virtual]

        path_segment = path_dict[u_real][v_real]
        
        final_tour.extend(path_segment[1:])
        
    return final_tour