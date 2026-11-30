# -*- coding: utf-8 -*-
"""探测其他账套：MD2025 / QFMASTER / JRHY / THZH 中的医院出库数据"""
import sys
import pyodbc
sys.stdout.reconfigure(encoding='utf-8')

def q(conn, sql, params=None):
    cur = conn.cursor()
    cur.execute(sql, params or [])
    return cur.fetchall()

for dbname in ["MD2025", "JRHY", "THZH"]:
    try:
        conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;" % dbname, timeout=15)
        print("=" * 15, dbname, "=" * 15)
        # 表数量
        n = q(conn, "SELECT COUNT(*) FROM sys.tables")[0][0]
        has_btype = q(conn, "SELECT COUNT(*) FROM sys.tables WHERE name IN ('btype','BillIndex','SaleBill')")
        print("  表数=%s  (btype/BillIndex/SaleBill 存在性=%s)" % (n, tuple(has_btype[0])))
        # 医院客户数
        try:
            rows = q(conn, "SELECT COUNT(*) FROM btype WHERE FullName LIKE '%%医院%%'")
            print("  含'医院'客户数 =", rows[0][0])
        except Exception as e:
            print("  btype 查询失败:", str(e)[:80])
        # 9-10月销售出库
        try:
            rows = q(conn, """
                SELECT bt.FullName, COUNT(*) AS bills, SUM(sb.Qty) AS qty, SUM(sb.TaxTotal) AS amt
                FROM SaleBill sb
                JOIN BillIndex bi ON sb.BillID = bi.BillID
                JOIN btype bt ON bi.BRec = bt.Rec
                WHERE bi.BillDate >= '2026-09-01' AND bi.BillDate < '2026-11-01'
                  AND bi.BillType = 11 AND bi.draft = 0
                GROUP BY bt.FullName ORDER BY amt DESC""")
            print("  9-10月销售出库客户（前10）:")
            for r in rows[:10]:
                print("    %-45s 单据%s 数量%s 金额%s" % (r.FullName[:45], r.bills, r.qty, r.amt))
        except Exception as e:
            print("  销售查询失败:", str(e)[:80])
        conn.close()
    except Exception as e:
        print(dbname, "连接失败:", str(e)[:100])
