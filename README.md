# Liquidity and execution diagnostics

Run `python refresh.py` from this folder to retrieve the [Cboe equity and ETF sample](https://datashop.cboe.com/download/sample/213), or supply `--archive path/to/official.zip`. Open `index.html`; attached data are aggregate outcomes only. `results.json` pins the archive hash. The official raw sample is not redistributed.

The 1 June 2016 sample contains matched NBBO quotes and public trade prints. Condition and cancelled-condition codes must both be zero; zero/invalid prices, zero trade size and crossed quotes are excluded. No session times are assumed. Quoted full spread is 10,000 × (ask − bid) / midpoint. Print outside NBBO is a diagnostic, not proof of bad execution. Quote/trade pairing is as published. There is no aggressor side, so signed effective spread is null; there are no proprietary order fills, implementation shortfall, or market-impact estimates.

`python run.py --test` tests the numerical spread formulas with a unit fixture. For your own permitted aligned input, `python run.py your.csv` accepts bid, ask, trade_price, trade_size, and aggressor columns; blank aggressor is valid and excluded from signed spreads.
