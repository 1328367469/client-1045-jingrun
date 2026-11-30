# -*- coding: utf-8 -*-
"""查看各账套商品字典中含'耗材'的分类节点及商品数"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
CONN = "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;"

def q(db, sql, params=None):
    conn = pyodbc.connect(CONN % db, timeout=15)
    cur = conn.cursor()
    cur.execute(sql, params or [])
    rows = cur.fetchall()
    conn.close()
    return rows

for db in ["MD2025", "JRZL", "JRHY", "THZH"]:
    print("=" * 15, db, "=" * 15)
    # 分类节点（含"耗材"）
    nodes = q(db, "SELECT Rec, typeId, FullName, leveal, sonnum FROM ptype WHERE FullName LIKE '%%耗材%%' AND deleted=0 ORDER BY typeId")
    for n in nodes:
        print("  节点 Rec=%-5s typeId=%-12s L%s 子项%s | %s" % (n.Rec, n.typeId, n.leveal, n.sonnum, n.FullName))
    # 每个节点下的末级商品数（按 typeId 前缀）
    for n in nodes:
        if n.sonnum and n.sonnum > 0:
            cnt = q(db, "SELECT COUNT(*) FROM ptype WHERE ParId LIKE ? AND sonnum = 0 AND deleted = 0", [n.typeId + '%'])[0][0]
            print("    └─ %s 下末级商品 %d 个" % (n.FullName, cnt))
