# -*- coding: utf-8 -*-
"""
统计 2026年9月/10月 各账套出库数据（销售出库单 BillType=11）
按 账套+医院+耗材 汇总，计算增减量，输出 Excel 报告
"""
import sys, pyodbc
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

DBS = ["MD2025", "JRHY", "THZH", "JRZL"]   # 出库数据所在账套（JRZL兜底检查，无医院客户则为空）
DB_LABEL = {"MD2025": "美渡", "JRHY": "景润汇元", "THZH": "天泓众合", "JRZL": "景润智疗"}
CONN = ("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;")

SQL = """
SELECT
    bt.FullName            AS 医院,
    pt.FullName            AS 耗材,
    pt.Standard            AS 规格,
    pt.Unit1               AS 单位,
    sb.Qty                 AS 数量,
    sb.TaxTotal            AS 含税金额,
    bi.BillDate            AS 单据日期,
    bi.BillCode            AS 单据编号,
    bi.RedWord             AS 红字
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN btype bt ON bi.BRec = bt.Rec
JOIN ptype pt ON sb.PRec = pt.Rec
WHERE bi.BillDate >= '2026-09-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 11 AND bi.draft = 0
  AND bt.FullName LIKE '%%医院%%'
"""

frames = []
for dbname in DBS:
    conn = pyodbc.connect(CONN % dbname, timeout=15)
    df = pd.read_sql(SQL, conn)
    conn.close()
    if len(df):
        df.insert(0, "账套", DB_LABEL[dbname])
        # 红字单数量为负处理（本数据无红字，兜底）
        df["数量"] = df.apply(lambda r: -r["数量"] if r["红字"] else r["数量"], axis=1)
        frames.append(df)
        print("%s(%s): %d 行明细" % (DB_LABEL[dbname], dbname, len(df)))
    else:
        print("%s(%s): 无医院出库明细" % (DB_LABEL[dbname], dbname))

all_df = pd.concat(frames, ignore_index=True)
all_df["月份"] = all_df["单据日期"].apply(lambda d: "2026-09" if d.month == 9 else "2026-10")
all_df["单据日期"] = all_df["单据日期"].apply(lambda d: d.strftime("%Y-%m-%d %H:%M"))

# ---------- 月度汇总：账套+医院+耗材 ----------
g = all_df.groupby(["账套", "医院", "耗材", "规格", "单位"], as_index=False).agg(
    数量=("数量", "sum"), 含税金额=("含税金额", "sum"))
g["含税金额"] = g["含税金额"].round(2)

sep = g[all_df.groupby(["账套", "医院", "耗材", "规格", "单位"]).agg(月份=("月份", "min")).values.flatten() != None]  # placeholder
# 更直接：透视两月
piv_qty = all_df.pivot_table(index=["账套", "医院", "耗材", "规格", "单位"], columns="月份",
                             values="数量", aggfunc="sum").fillna(0)
piv_amt = all_df.pivot_table(index=["账套", "医院", "耗材", "规格", "单位"], columns="月份",
                             values="含税金额", aggfunc="sum").fillna(0)
for col in ["2026-09", "2026-10"]:
    if col not in piv_qty.columns:
        piv_qty[col] = 0.0
    if col not in piv_amt.columns:
        piv_amt[col] = 0.0

detail = piv_qty.rename(columns={"2026-09": "9月出库数量", "2026-10": "10月出库数量"}).reset_index()
detail["9月出库数量"] = detail["9月出库数量"].round(2)
detail["10月出库数量"] = detail["10月出库数量"].round(2)
detail["数量增减"] = (detail["10月出库数量"] - detail["9月出库数量"]).round(2)
detail["增减率"] = detail.apply(
    lambda r: round((r["数量增减"] / r["9月出库数量"]) * 100, 1) if r["9月出库数量"] > 0
    else (None if r["9月出库数量"] == r["10月出库数量"] else "新增"), axis=1)
