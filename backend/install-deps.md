# Dependency Installation Guide

If you encounter pandas installation issues on Windows with Python 3.13, try installing in this order:

```bash
# 1. Install numpy first (required by pandas)
pip install "numpy>=1.24.0"

# 2. Then install pandas
pip install "pandas>=2.2.0"

# 3. Install remaining dependencies
pip install -r requirements.txt
```

Alternatively, if you still have issues, you can install pandas without version constraints:
```bash
pip install pandas --upgrade
```

