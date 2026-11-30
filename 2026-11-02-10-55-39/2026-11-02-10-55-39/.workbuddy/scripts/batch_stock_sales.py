# -*- coding: utf-8 -*-
"""
美渡(MD2025)账套：
1) 商品字典中"耗材"分类（丹麦雷度米特耗材/普通耗材/急救设备耗材）下全部商品的批次库存
2) 各批次 2026年10月 销售数量（销售出库 BillType=11，附退货）
"""
import sys, pyodbc
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=15)

# ---------- 1. 耗材分类下的全部末级商品 ----------
PRODUCTS_SQL = """
SELECT pt.Rec, pt.UserCode AS 商品编号, pt.FullName AS 商品, pt.Standard AS 规格, pt.Unit1 AS 单位,
       pp.FullName AS 所属分类
FROM ptype pt
LEFT JOIN ptype pp ON pp.typeId = pt.ParId AND pp.leveal > 0
WHERE pt.sonnum = 0 AND pt.deleted = 0
  AND (pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')
"""
products = pd.read_sql(PRODUCTS_SQL, conn)
print("耗材分类末级商品数:", len(products))
recs = ",".join(str(r) for r in products["Rec"])

# ---------- 2. 批次库存 ----------
STOCK_SQL = f"""
SELECT st.Name AS 仓库, pt.UserCode AS 商品编号, pt.FullName AS 商品, pt.Standard AS 规格,
       pt.Unit1 AS 单位, gs.JobNumber AS 批号,
       gs.OutFactoryDate AS 生产日期, gs.ValidityPeriod AS 效期至,
       gs.Qty AS 库存数量, gs.Price AS 批次单价, gs.Total AS 批次金额,
       gs.intime AS 入库时间
FROM GoodsStocks gs
JOIN ptype pt ON gs.PRec = pt.Rec
JOIN Stock st ON gs.KRec = st.Rec
WHERE gs.PRec IN ({recs}) AND gs.Qty <> 0
ORDER BY pt.FullName, gs.JobNumber, st.Name
"""
stock = pd.read_sql(STOCK_SQL, conn)
print("批次库存记录数:", len(stock), " 合计数量:", stock["库存数量"].sum() if len(stock) else 0)

# ---------- 3. 10月批次销售（含退货） ----------
SALE_SQL = f"""
SELECT pt.UserCode AS 商品编号, pt.FullName AS 商品, pt.Standard AS 规格, pt.Unit1 AS 单位,
       sb.jobnumber AS 批号,
       SUM(CASE WHEN bi.BillType = 11 THEN sb.Qty ELSE 0 END) AS 销售数量,
       SUM(CASE WHEN bi.BillType = 45 THEN sb.Qty ELSE 0 END) AS 退货数量,
       SUM(CASE WHEN bi.BillType = 11 THEN sb.TaxTotal ELSE 0 END) AS 销售含税金额
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE sb.PRec IN ({recs})
  AND bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.draft = 0 AND bi.BillType IN (11, 45)
GROUP BY pt.UserCode, pt.FullName, pt.Standard, pt.Unit1, sb.jobnumber
ORDER BY pt.FullName, sb.jobnumber
"""
sale = pd.read_sql(SALE_SQL, conn)
print("批次销售记录数:", len(sale), " 10月销售合计:", sale["销售数量"].sum() if len(sale) else 0)

conn.close()

# 清洗时间格式与空批号
for df, cols in [(stock, ["生产日期", "效期至", "入库时间"]), (sale, [])]:
    for c in cols:
        df[c] = df[c].apply(lambda d: d.strftime("%Y-%m-%d") if pd.notnull(d) else "")
for df in (stock, sale):
    if "批号" in df.columns:
        df["批号"] = df["批号"].fillna("").replace("", "(无批次)")
stock["批次金额"] = stock["批次金额"].round(2)
stock["批次单价"] = stock["批次单价"].round(4)
sale["销售含税金额"] = sale["销售含税金额"].round(2)

# ---------- 4. 商品维度汇总 ----------
ps = products[["商品编号", "商品", "规格", "单位", "所属分类"]]
st_sum = stock.groupby("商品编号", as_index=False).agg(库存数量=("库存数量", "sum"), 批次数=("批号", "count"))
sa_sum = sale.groupby("商品编号", as_index=False).agg({"销售数量": "sum", "退货数量": "sum", "销售含税金额": "sum"})
summary = ps.merge(st_sum, on="商品编号", how="left").merge(sa_sum, on="商品编号", how="left")
for c in ["库存数量", "批次数", "销售数量", "退货数量", "销售含税金额"]:
    summary[c] = summary[c].fillna(0)
summary["库存数量"] = summary["库存数量"].round(2)
summary["销售含税金额"] = summary["销售含税金额"].round(2)

out = r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\美渡耗材批次库存与10月销售_2026-11-06.xlsx"
with pd.ExcelWriter(out, engine="openpyxl") as w:
    note = pd.DataFrame({"对账说明": [
        "账套：美渡（MD2025），查询时间 2026-11-06 08:40",
        "商品范围：商品字典中分类为耗材的全部末级商品，共 3 大类：丹麦雷度米特医疗设备有限公司耗材、普通耗材、急救设备耗材",
        "批次库存来源：GoodsStocks 表（商品×批号×仓库），仅列示库存数量≠0 的批次；效期字段为 ValidityPeriod",
        "10月销售口径：2026-10-01 ~ 2026-10-31 销售出库单（XS, BillType=11），按明细批号(jobnumber)汇总；不含草稿单",
        "退货数量：2026年10月销售退货单（XT, BillType=45）按批号列示，未从销售数量中扣减",
        "批号为空的销售/库存记录统一显示为\"(无批次)\"",
        "库存金额 = 批次数量×批次成本单价（含税口径以系统为准）",
    ]})
    note.to_excel(w, sheet_name="对账说明", index=False)
    summary.to_excel(w, sheet_name="商品汇总", index=False)
    stock.to_excel(w, sheet_name="批次库存明细", index=False)
    sale.to_excel(w, sheet_name="10月批次销售", index=False)

print("\n=== 商品汇总（有库存或有销售）===")
nz = summary[(summary["库存数量"] != 0) | (summary["销售数量"] != 0) | (summary["退货数量"] != 0)]
print(nz.to_string(index=False))
print("\n已生成:", out)
