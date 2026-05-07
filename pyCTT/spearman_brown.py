from typing import Union, Dict

def spearman_brown(r_xx: float, input_val: float = 2.0, n_or_r: str = "n") -> Dict[str, float]:
    """
    Python implementation of spearman.brown from R CTT package.
    
    Spearman-Brown Prophecy Formula to predict reliability for a different test length,
    or to find the required length for a target reliability.
    
    Args:
        r_xx: Initial reliability coefficient (0 to 1).
        input_val: The multiplier n (if n_or_r="n") or target reliability r (if n_or_r="r").
        n_or_r: Defines the meaning of input_val. "n" for length multiplier, "r" for target reliability.
        
    Returns:
        A dictionary with 'r_new' or 'n_new'.
    """
    n_or_r = n_or_r.lower()
    
    if n_or_r == "n":
        # Calculate new reliability for a test of n times the length
        n = input_val
        r_new = (n * r_xx) / (1 + (n - 1) * r_xx)
        return {"r_new": r_new}
        
    elif n_or_r == "r":
        # Calculate required length n to reach target reliability
        r_target = input_val
        
        # Edge case: current reliability is 0
        if r_xx <= 0:
            return {"n_new": float('inf')}
        # Edge case: target reliability is 1
        if r_target >= 1:
            return {"n_new": float('inf')}
            
        n_new = (r_target * (1 - r_xx)) / (r_xx * (1 - r_target))
        return {"n_new": n_new}
    else:
        raise ValueError("n_or_r must be 'n' or 'r'")

if __name__ == "__main__":
    # Example 1: Original r=0.6, double the length (n=2)
    # Expected: 0.75
    print(f"Case 'n': {spearman_brown(0.6, 2, 'n')}")
    
    # Example 2: Original r=0.6, target r=0.9
    # Expected: 6
    print(f"Case 'r': {spearman_brown(0.6, 0.9, 'r')}")
