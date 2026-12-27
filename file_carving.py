#!/usr/bin/env python3
"""
Educational implementation of Greedy Parallel Unique Path (PUP) 
using the Sum of Differences (SoD) boundary score for RGB images.
Uses only the Python standard library.
"""
import random

# Image width in pixels
WIDTH = 16

def generate_row(seed_val):
    """Generate a deterministic RGB row based on a seed."""
    rng = random.Random(seed_val)
    return [(rng.randint(0, 255), rng.randint(0, 255), rng.randint(0, 255)) for _ in range(WIDTH)]

def sod_score(row_a, row_b):
    """Calculate Sum of Differences (SoD) between two RGB rows."""
    return sum(abs(a[0]-b[0]) + abs(a[1]-b[1]) + abs(a[2]-b[2]) for a, b in zip(row_a, row_b))

class Fragment:
    def __init__(self, name, rows):
        self.name = name
        self.rows = rows  # List of RGB rows
        self.first_row = rows[0]
        self.last_row = rows[-1]

def create_test_images():
    """
    Create two 16-row RGB images, split into 4 fragments each.
    We ensure adjacent fragments share identical boundary rows 
    so the SoD score for the correct pair is exactly 0.
    """
    image_a_names = ["Q7", "M2", "R9", "B4"]
    image_b_names = ["T1", "H6", "C3", "W8"]
    
    fragments = []
    
    for img_name, names in [("A", image_a_names), ("B", image_b_names)]:
        # Create 3 shared boundary rows for the 4 fragments in this image
        boundary_seeds = [9000 + i if img_name == "A" else 8000 + i for i in range(3)]
        boundary_rows = [generate_row(s) for s in boundary_seeds]
        
        for i, name in enumerate(names):
            rows = []
            for j in range(4):
                if i > 0 and j == 0:
                    # First row of fragment (except the very first) is the shared boundary
                    rows.append(boundary_rows[i-1])
                elif i < 3 and j == 3:
                    # Last row of fragment (except the very last) is the shared boundary
                    rows.append(boundary_rows[i])
                else:
                    # Inner rows are completely random
                    seed = 10000 + i*100 + j*10 + (1 if img_name=="A" else 2)
                    rows.append(generate_row(seed))
                    
            fragments.append(Fragment(name, rows))
            
    return fragments

def greedy_pup(fragments, headers):
    """
    Reconstruct images using Greedy PUP.
    headers: list of starting fragment names (e.g., ["Q7", "T1"])
    """
    # Initialize paths with header fragments
    paths = {name: [name] for name in headers}
    available = {f.name: f for f in fragments if f.name not in headers}
    
    total_additions = (len(fragments) - len(headers))
    
    for _ in range(total_additions):
        best_choice = None
        lowest_score = float('inf')
        best_path_key = None
        
        # Find the best unused candidate for each active path
        for path_key, path_fragments in paths.items():
            current_last_frag_name = path_fragments[-1]
            current_last_frag = next(f for f in fragments if f.name == current_last_frag_name)
            
            for cand_name, cand_frag in available.items():
                score = sod_score(current_last_frag.last_row, cand_frag.first_row)
                if score < lowest_score:
                    lowest_score = score
                    best_choice = cand_name
                    best_path_key = path_key
                    
        # Assign the best fragment to the chosen path
        paths[best_path_key].append(best_choice)
        del available[best_choice]
        
    return paths

def main():
    print("Greedy PUP Fragment Carving Demonstration")
    print("-----------------------------------------")
    
    fragments = create_test_images()
    
    # Headers are the first fragments of each image
    headers = ["Q7", "T1"]
    
    # Reconstruct
    recovered_paths = greedy_pup(fragments, headers)
    
    print("Image A:", " -> ".join(recovered_paths["Q7"]))
    print("Image B:", " -> ".join(recovered_paths["T1"]))
    
    # Verify
    expected_a = ["Q7", "M2", "R9", "B4"]
    expected_b = ["T1", "H6", "C3", "W8"]
    
    if recovered_paths["Q7"] == expected_a and recovered_paths["T1"] == expected_b:
        print("\nAll 8 fragments assigned correctly.")
        print("TEST PASSED")
    else:
        print("\nTEST FAILED")

if __name__ == "__main__":
    main()