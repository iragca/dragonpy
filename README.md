<h1 align="center">DragonPy</h1>
<h3 align="center"><a href="https://molab.marimo.io/notebooks/nb_XTP3X6RaGyBfnKMcYcSQvk">
  <img
    src="https://molab.marimo.io/molab-shield.svg"
    alt="Open in molab"
  />
</a></h3>

DragonPy is a lightweight dragonfi.ph API wrapper for Python. Recommended for Analysts and Scientists and great for personal use.

> [!IMPORTANT]
> DragonFi exposes most of their API for free without authentication. Please do not abuse their API. The maintainer(s) of this Python package are not liable for any malicious or abusive acts done.

# Installation

You can install the package with your favorite Python package manager [pip](https://pip.pypa.io/en/stable/installation/) or [uv](https://docs.astral.sh/uv/getting-started/installation/#installation-methods).
- `pip install dragonfipy`
- `uv add dragonfipy`

# Usage

Streamlined fetching of ticker data.

```python
from dragonpy import DragonPy, Ticker

dpy = DragonPy()

# Convenience wrapper (auto-detects stock vs fund by symbol)
t = Ticker("BPI")
meta = t.info
history = t.history("1Y")  # returns bars (stock) or NAVPU series (fund)
```

More direct way of interacting with API but less streamlined.

```python
from dragonpy import DragonPy, Ticker

dpy = DragonPy()
# Service-style access
profile = dpy.securities.get_stock_profile("BPI")  # stock profile
bars = dpy.dashboard.get_delayed_bars("BPI", candleType="1D")  # delayed bars
navpu = dpy.funds.get_fund_navpu("EQUITY_FUND_CODE", dateRange="1Y")
```

Authenticated access (TOTP) to your account.

```python
from dragonpy import User

user = User(email="you@example.com", password="...", totp="123456")
user.stocks
user.funds
```
