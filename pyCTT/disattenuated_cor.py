import numpy as np
import pandas as pd
from typing import Union, Optional, List

def disattenuated_cor(r_xy: Union[float, np.ndarray, pd.DataFrame], 
                      r_xx: Union[float, np.ndarray, List[float]], 
                      new_r_xx: Union[float, np.ndarray, List[float]] = 1.0) -> Union[float, np.ndarray, pd.DataFrame]:
    """
    Calculates the disattenuated correlation between variables.
    
    The formula is: r_new = (sqrt(prod(new_r_xx)) * r_xy) / sqrt(prod(r_xx))
    
    Args:
        r_xy: Observed correlation (scalar, array, or DataFrame).
        r_xx: Reliability of the variables. If matrix, should be a list/array of reliabilities for each variable.
        new_r_xx: Target reliability (default 1.0).
        
    Returns:
        Disattenuated correlation(s).
    """
    def _calc(rxy, rxx, nrxx):
        # Formula: sqrt(prod(nrxx)) * rxy / sqrt(prod(rxx))
        return (np.sqrt(np.prod(nrxx)) * rxy) / np.sqrt(np.prod(rxx))

    # Scalar case
    if np.isscalar(r_xy):
        rxx_pair = r_xx if isinstance(r_xx, (list, np.ndarray)) else [r_xx, r_xx]
        nrxx_pair = new_r_xx if isinstance(new_r_xx, (list, np.ndarray)) else [new_r_xx, new_r_xx]
        return _calc(r_xy, rxx_pair, nrxx_pair)

    # Matrix case
    is_df = isinstance(r_xy, pd.DataFrame)
    r_mat = r_xy.values if is_df else np.array(r_xy)
    n = r_mat.shape[1]
    
    # Prepare reliability vectors
    rxx_vec = np.array(r_xx)
    if rxx_vec.size == 1:
        rxx_vec = np.repeat(rxx_vec, n)
    elif rxx_vec.size != n:
        raise ValueError(f"r_xx must have size 1 or match matrix dimension {n}")
        
    nrxx_vec = np.array(new_r_xx)
    if nrxx_vec.size == 1:
        nrxx_vec = np.repeat(nrxx_vec, n)
    elif nrxx_vec.size != n:
        raise ValueError(f"new_r_xx must have size 1 or match matrix dimension {n}")

    new_r_mat = np.copy(r_mat).astype(float)

    # Apply disattenuation to off-diagonal elements
    for i in range(n):
        for j in range(i + 1, n):
            rxx_pair = [rxx_vec[i], rxx_vec[j]]
            nrxx_pair = [nrxx_vec[i], nrxx_vec[j]]
            val = _calc(r_mat[i, j], rxx_pair, nrxx_pair)
            new_r_mat[i, j] = val
            new_r_mat[j, i] = val
            
    # Following R logic: diagonal is filled with original reliabilities
    np.fill_diagonal(new_r_mat, rxx_vec)

    if is_df:
        return pd.DataFrame(new_r_mat, index=r_xy.index, columns=r_xy.columns)
    return new_r_mat

if __name__ == "__main__":
    # Test scalar
    print(f"Scalar test (r=0.5, rxx=0.8, ryy=0.7): {disattenuated_cor(0.5, [0.8, 0.7]):.4f}")
    
    # Test Matrix
    df_corr = pd.DataFrame([[1.0, 0.4], [0.4, 1.0]], columns=['A', 'B'], index=['A', 'B'])
    print("\nOriginal Matrix:")
    print(df_corr)
    print("\nDisattenuated Matrix (reliabilities=[0.8, 0.7]):")
    print(disattenuated_cor(df_corr, [0.8, 0.7]))
