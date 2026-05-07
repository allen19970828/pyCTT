# pyCTT: Classical Test Theory for Python

<p align="center">
  <img src="assets/banner.png" alt="pyCTT Banner" width="800">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/version-1.0.0-green.svg" alt="Project Version">
  <img src="https://img.shields.io/badge/license-MIT-yellow.svg" alt="License">
  <img src="https://img.shields.io/badge/maintenance-active-brightgreen.svg" alt="Maintenance">
</p>

---

`pyCTT` is a high-performance, modern Python library that ports and optimizes the classic R `CTT` package. It is designed for psychometricians, data scientists, and educational researchers who need reliable, fast, and easy-to-use tools for test analysis.

`pyCTT` 是一個高效、現代化的 Python 心理測量工具箱，完整遷移並優化了 R 語言經典的 `CTT` 套件功能。本專案專為需要進行試題分析、信度計算及分數轉換的數據科學家與教育研究者設計。

## 📑 Table of Contents | 目錄

- [Key Features | 核心功能](#-key-features--核心功能)
- [Installation | 安裝與依賴](#-installation--安裝與依賴)
- [Quick Start | 快速上手](#-quick-start--快速上手)
- [Project Structure | 目錄結構](#-project-structure--目錄結構)
- [Developer Notes | 開發說明](#-developer-notes--開發說明)

---

## 🚀 Key Features | 核心功能

| Feature | Description | 說明 |
| :--- | :--- | :--- |
| **Scoring System** | Supports dichotomous, multiple-choice, and polytomous scoring. | 支援單選、複選、精準匹配及多級計分。 |
| **Reliability** | High-precision Cronbach's Alpha with "Alpha if Item Deleted". | 高精度 Cronbach's Alpha 計算，包含項目刪除後分析。 |
| **Item Analysis** | Difficulty (P-value), Discrimination (pBis), and anomaly flagging. | 自動產出難度、鑑別度及自動標記異常題目。 |
| **Distractor Analysis** | Professional stats across high/mid/low score groups. | 專業的高、中、低分群選項分佈統計與點二系列相關。 |
| **ICC Curves** | Plot empirical ICC curves with 95% confidence intervals. | 基於經驗數據的試題特徵曲線繪製。 |
| **Score Transformation** | Z-score, T-score, and Area Normalization. | 支援 Z 分數、T 分數及面積常態化轉換。 |
| **Advanced Stats** | Polyserial Correlation using Maximum Likelihood (ML). | 實現了基於最大概似估計的多系列相關。 |

---

## 📦 Installation | 安裝與依賴

### 1. Prerequisites | 必要依賴

Ensure you have the following packages installed:
```bash
pip install pandas numpy pingouin scipy matplotlib
```

### 2. Local Installation | 本地安裝

Clone the repository and install it in editable mode:
```bash
git clone https://github.com/your-repo/pyCTT.git
cd pyCTT
pip install -e .
```

---

## 🛠 Quick Start | 快速上手

The unified `pyCTT` class provides a high-level interface for most common tasks:

```python
from pyCTT import pyCTT
import pandas as pd

# 1. Initialize analysis (Auto-scoring included)
# 初始化分析 (會自動處理計分)
ctt = pyCTT(df, key=ans_key)

# 2. Professional summary report
# 產出項目分析與專業摘要
ctt.summary()

# 3. Plot Item Characteristic Curves
# 繪製 ICC 曲線
ctt.plot_icc('Q1')
```

---

## 📂 Project Structure | 目錄結構

```bash
pyCTT/
├── assets/             # Images and design assets
├── pyCTT/              # Core Package
│   ├── __init__.py     # Package entry
│   ├── core.py         # Main class logic
│   ├── score.py        # Scoring modules
│   └── ...             # Individual modules
├── setup.py            # Package installation config
└── README.md           # Documentation
```

---

## 📝 Developer Notes | 開發說明

> [!TIP] 
> **Precision | 統計精度**: Validated against `Pingouin` and R `psych` packages to ensure industry-standard accuracy.

> [!NOTE]
> **Performance | 效能**: Fully vectorized computations using NumPy/Pandas. Even with large-scale datasets, `pyCTT` maintains extreme speed.

---

<p align="center">
  <i>Developed By AllenYU. Based on the R CTT package.</i>
</p>
