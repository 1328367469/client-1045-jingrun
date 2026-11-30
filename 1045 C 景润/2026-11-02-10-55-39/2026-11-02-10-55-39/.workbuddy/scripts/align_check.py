# -*- coding: utf-8 -*-
"""商品对齐检查：美渡出库 vs 对方账套入库（2026-10）"""
import sys, pyodbc
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

CONN = "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;"

def qdf(db, sql):
    conn = pyodbc.connect(CONN % db, timeout=15)
    df = pd.read_sql(sql, conn)
    conn.close()
    return df

MAP = [("JRZL", "景润智疗"), ("JRHY", "景润汇元"), ("THZH", "天泓众合")]
CUSTOMERS = {"JRZL": "%景润智疗科技有限公司%", "JRHY": "%景润汇元科技有限公司%", "THZH": "%天泓众合医疗科技有限公司%"}

OUT_SQL = """
SELECT pt.UserCode AS code, pt.FullName AS goods, pt.Standard AS std, pt.Unit1 AS unit,
       SUM(sb.Qty) AS qty, SUM(sb.TaxTotal) AS amt
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN btype bt ON bi.BRec = bt.Rec
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 11 AND bi.draft = 0 AND bt.FullName LIKE '%%%s%%'
GROUP BY pt.UserCode, pt.FullName, pt.Standard, pt.Unit1
"""
IN_SQL = """
SELECT pt.UserCode AS code, pt.FullName AS goods, pt.Standard AS std, pt.Unit1 AS unit,
       SUM(sb.Qty) AS qty, SUM(sb.TaxTotal) AS amt
FROM BuyBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN btype bt ON bi.BRec = bt.Rec
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 34 AND bi.draft = 0 AND bt.FullName = '陕西美渡实业有限公司'
GROUP BY pt.UserCode, pt.FullName, pt.Standard, pt.Unit1
"""
# 对方账套 10月向美渡的采购退货（JT, BillType=6）——影响净入库
RET_SQL = """
SELECT pt.UserCode AS code, pt.FullName AS goods, pt.Standard AS std, pt.Unit1 AS unit,
       SUM(sb.Qty) AS qty
FROM BuyBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN btype bt ON bi.BRec = bt.Rec
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 6 AND bi.draft = 0 AND bt.FullName = '陕西美渡实业有限公司'
GROUP BY pt.UserCode, pt.FullName, pt.Standard, pt.Unit1
"""

for db, label in MAP:
    out = qdf("MD2025", OUT_SQL % CUSTOMERS[db])
    inn = qdf(db, IN_SQL)
    ret = qdf(db, RET_SQL)
    print("=" * 12, label, "(%s)" % db, "=" * 12)
    print("出库商品组合 %d 行，合计数量 %s" % (len(out), out["qty"].sum()))
    print("入库商品组合 %d 行，合计数量 %s" % (len(inn), inn["qty"].sum()))
    print("10月采购退货(JT)组合 %d 行，数量 %s" % (len(ret), ret["qty"].sum() if len(ret) else 0))
    # 按 UserCode 对齐检查
    merged = out.merge(inn, on="code", how="outer", suffixes=("_出", "_入"), indicator=True)
    only_out = merged[merged["_merge"] == "left_only"]
    only_in = merged[merged["_merge"] == "right_only"]
    print("  仅出库有入库无: %d 个编码" % len(only_out))
    for _, r in only_out.iterrows():
        print("    - %s | %s | %s | 出库%s" % (r["code"], str(r["goods_出"])[:28], r["std_出"], r["qty_出"]))
    print("  仅入库有出库无: %d 个编码" % len(only_in))
    for _, r in only_in.iterrows():
        print("    - %s | %s | %s | 入库%s" % (r["code"], str(r["goods_入"])[:28], r["std_入"], r["qty_入"]))
    both = merged[merged["_merge"] == "both"]
    diff = both[both["qty_出"].round(2) != both["qty_入"].round(2)]
    print("  两边都有但数量不一致: %d 个编码" % len(diff))
    for _, r in diff.iterrows():
        print("    - %s | %s | 出%s vs 入%s" % (r["code"], str(r["goods_出"])[:28], r["qty_出"], r["qty_入"]))
    # 名称/规格一致性
    name_diff = both[both["goods_出"] != both["goods_入"]]
    print("  编码相同但名称不同: %d" % len(name_diff))
    for _, r in name_diff.iterrows():
        print("    - %s 出[%s] vs 入[%s]" % (r["code"], str(r["goods_出"])[:25], str(r["goods_入"])[:25]))
    print()
