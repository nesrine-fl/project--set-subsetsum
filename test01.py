import requests
from typing import List
from backtracking import Solution
from subsetsum import dp_subset_sum_one



BASE_URL = "https://people.sc.fsu.edu/~jburkardt/datasets/subset_sum"

def load_instance(instance: str):
   
    # Download weights
    w_url = f"{BASE_URL}/{instance}_w.txt"
    w_resp = requests.get(w_url)
    w_resp.raise_for_status()
    w_text = w_resp.text.strip()
    # numbers may span multiple lines
    nums: List[int] = []
    for line in w_text.splitlines():
        if line.strip():
            nums.extend(map(int, line.split()))

    # Download target
    c_url = f"{BASE_URL}/{instance}_c.txt"
    c_resp = requests.get(c_url)
    c_resp.raise_for_status()
    target = int(c_resp.text.strip())

    # Download known 0/1 solutions
    s_url = f"{BASE_URL}/{instance}_s.txt"
    s_resp = requests.get(s_url)
    s_resp.raise_for_status()
    known_solutions_01 = [
        line.strip() for line in s_resp.text.splitlines() if line.strip()
    ]

    return nums, target, known_solutions_01


def subset_to_binary(nums: List[int], subset: List[int]) -> List[int]:
    
    return [1 if num in subset else 0 for num in nums]

def verify_against_known_solutions(nums: List[int], target: int,
                                   solutions: List[List[int]],
                                   known_solutions_01: List[str]) -> bool:
    
    ok = True

    # 1) Check each found subset sums to target
    for i, subset in enumerate(solutions):
        s = sum(subset)
        if s != target:
            print(f"[ERROR] Solution #{i} has wrong sum: {subset} (sum={s}, target={target})")
            ok = False

    # 2) Convert backtracking solutions to 0/1 strings
    found_01 = []
    for subset in solutions:
        bits = subset_to_binary(nums, subset)
        found_01.append("".join(str(b) for b in bits))

    # 3) Compare sets (order-independent)
    found_set = set(found_01)
    known_set = set(known_solutions_01)
    missing = known_set - found_set
    extra = found_set - known_set

    if missing:
        print(f"[ERROR] Missing {len(missing)} solutions that are in pXX_s.txt:")
        for sol in sorted(missing):
            print("   missing:", sol)
        ok = False

    if extra:
        print(f"[ERROR] Found {len(extra)} extra solutions not listed in pXX_s.txt:")
        for sol in sorted(extra):
            print("   extra:  ", sol)
        ok = False

    if ok:
        print("[OK] Backtracking solutions exactly match official FSU 0/1 solutions.")

    return ok
if __name__ == "__main__":
    # Choose instance, e.g. "p01", "p02", ...
    instance_name = "p04"
    nums, target, known_solutions_01 = load_instance(instance_name)
    print(f"Instance: {instance_name}")
    print(f"Numbers ({len(nums)}): {nums}")
    print(f"Target: {target}")

    sol = Solution()
    solutions = sol.subsets(nums, target)

    print(f"\nTotal backtracking solutions found: {len(solutions)}")
    print("\nBacktracking solutions in 0/1 format:")
    for subset in solutions:
        binary = subset_to_binary(nums, subset)
        print(binary)

    # Run DP to get one solution for comparison
    dp_solution = dp_subset_sum_one(nums, target)
    if dp_solution:
        print("\nDP found one solution (values):", dp_solution)
        print("DP solution in 0/1 format:", subset_to_binary(nums, dp_solution))
    else:
        print("\nDP found no solution.")

    print("\nVerifying against official FSU solutions (pXX_s.txt)...")
    verify_against_known_solutions(nums, target, solutions, known_solutions_01)
