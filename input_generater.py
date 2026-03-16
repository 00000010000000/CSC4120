import random
import math
import os

def generate_robust_input(filename, num_nodes, num_friends, alpha):
    """
    Generate a PTP input file that strictly conforms to the validation logic in student_utils.py.
    
    Key improvements:
    1. Use math.ceil (round up) to compute Euclidean distances, mathematically ensuring the triangle inequality holds.
       Triangle Inequality: ceil(dist(a,c)) + ceil(dist(c,b)) >= ceil(dist(a,b))
    2. Ensure a minimum spacing between points to avoid zero weights.
    3. Generate a complete graph to guarantee connectivity.
    """
    
    # 1. Generate coordinates
    coords = []
    min_dist = 2.0 
    max_coord = 5000
    
    while len(coords) < num_nodes:
        x = random.uniform(0, max_coord)
        y = random.uniform(0, max_coord)
        
        # check against existing points; retry if too close
        too_close = False
        for cx, cy in coords:
            if math.hypot(cx - x, cy - y) < min_dist:
                too_close = True
                break
        
        if not too_close:
            coords.append((x, y))
            
    # 2. Randomly select friends' homes
    # Your home is fixed at node 0; friends are chosen from nodes 1 to V-1
    # Validation logic requires 0 not to be in H
    all_indices = list(range(1, num_nodes))
    home_indices = random.sample(all_indices, num_friends)
    home_indices.sort()
    
    # 3. Write to file
    with open(filename, 'w') as f:
        # First line: alpha
        if alpha == 1.0:
            f.write("1.0\n")
        else:
            f.write(f"{alpha:.1f}\n")
        
        # Second line: |V| |H|
        f.write(f"{num_nodes} {num_friends}\n")
        
        # Third line: list of friends' home nodes
        f.write(" ".join(map(str, home_indices)) + "\n")
        
        # Following lines: adjacency list
        # Format: source_node degree
        #         target_node weight
        # To ensure is_metric is True, generate a complete graph and weights satisfying the triangle inequality
        for i in range(num_nodes):
            degree = num_nodes - 1
            f.write(f"{i} {degree}\n")
            
            for j in range(num_nodes):
                if i == j:
                    continue
                
                # Compute distance and round up
                dist = math.hypot(coords[i][0] - coords[j][0], coords[i][1] - coords[j][1])
                weight = int(math.ceil(dist))
                
                # weight must be > 0 (required by student_utils)
                if weight <= 0:
                    weight = 1
                
                f.write(f"{j} {weight}\n")

def main():
    output_dir = "inputs"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    print(f"Generating files into {output_dir}/ ...")

    configs = [
        # filename, num_nodes, num_friends, alpha
        ("20_03.in", 20, 10, 0.3),  # 10 <= 20/2 OK
        ("20_10.in", 20, 10, 1.0),  # 10 <= 20/2 OK
        ("40_03.in", 40, 20, 0.3),  # 20 <= 40/2 OK
        ("40_10.in", 40, 20, 1.0)   # 20 <= 40/2 OK
    ]

    for name, n, h, a in configs:
        path = os.path.join(output_dir, name)
        generate_robust_input(path, n, h, a)
        print(f"Generated: {name} (Nodes: {n}, Friends: {h}, Alpha: {a})")

    print("\nGeneration complete. ")

if __name__ == "__main__":
    main()