import json
from pathlib import Path
import argparse

def main() -> None:
    parser = argparse.ArgumentParser()
    
    solvers = parser.add_mutually_exclusive_group(required=True)
    
    solvers.add_argument('--disjoint_polytwig', action='store_true')
    
    parser.add_argument('-i','--input',required=True, type=Path)
    parser.add_argument('-o','--output',required=True, type=Path)

    args = parser.parse_args()
    
    if args.disjoint_polytwig:
        from .disjoint_polytwig import solve
        solve(json.loads(args.input.read_text()), args.output)
    # print(args)
if __name__ == "__main__":
    main()