# -*- coding: utf-8 -*-
"""
2026-10 美渡(MD2025)出库 vs 三家账套入库 逐商品对比
匹配规则：先按 商品名称+规格+单位 精确匹配，未匹配的按规格（唯一时）匹配
"""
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
CUST = {"JRZL": "%景润智疗科技有限公司%", "JRHY": "%景润汇元科技有限公司%", "THZH": "%天泓众合医疗科技有限公司%"}

OUT_SQL = """
SELECT pt.UserCode AS 出库方编码, pt.FullName AS 商品, pt.Standard AS 规格, pt.Unit1 AS 单位,
       SUM(sb.Qty) AS qty, SUM(sb.TaxTotal) AS amt, COUNT(DISTINCT bi.BillID) AS bills
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN btype bt ON bi.BRec = bt.Rec
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 11 AND bi.draft = 0 AND bt.FullName LIKE '%%%s%%'
GROUP BY pt.UserCode, pt.FullName, pt.Standard, pt.Unit1
"""
IN_SQL = """
SELECT pt.UserCode AS 入库方编码, pt.FullName AS 商品, pt.Standard AS 规格, pt.Unit1 AS 单位,
       SUM(sb.Qty) AS qty, SUM(sb.TaxTotal) AS amt, COUNT(DISTINCT bi.BillID) AS bills
FROM BuyBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN btype bt ON bi.BRec = bt.Rec
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 34 AND bi.draft = 0 AND bt.FullName = '陕西美渡实业有限公司'
GROUP BY pt.UserCode, pt.FullName, pt.Standard, pt.Unit1
"""
# 补充核查：对方账套 11月至今的入库（跨月在途）、10月采购退货
IN_NOV_SQL = IN_SQL.replace("2026-10-01' AND bi.BillDate < '2026-11-01", "2026-11-01' AND bi.BillDate < '2026-12-01")
RET_SQL = """
SELECT pt.FullName AS 商品, pt.Standard AS 规格, pt.Unit1 AS 单位, SUM(sb.Qty) AS qty
FROM BuyBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN btype bt ON bi.BRec = bt.Rec
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 6 AND bi.draft = 0 AND bt.FullName = '陕西美渡实业有限公司'
GROUP BY pt.FullName, pt.Standard, pt.Unit1
"""
# 补充核查：美渡 9月出库、10月销售退货(45, XT) 对方退回
OUT_SEP_SQL = OUT_SQL.replace("2026-10-01' AND bi.BillDate < '2026-11-01", "2026-09-01' AND bi.BillDate < '2026-10-01")
XT_SQL = """
SELECT bt.FullName AS 客户, pt.FullName AS 商品, pt.Standard AS 规格, SUM(sb.Qty) AS qty
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN btype bt ON bi.BRec = bt.Rec
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 45 AND bi.draft = 0
  AND (bt.FullName LIKE '%%景润智疗%%' OR bt.FullName LIKE '%%景润汇元%%' OR bt.FullName LIKE '%%天泓众合%%')
GROUP BY bt.FullName, pt.FullName, pt.Standard
"""

