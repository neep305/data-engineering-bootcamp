#!/usr/bin/env python3
"""
Week 26 실습 데이터 생성기 (재현 가능: random.seed 고정)

  python data/generate_batches.py data

  orders_2026-11-01_clean.csv        정상 배치 20행
  orders_2026-11-02_dirty.csv        행 단위 불량 8행이 섞인 40행 (null, 음수, 표기 오류, enum, 중복, 형식)
  orders_2026-11-03_schema_drift.csv currency → currency_code 로 컬럼명이 바뀐 배치 (배치 단위 실패)
"""
import csv, random, sys, os
out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
random.seed(26)
cur = ["KRW","USD","JPY"]; st=["placed","shipped","cancelled","refunded"]; ctry={"KRW":"KR","USD":"US","JPY":"JP"}
def row(i, day):
    c = random.choice(cur)
    amt = {"KRW": random.randrange(5000, 300000, 500), "USD": round(random.uniform(5, 250),2), "JPY": random.randrange(500, 30000, 10)}[c]
    return {"order_id": f"ORD-{i:05d}", "customer_id": f"C-{random.randint(1,40):03d}",
            "order_ts": f"2026-11-{day:02d}T{random.randint(0,23):02d}:{random.randint(0,59):02d}:00",
            "amount": amt, "currency": c, "status": random.choice(st), "country": ctry[c]}
cols = ["order_id","customer_id","order_ts","amount","currency","status","country"]
def write(name, rows, cols=cols):
    with open(os.path.join(out,name),"w",newline="") as f:
        w=csv.DictWriter(f, fieldnames=cols); w.writeheader(); [w.writerow({k:r.get(k,"") for k in cols}) for r in rows]
clean=[row(i,1) for i in range(1,21)]
write("orders_2026-11-01_clean.csv", clean)
dirty=[row(i,2) for i in range(101,141)]
dirty[2]["customer_id"]=""                 # null
dirty[5]["amount"]=-15000                  # negative
dirty[7]["currency"]="krw"; dirty[7]["country"]="KR"  # fixable lowercase
dirty[9]["status"]="unknown"               # bad enum
dirty[12]["order_id"]=dirty[11]["order_id"]  # duplicate
dirty[15]["order_id"]="ORD-12A"            # bad format
dirty[18]["currency"]=" usd "; dirty[18]["country"]="US"; dirty[18]["amount"]=185.0  # fixable whitespace
write("orders_2026-11-02_dirty.csv", dirty)
broken=[row(i,3) for i in range(201,221)]
for r in broken[:12]: r["amount"]=-1
bcols=[c for c in cols if c!="currency"]+["currency_code"]
for r in broken: r["currency_code"]=r.pop("currency")
write("orders_2026-11-03_schema_drift.csv", broken, bcols)