amt9 = piv_amt["2026-09"].round(2).reset_index().rename(columns={"2026-09": "9月含税金额"})
amt10 = piv_amt["2026-10"].round(2).reset_index().rename(columns={"2026-10": "10月含税金额"})
detail = detail.merge(amt9, on=["账套", "医院", "耗材", "规格", "单位"], how="left")
detail = detail.merge(amt10, on=["账套", "医院", "耗材", "规格", "单位"], how="left")
detail["金额增减"] = (detail["10月含税金额"] - detail["9月含税金额"]).round(2)
detail["增减方向"] = detail["数量增减"].apply(
    lambda v: "↑增加" if v > 0 else ("↓减少" if v < 0 else "—持平"))
detail = detail.sort_values(["医院", "数量增减"], ascending=[True, False])

# 各医院月度汇总
hosp = all_df.pivot_table(index=["账套", "医院"], columns="月份", values="含税金额",
                          aggfunc="sum").fillna(0).round(2).reset_index()
hosp = hosp.rename(columns={"2026-09": "9月含税金额", "2026-10": "10月含税金额"})
hospq = all_df.pivot_table(index=["账套", "医院"], columns="月份", values="数量",
                           aggfunc="sum").fillna(0).round(2).reset_index()
hospq.columns.name = None
hospq = hospq.rename(columns={"2026-09": "9月出库数量", "2026-10": "10月出库数量"})
hosp = hosp.merge(hospq, on=["账套", "医院"], how="left")
hosp["金额增减"] = (hosp["10月含税金额"] - hosp["9月含税金额"]).round(2)

# 耗材维度汇总
mat = detail.groupby(["耗材", "规格", "单位"], as_index=False).agg(
    {"9月出库数量": "sum", "10月出库数量": "sum", "数量增减": "sum",
     "9月含税金额": "sum", "10月含税金额": "sum", "金额增减": "sum"}).round(2)
mat = mat.sort_values("数量增减", ascending=False)

# ---------- 写 Excel ----------
out = r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\千方百剂出库分析_2026年9-10月.xlsx"
with pd.ExcelWriter(out, engine="openpyxl") as w:
    note = pd.DataFrame({
        "对账说明": [
            "数据来源：千方百剂器械管理系统（本机 SQL Server 2008 R2，实例 SQL2008，端口 55180）",
            "账套范围：MD2025(美渡)、JRHY(景润汇元)、THZH(天泓众合)、JRZL(景润智疗，无医院直销)",
            "统计口径：销售出库单（BillType=11，XS 前缀），不含草稿单；采购退货/销售退货等其他单据类型未计入",
            "医院范围：客户名称含\"医院\"的往来单位",
            "9月统计区间：2026-09-01 00:00 ~ 2026-09-30 24:00（按单据日期 BillDate）",
            "10月统计区间：2026-10-01 00:00 ~ 2026-10-31 24:00（按单据日期 BillDate）",
            "数量字段：明细表 Qty 汇总；金额字段：明细含税金额 TaxTotal 汇总（单位：元）",
            "增减量 = 10月出库数量 − 9月出库数量；增减率为空表示该耗材9月未出库（10月新增）",
            "红字（负向）单据已按负数计入；本次数据中无红字销售出库单",
            "生成时间：2026-11-03 09:15",
        ]})
    note.to_excel(w, sheet_name="对账说明", index=False)
    detail.to_excel(w, sheet_name="医院耗材增减明细", index=False)
    hosp.to_excel(w, sheet_name="各医院汇总", index=False)
    mat.to_excel(w, sheet_name="耗材汇总", index=False)
    all_df.to_excel(w, sheet_name="出库明细底稿", index=False)

print("\n已生成:", out)
print("\n=== 各医院月度汇总 ===")
print(hosp.to_string(index=False))
print("\n=== 耗材增减 TOP（按数量增减）===")
print(mat.head(15).to_string(index=False))
print("\n明细行数:", len(detail))
