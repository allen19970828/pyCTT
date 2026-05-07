import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.optimize import minimize
from typing import Union, Optional

def polyserial(x: np.ndarray, y: np.ndarray, ml: bool = True) -> float:
    """
    Python implementation of polyserial correlation from R CTT package.
    
    Estimates the correlation between a continuous variable (x) and an 
    ordinal categorical variable (y), assuming y represents a latent 
    normal distribution.
    
    Args:
        x: Continuous variable array.
        y: Ordinal categorical variable array.
        ml: If True, uses Maximum Likelihood estimation.
        
    Returns:
        The polyserial correlation coefficient.
    """
    # 1. Preprocessing
    x = np.array(x)
    y = np.array(y)
    
    # Handle missing values
    mask = ~np.isnan(x) & ~np.isnan(y)
    x = x[mask].astype(float)
    y = y[mask].astype(float)
    
    if len(np.unique(y)) <= 1 or len(x) < 2:
        return np.nan
        
    # Scale x (Z-score)
    z = (x - np.mean(x)) / np.std(x, ddof=1)
    
    # Map y to 0, 1, 2... based on sorted unique values
    unique_y = np.sort(np.unique(y))
    mapping = {val: i for i, val in enumerate(unique_y)}
    y_idx = np.array([mapping[val] for val in y])
    
    k = len(unique_y)
    n = len(y)
    
    # 2. Threshold Estimation (tau)
    # R logic: qnorm(cumsum(table(y)[-k])/N)
    counts = pd.Series(y_idx).value_counts().sort_index()
    cum_prop = counts.cumsum() / n
    tau = norm.ppf(cum_prop[:-1].values)
    
    # 3. Initial Rho Estimation
    r_xy = np.corrcoef(x, y)[0, 1]
    # R formula: (r.xy * s.pop)/sum(dnorm(tau))
    s_pop = np.std(y) # Population SD as in R
    rho_init = (r_xy * s_pop) / np.sum(norm.pdf(tau))
    
    # Clip to avoid boundary issues
    rho_init = np.clip(rho_init, -0.95, 0.95)
    
    if not ml:
        return float(rho_init)

    # 4. Maximum Likelihood Estimation
    def neg_log_lik(params):
        rho = params[0]
        # Safety clips
        rho = np.clip(rho, -0.9999, 0.9999)
        
        # Extended thresholds with infinity at ends
        # In R logic, thresholds are optimized along with rho? 
        # Actually R's optim(c(rho,tau), negLogLik) optimizes BOTH.
        current_tau = np.concatenate([[-np.inf], params[1:], [np.inf]])
        
        tau_denom = np.sqrt(1 - rho**2)
        rho_z = rho * z
        
        # Calculate probabilities for each observation
        # P(Y=k|X=z) = Phi((tau_k - rho*z)/sqrt(1-rho^2)) - Phi((tau_{k-1} - rho*z)/sqrt(1-rho^2))
        phi_upper = norm.cdf((current_tau[y_idx + 1] - rho_z) / tau_denom)
        phi_lower = norm.cdf((current_tau[y_idx] - rho_z) / tau_denom)
        
        p_diff = phi_upper - phi_lower
        # Protect against log(0)
        p_diff = np.where(p_diff <= 0, 1e-12, p_diff)
        
        # Log-likelihood: sum(log(dnorm(z)) + log(p_diff))
        return -np.sum(norm.logpdf(z) + np.log(p_diff))

    # Initial parameters: rho followed by thresholds
    initial_params = np.concatenate([[rho_init], tau])
    
    # Optimization
    res = minimize(neg_log_lik, initial_params, method='L-BFGS-B', 
                   bounds=[(-0.9999, 0.9999)] + [(None, None)] * len(tau))
    
    return float(res.x[0])

if __name__ == "__main__":
    # Test with simulated data
    np.random.seed(123)
    # Latent variables
    z_latent = np.random.normal(0, 1, 1000)
    e_latent = np.random.normal(0, 1, 1000)
    
    # True correlation 0.6
    rho_true = 0.6
    y_latent = rho_true * z_latent + np.sqrt(1 - rho_true**2) * e_latent
    
    # Continuous X
    x_test = z_latent * 10 + 50
    # Ordinal Y (split into 4 categories)
    y_test = pd.cut(y_latent, bins=[-np.inf, -0.8, 0.2, 1.2, np.inf], labels=[0, 1, 2, 3]).astype(float)
    
    print(f"True Latent Correlation: {rho_true}")
    print(f"Polyserial (Basic): {polyserial(x_test, y_test, ml=False):.4f}")
    print(f"Polyserial (ML): {polyserial(x_test, y_test, ml=True):.4f}")
    print(f"Pearson (Categorical): {np.corrcoef(x_test, y_test)[0, 1]:.4f}")
