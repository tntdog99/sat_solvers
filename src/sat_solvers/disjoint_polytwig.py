import json
from pathlib import Path
from ortools.sat.python import cp_model
from collections import defaultdict
import math

HEIGHT, WIDTH, GRID_DIST = 1080, 1920, 55



cols = int(WIDTH // GRID_DIST)
rows = int(HEIGHT // (GRID_DIST * math.sqrt(3) / 2))


board = {(col - row // 2, row) for row in range(rows) for col in range(cols)}


angle_to_vector = {
    0: (1, 0),
    1: (0, 1),
    2: (-1, 1),
    3: (-1, 0),
    4: (0, -1),
    5: (1, -1),
}

read_index = {
    'a': -2,
    'q': -1,
    'w': 0,
    'e': 1,
    'd': 2
}
def add_vector(vec1: tuple[int],vec2: tuple[int]):
    return (vec1[0]+vec2[0], vec1[1] + vec2[1])

def parse_pattern(pattern: str) -> list[tuple[int, int]]:
    current_angle = 0
    current_vector = (1,0)
    output = [(0,0), (1,0)]
    for rot in pattern:
        current_angle = (current_angle + read_index[rot]) % 6
        current_vector = add_vector(current_vector, angle_to_vector[current_angle])
        output.append(current_vector)
    return output


def rotations(path):
    found = {}
    for _ in range(6):
        path = [(-r, q + r) for q, r in path]
        mq, mr = min(path)
        norm = [(q - mq, r - mr) for q, r in path]
        found.setdefault(frozenset(norm), norm)
    return list(found.values())








def solve(patterns: list[str], output_file: Path):
    model = cp_model.CpModel()
    
    
    # dot to vars
    thing = defaultdict(list)
    # contains all (var, cells) where cells is the piece
    pieces = []
    # aqwed
    for pattern_index, pattern in enumerate(patterns):
        placements = []
        for orientation in rotations(parse_pattern(pattern)):
            for anchor in sorted(board):
                path = [add_vector(anchor, pos) for pos in orientation]
                # every piece at every rotation at every position on the board
                cells = set(path)
                
                # constrains piece to inside board
                if all(cell in board for cell in cells):
                    var = model.new_bool_var(f"piece{pattern_index}_{len(placements)}")
                    placements.append((var, path))
                    for cell in cells:
                        thing[cell].append(var)
    
        # all pieces must be used
        model.add_exactly_one([var for var, _ in placements])
        pieces.append(placements)
    
    
    # vertex dis joint
    for dot_vars in thing.values():
        model.add_at_most_one(dot_vars)
    
    solver = cp_model.CpSolver()
    status = solver.solve(model)

    
    print(f"Status = {solver.status_name(status)}")
    
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        solution = [
                next((cells for var, cells in piece if solver.value(var)))
            for piece in pieces
        ]
        
    
    output_file.write_text(json.dumps((solution, (cols, rows))))
    return solution