results = []
notes_all = []
for db, label in MAP:
    out = qdf("MD2025", OUT_SQL % CUST[db])
    inn = qdf(db, IN_SQL)
    inn_nov = qdf(db, IN_NOV_SQL)
    ret = qdf(db, RET_SQL)
    out_sep = qdf("MD2025", OUT_SEP_SQL % CUST[db])

    out = out.fillna({"规格": "", "单位": ""})
    inn = inn.fillna({"规格": "", "单位": ""})
    out["key"] = out["商品"] + "|" + out["规格"] + "|" + out["单位"]
    inn["key"] = inn["商品"] + "|" + inn["规格"] + "|" + inn["单位"]

    used_in = set()
    rows = []
    # 1. 精确匹配
    for _, r in out.iterrows():
        m = inn[inn["key"] == r["key"]]
        if len(m):
            i = m.iloc[0]
            used_in.add(i["key"])
            rows.append((r, i, "精确匹配"))
        else:
            rows.append((r, None, None))
    # 2. 未匹配的按规格匹配（双方剩余项中规格唯一）
    out_left = [t for t in rows if t[2] is None]
    inn_left = inn[~inn["key"].isin(used_in)]
    final_rows = [t for t in rows if t[2] is not None]  # 保留精确匹配
    matched_keys = set()
    for r, _, _ in out_left:
        m = inn_left[(inn_left["规格"] == r["规格"]) & (~inn_left["key"].isin(matched_keys))] if r["规格"] else pd.DataFrame()
        if len(m) == 1:
            i = m.iloc[0]
            matched_keys.add(i["key"])
            final_rows.append((r, i, "按规格匹配(名称不同)"))
        else:
            final_rows.append((r, None, None))
    # 3. 入库剩余项
    in_rest = inn_left[~inn_left["key"].isin(matched_keys)]

    for r, i, how in final_rows:
        if i is not None:
            note = ""
            if how.startswith("按规格"):
                note = "对方档案名称不同:%s" % i["商品"]
            ret_m = ret[ret["规格"] == r["规格"]]["qty"].sum() if len(ret) and r["规格"] else 0
            if ret_m > 0:
                note += "; 对方10月已采购退货%s(净入库%s)" % (ret_m, i["qty"] - ret_m)
            if abs(r["qty"] - i["qty"]) > 0.001:
                # 查跨月在途
                nov = inn_nov[inn_nov["规格"] == r["规格"]]["qty"].sum() if r["规格"] else 0
                if nov > 0:
                    note += "; 11月至今已入库%s(跨月在途)" % nov
            results.append({
                "账套": label, "商品": r["商品"], "规格": r["规格"], "单位": r["单位"],
                "美渡出库数量": r["qty"], "对方入库数量": i["qty"],
                "差异(出库-入库)": round(r["qty"] - i["qty"], 2),
                "是否一致": "一致" if abs(r["qty"] - i["qty"]) < 0.001 else "不一致",
                "备注": note})
        else:
            results.append({
                "账套": label, "商品": r["商品"], "规格": r["规格"], "单位": r["单位"],
                "美渡出库数量": r["qty"], "对方入库数量": 0,
                "差异(出库-入库)": r["qty"], "是否一致": "不一致",
                "备注": "对方账套10月无此商品入库"})
    for _, i in in_rest.iterrows():
        sep_hit = out_sep[out_sep["商品"] == i["商品"]] if len(out_sep) else pd.DataFrame()
        note = "美渡10月未出库此商品"
        if len(sep_hit):
            note += "; 美渡9月曾出库%s(或为跨月入库)" % sep_hit["qty"].sum()
        ret_i = ret[ret["规格"] == i["规格"]]["qty"].sum() if len(ret) and i["规格"] else 0
        if ret_i > 0:
            note += "; 对方10月已采购退货%s(净入库%s)" % (ret_i, i["qty"] - ret_i)
        results.append({
            "账套": label, "商品": i["商品"], "规格": i["规格"], "单位": i["单位"],
            "美渡出库数量": 0, "对方入库数量": i["qty"],
            "差异(出库-入库)": -i["qty"], "是否一致": "不一致",
            "备注": note})

df = pd.DataFrame(results)
# 10月采购退货汇总备注
ret_all = qdf("MD2025", XT_SQL)  # 美渡10月收到的三方销售退货
print("=== 美渡10月收到三方销售退货(XT) ===")
print(ret_all.to_string(index=False) if len(ret_all) else "无")

out_path = r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\美渡出库与三家账套入库对比_2026年10月.xlsx"
with pd.ExcelWriter(out_path, engine="openpyxl") as w:
    note = pd.DataFrame({"对账说明": [
        "对比范围：美渡账套(MD2025)2026年10月销售出库单(XS, BillType=11)中，客户为陕西景润智疗/景润汇元/天泓众合三家的出库数量",
        "对应入库：景润智疗(JRZL)/景润汇元(JRHY)/天泓众合(THZH)账套2026年10月进货单(JH, BillType=34)中，供应商为陕西美渡实业有限公司的入库数量",
        "商品匹配规则：先按 商品名称+规格+单位 精确匹配；名称不同的按规格（双方唯一）匹配并在备注中说明",
        "是否一致 = 美渡出库数量 = 对方入库数量；差异 = 出库数量 − 入库数量",
        "第三方供应商入库（如THZH的杭州优思达19支）不属于美渡出库对应范围，未纳入对比",
        "退货情况：景润汇元账套10月有两张采购退货单(JT20261012000023退946-059×1、JT20261029000025退945-810×2)；美渡账套对应收到销售退货(XT)945-810×2；天泓众合、景润智疗10月无退货",
        "生成时间：2026-11-03 09:40",
    ]})
    note.to_excel(w, sheet_name="对账说明", index=False)
    df.to_excel(w, sheet_name="对比明细", index=False)
    # 各账套小结
    summ = df.groupby("账套", as_index=False).agg(
        商品数=("商品", "count"), 美渡出库合计=("美渡出库数量", "sum"),
        对方入库合计=("对方入库数量", "sum"), 差异合计=("差异(出库-入库)", "sum"))
    summ["一致性结论"] = summ.apply(
        lambda r: "全部一致" if abs(r["差异合计"]) < 0.001 and r["商品数"] == df[df["账套"] == r["账套"]]["是否一致"].eq("一致").sum()
        else ("数量一致(商品有增减)" if abs(r["差异合计"]) < 0.001 else "存在差异"), axis=1)
    summ.to_excel(w, sheet_name="各账套小结", index=False)

print("\n=== 各账套小结 ===")
print(summ.to_string(index=False))
print("\n=== 不一致明细 ===")
bad = df[df["是否一致"] == "不一致"]
print(bad.to_string(index=False) if len(bad) else "全部一致")
print("\n已生成:", out_path)
