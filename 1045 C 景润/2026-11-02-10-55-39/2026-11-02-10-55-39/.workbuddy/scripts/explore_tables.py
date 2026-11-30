# -*- coding: utf-8 -*-
"""探查出库相关表结构：SendBill / BillIndex / btype / ptype"""
import sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\.workbuddy\scripts")
import db
sys.stdout.reconfigure(encoding='utf-8')

for t in ["dbo.SendBill", "dbo.BillIndex", "dbo.btype", "dbo.ptype"]:
    print("=" * 20, t, "=" * 20)
    cols = db.columns(t)
    for name, typ, ln, nullable in cols:
        print("  %-25s %-15s len=%-6s null=%s" % (name, typ, ln, nullable))
