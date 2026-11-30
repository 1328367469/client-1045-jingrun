# -*- coding: utf-8 -*-
"""S2 全量取数：D1-D6 + 行数/时间范围/空值率/异常值清单"""
import sys, os, pyodbc, json
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cfg

DB = cfg.DB
BASE_DAY = cfg.BASE_DAY_STR        # 统计基准日
CONN_S = cfg.conn_str()
MID = cfg.MID
os.makedirs(MID, exist_ok=True)
conn = pyodbc.connect(CONN_S, timeout=30)
print(cfg.summary())

# 耗材分类条件
CATE = "(pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')"

# ---------- D1 商品档案 ----------
D1_SQL = """
SELECT pt.Rec AS 商品内部ID, pt.UserCode AS 商品编码, pt.FullName AS 商品名称,
       pt.Standard AS 规格, pt.Type AS 型号, pt.typeId AS 分类ID, pt.ParId AS 父分类ID,
       pt.Unit1 AS 基本单位, pt.Unit2 AS 辅助单位, pt.TinyUnit AS 小包装单位,
       pt.TradeMark AS 商标, pt.ValidityDays AS 默认保质期天数,
       pt.StopSale AS 停售标志, pt.Status AS 状态, pt.deleted AS 删除标志,
       pt.if_tiny AS 是否小包装, pt.TinyRate AS 小包装系数, pt.UnitRate1 AS 换算系数1,
       CASE WHEN pt.ValidityDays>0 THEN 1 ELSE 0 END AS 效期管理标志,
       pt.BeforeStopDays AS 近效期停售天数, pt.UsefulLifeDay AS 有效期天数, pt.Comment AS 备注
FROM ptype pt
WHERE pt.sonnum=0 AND pt.deleted=0 AND %s
ORDER BY pt.UserCode
""" % CATE
d1 = pd.read_sql(D1_SQL, conn)

# ---------- D1b 分类路径 ----------
d1b = pd.read_sql("""
SELECT typeId, ParId, FullName, sonnum FROM ptype
WHERE typeId LIKE '00007%' OR typeId LIKE '00008%' OR typeId LIKE '00012%'
ORDER BY typeId""", conn)

# ---------- D2 批次库存 ----------
D2_SQL = """
SELECT pt.UserCode AS 商品编码, pt.FullName AS 商品名称, pt.Standard AS 规格,
       gs.JobNumber AS 批号, gs.OutFactoryDate AS 生产日期, gs.ValidityPeriod AS 有效期至,
       DATEDIFF(day, '%s', gs.ValidityPeriod) AS 剩余效期天数,
       gs.Qty AS 批次库存数量, gs.TinyQty AS 辅数量, gs.Price AS 批次单价,
       gs.Total AS 批次金额, gs.intime AS 入库日期,
       gs.KRec AS 仓库编码, ISNULL(NULLIF(LTRIM(RTRIM(s.Name)),''), '仓'+CONVERT(varchar,s.UserCode)) AS 仓库名称,
       gs.ProviderId AS 供应商ID, gs.StopUse AS 停用标志
FROM GoodsStocks gs
JOIN ptype pt ON gs.PRec=pt.Rec
LEFT JOIN Stock s ON gs.KRec=s.Rec
WHERE pt.deleted=0 AND %s
ORDER BY pt.UserCode, gs.ValidityPeriod, gs.JobNumber
""" % (BASE_DAY, CATE)
d2 = pd.read_sql(D2_SQL, conn)

# ---------- D3 销售/出库明细（近12个月 + 退货） ----------
D3_SQL = """
SELECT bi.BillCode AS 单据号, bi.BillDate AS 单据日期, bi.BillType AS 单据类型,
       CASE bi.BillType WHEN 11 THEN '销售出库' WHEN 45 THEN '销售退货' ELSE CAST(bi.BillType AS varchar) END AS 单据类型名,
       bi.IFChecked AS 已审核标志, bi.RedWord AS 红冲标志, bi.draft AS 草稿标志,
       bt.UserCode AS 客户编码, bt.FullName AS 客户名称,
       pt.UserCode AS 商品编码, pt.FullName AS 商品名称, pt.Standard AS 规格,
       LTRIM(RTRIM(ISNULL(sb.jobnumber,''))) AS 批号,
       sb.Qty AS 数量, sb.Unit AS 单位编码, sb.UnitRate AS 单位换算率,
       sb.KRec AS 仓库编码, ISNULL(NULLIF(LTRIM(RTRIM(s.Name)),''), '仓'+CONVERT(varchar,s.UserCode)) AS 仓库名称,
       sb.SalePrice AS 单价, sb.TaxPrice AS 含税单价, sb.TaxTotal AS 含税金额,
       sb.ValidityPeriod AS 明细效期
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID=bi.BillID
JOIN ptype pt ON sb.PRec=pt.Rec
LEFT JOIN btype bt ON bi.BRec=bt.Rec
LEFT JOIN Stock s ON sb.KRec=s.Rec
WHERE pt.deleted=0 AND %s
  AND bi.BillType IN (11,45) AND bi.draft=0
  AND bi.BillDate>='%s' AND bi.BillDate<'%s'
ORDER BY bi.BillDate
""" % (CATE, cfg.M12_START_STR, cfg.BASE_END_STR)
d3 = pd.read_sql(D3_SQL, conn)

# ---------- D4 客户/医院档案 ----------
D4_SQL = """
SELECT bt.UserCode AS 客户编码, bt.FullName AS 客户名称, bt.deleted AS 删除标志,
       bt.StopSale AS 停售标志, bt.Area AS 区域码, bt.Tel AS 电话, bt.Address AS 地址
FROM btype bt
WHERE bt.UserCode IN (SELECT DISTINCT bi.BRec FROM BillIndex bi WHERE bi.BillType=11 AND bi.draft=0)
""" 
try:
    d4 = pd.read_sql(D4_SQL.replace("bt.UserCode IN (SELECT DISTINCT bi.BRec", "bt.Rec IN (SELECT DISTINCT bi.BRec"), conn)
