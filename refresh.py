import argparse, csv, io, json, zipfile, urllib.request, sys
from hashlib import sha256
from html import escape
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--archive',type=Path)
args=p.parse_args()
sys.argv=sys.argv[:1]
URL="https://datashop.cboe.com/download/sample/213"
TITLE="Liquidity and execution diagnostics"
DOC="https://datashop.cboe.com/equity-etf-trades"
NOTES="These public market prints are not client fills. Trade aggressor was unavailable, so signed effective spread is not reported. Non-zero conditions, cancellations, zero/missing prices and crossed quotes excluded; session not independently inferred. No arrival-price shortfall or market-impact claim."
raw=args.archive.read_bytes() if args.archive else urllib.request.urlopen(URL,timeout=40).read()
z=zipfile.ZipFile(io.BytesIO(raw))

from run import audit
f=io.TextIOWrapper(z.open(z.namelist()[0]),encoding="utf-8-sig")
groups={}; excluded=0
for r in csv.DictReader(f):
    try:
        valid=(r["trade_condition_id"]=="0" and r["canceled_trade_condition_id"]=="0" and
               0<float(r["bid"])<=float(r["ask"]) and float(r["trade_price"])>0 and float(r["trade_size"])>0)
    except ValueError: valid=False
    if not valid:
        excluded+=1;continue
    r["aggressor"]=""
    groups.setdefault(r["underlying_symbol"],[]).append(r)
result={"source_day":"2016-06-01","exports":{k:audit(v) for k,v in sorted(groups.items())},"excluded_rows":excluded}
assert sum(len(v) for v in groups.values())>100
result={"dataset_url":URL,"source_archive_sha256":sha256(raw).hexdigest(),"metrics":result}
formatted=json.dumps(result,indent=2,ensure_ascii=False)
Path("results.json").write_text(formatted+"\n",encoding="utf-8")
Path("index.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+escape(TITLE)+'</title><style>body{font:1rem system-ui;margin:auto;padding:1rem;max-width:55rem;background:#ebf1f6;color:#173042}main{background:white;border-radius:12px;padding:1rem}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style><main><h1>'+escape(TITLE)+'</h1><p>'+escape(NOTES)+'</p><p><a href="'+DOC+'">Source methodology</a> | <a href="results.json" download>Download results JSON</a></p><h2>Observed results and provenance</h2><pre>'+escape(formatted)+'</pre></main></html>',encoding="utf-8")
print(TITLE, "success")

