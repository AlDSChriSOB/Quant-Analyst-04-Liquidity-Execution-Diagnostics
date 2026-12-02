import argparse, csv, math, json, statistics as st

def audit(rows):
    spreads=[]; effective=[]; outside=unknown=0
    for r in rows:
        b,a,p,q=map(float,(r["bid"],r["ask"],r["trade_price"],r["trade_size"]))
        if not all(map(math.isfinite,(b,a,p,q))) or not (0<b<=a and p>0 and q>0): raise ValueError("invalid matched trade/quote")
        mid=(a+b)/2
        outside += p<b or p>a
        spreads.append((a-b)/mid*10000)
        side=r["aggressor"].strip().upper()
        if side not in ("B","S",""): raise ValueError("unexpected aggressor")
        if side: effective.append(2*(p-mid)*(1 if side=="B" else -1)/mid*10000)
        else: unknown+=1
    if not spreads: raise ValueError("no data")
    return {"rows":len(spreads),"median_quoted_full_spread_bps":st.median(spreads),"outside_nbbo":outside,
            "unknown_aggressor":unknown,"mean_signed_effective_full_spread_bps":st.mean(effective) if effective else None}

def test():
    d=audit([dict(bid=99,ask=101,trade_price=101,trade_size=4,aggressor="B"),
             dict(bid=99,ask=101,trade_price=100,trade_size=4,aggressor="")])
    assert d["median_quoted_full_spread_bps"]==200 and d["mean_signed_effective_full_spread_bps"]==200 and d["unknown_aggressor"]==1

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("csv",nargs="?"); p.add_argument("--test",action="store_true"); args=p.parse_args()
    if args.test: test(); print("Passed: quoted spread, signed effective spread and unknown aggressor.")
    elif args.csv:
        with open(args.csv,newline="",encoding="utf-8-sig") as f: print(json.dumps(audit(csv.DictReader(f)),indent=2))
    else: p.error("Provide a permitted matched trade/quote CSV or --test")