except Exception as e:
    print("D4 err", e); d4 = pd.DataFrame()
d4 = pd.read_sql("""
SELECT bt.UserCode AS 客户编码, bt.FullName AS 客户名称, bt.deleted AS 删除标志,
       bt.StopSale AS 停售标志, bt.Area AS 区域码, bt.Tel AS 电话, bt.Address AS 地址
FROM btype bt WHERE bt.deleted=0 AND bt.UserCode IS NOT NULL AND bt.UserCode<>''
ORDER BY bt.UserCode""", conn)

# ---------- D6 采购在途 ----------
D6_SQL = """
SELECT oi.Billcode AS 采购订单号, oi.BillDate AS 订单日期, oi.ReachDate AS 预计到货日期,
       CASE oi.billtype WHEN 300 THEN 'XD采购订单' WHEN 301 THEN 'JD采购订单' ELSE CAST(oi.billtype AS varchar) END AS 订单类型,
       oi.checked AS 审核标志, oi.BillOver AS 关闭标志,
       bt.FullName AS 供应商,
       pt.UserCode AS 商品编码, pt.FullName AS 商品名称, pt.Standard AS 规格,
       ob.qty AS 订购数量, ob.ReachQty AS 已到货数量, (ob.qty-ob.ReachQty) AS 在途数量
FROM OrderIndex oi
JOIN OrderBill ob ON oi.BillID=ob.BillID
JOIN ptype pt ON ob.PRec=pt.Rec
LEFT JOIN btype bt ON oi.BRec=bt.Rec
WHERE pt.deleted=0 AND %s AND ob.qty>ob.ReachQty
ORDER BY oi.ReachDate
""" % CATE
d6 = pd.read_sql(D6_SQL, conn)

conn.close()

# 存中间数据
for name, df in [("D1", d1), ("D1b", d1b), ("D2", d2), ("D3", d3), ("D4", d4), ("D6", d6)]:
    df.to_pickle(os.path.join(MID, name + ".pkl"))

# ---------- 质量报告 ----------
print("=" * 70)
print("S2 取数结果")
print("=" * 70)
def rng(df, col):
    s = pd.to_datetime(df[col], errors="coerce")
    s = s.dropna()
    return ("%s ~ %s" % (s.min(), s.max())) if len(s) else "无"

tbl = [
    ("D1 商品档案(耗材)", d1, ""),
    ("D1b 分类节点", d1b, ""),
    ("D2 批次库存", d2, ""),
    ("D3 销售/退货明细", d3, "单据日期"),
    ("D4 往来单位", d4, ""),
    ("D6 采购在途", d6, "订单日期"),
]
for n, df, tc in tbl:
    print("%-22s 行数=%-6d 列数=%-3d %s" % (n, len(df), df.shape[1], ("日期范围: " + rng(df, tc)) if tc else ""))

print("\n--- 空值率 >0 的字段 ---")
for n, df, tc in tbl:
    if len(df) == 0: continue
    nul = (df.isna() | (df.astype(str) == "")).sum()
    nul = nul[nul > 0]
    if len(nul):
        print(" [%s]" % n)
        for c, v in nul.items():
            print("    %-20s 空值 %5d / %5d = %5.1f%%" % (c, v, len(df), 100.0*v/len(df)))

print("\n--- D2 剩余效期分层 ---")
if len(d2):
    sv = pd.to_numeric(d2["剩余效期天数"], errors="coerce")
    bins = [(-99999, -1, "已过期"), (0, 30, "≤30天"), (31, 60, "31-60天"),
            (61, 90, "61-90天"), (91, 180, "91-180天"), (181, 99999, ">180天")]
    for lo, hi, lab in bins:
        sub = d2[(sv >= lo) & (sv <= hi)]
        print("  %-10s 批次数=%-4d 库存量=%10.2f 金额=%14.2f" % (lab, len(sub), sub["批次库存数量"].sum(), sub["批次金额"].sum()))
    print("  效期为空: 批次数=%d 库存量=%.2f" % (d2["有效期至"].isna().sum(), d2.loc[d2["有效期至"].isna(), "批次库存数量"].sum()))
    print("  库存<=0 的批次行数: %d" % (d2["批次库存数量"] <= 0).sum())
    print("  库存合计: %.2f" % d2["批次库存数量"].sum())

print("\n--- D3 单据类型分布 ---")
if len(d3):
    print(d3.groupby(["单据类型名"]).agg(行数=("数量", "size"), 数量=("数量", "sum"), 金额=("含税金额", "sum")).to_string())
    print("  未审核行数: %d" % (d3["已审核标志"] == 0).sum())
    print("  红冲行数: %d" % (d3["红冲标志"] == 0).sum() if "红冲标志" in d3 else 0)
    print("  批号为空行数: %d (%.1f%%)" % ((d3["批号"] == "").sum(), 100.0*(d3["批号"] == "").sum()/len(d3)))
    print("  单位换算率非1行数: %d" % (d3["单位换算率"] != 1).sum())
    print("  含税金额<=0 行数: %d" % (d3["含税金额"] <= 0).sum())
    print("  数量<=0 行数: %d" % (d3["数量"] <= 0).sum())

print("\n--- D6 在途汇总 ---")
if len(d6):
    print(d6.groupby(["商品编码", "商品名称", "规格"]).agg(在途=("在途数量", "sum"), 订单数=("采购订单号", "nunique")).to_string())

print("\n完成，中间数据已存至", MID)
