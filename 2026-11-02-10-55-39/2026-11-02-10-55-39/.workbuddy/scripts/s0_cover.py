# -*- coding: utf-8 -*-
"""S0-2：检查 D1-D6 候选表的字段是否齐备（存在性清单）"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=20)
cur = conn.cursor()

def cols_of(tbl):
    cur.execute("""SELECT c.name FROM sys.columns c
                   WHERE c.object_id = OBJECT_ID(?) ORDER BY c.column_id""", [tbl])
    return [x[0] for x in cur.fetchall()]

TARGET = {
 "D1 商品字典": ("ptype", ["UserCode","FullName","Standard","Type","PtypeClassid","Unit1","Unit2","UnitRate1",
                        "TypeStatus","Status","StopSale","deleted","ValidityDays","UsefulLifeDay","if_tiny","TinyRate","TinyUnit","TradeMark"]),
 "D2 批次库存": ("GoodsStocks", ["PRec","KRec","GRec","JobNumber","OutFactoryDate","ValidityPeriod","Qty","TinyQty",
                            "Price","Total","intime","StopUse","ProviderId","StockUniqueid"]),
 "D3 销售/出库明细": ("SaleBill", ["BillID","PRec","KRec","GRec","Qty","unit","UnitRate","SalePrice","TaxTotal","jobnumber"]),
 "D3 单据头": ("BillIndex", ["BillID","BillCode","BillDate","BillType","BRec","ERec","KRec","IFChecked","RedWord","IsRedWordNew","draft","BillStatus","totalqty","totalmoney"]),
 "D4 医院档案": ("btype", ["Rec","UserCode","FullName","Name","Area","deleted","StopSale","AddDate","Comment"]),
 "D5 库存上下限": ("UpperLowLimit", None),
 "D6 采购/订单": ("OrderBill", None),
 "库存表(仓库)": ("Stock", ["Rec","Name","UserCode"]),
 "SN序列号": ("SNList", ["SN","Prec","Status","JobNumber","KRec","GRec","BRec","ValidityPeriod"]),
}
for label, (tbl, need) in TARGET.items():
    have = cols_of(tbl)
    print("=" * 8, label, "->", tbl, "(%d列)" % len(have))
    if need:
        for n in need:
            print("   %-18s %s" % (n, "√ 有" if n in have else "✗ 无"))
    else:
        print("   全字段:", ", ".join(have))
    print()

# OrderBill 明细？OrderIndex？
for t in ["OrderIndex", "OrderBill", "OrderTemp"]:
    h = cols_of(t)
    print("--- %s (%d列): %s" % (t, len(h), ", ".join(h)))
conn.close()
