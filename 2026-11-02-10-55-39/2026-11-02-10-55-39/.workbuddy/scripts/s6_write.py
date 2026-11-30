# -*- coding: utf-8 -*-
"""用 xlsxwriter 渲染 SHEETS.pkl → 12 页签 Excel"""
import sys, os, pickle
import numpy as np
import pandas as pd
import xlsxwriter
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cfg

MID = cfg.MID
OUT = cfg.OUT_PATH
D = pickle.load(open(os.path.join(MID, "SHEETS.pkl"), "rb"))
SHEETS, s1a, s1b = D["sheets"], D["s1a"], D["s1b"]

FN = "微软雅黑"
wb = xlsxwriter.Workbook(OUT, {"strings_to_numbers": False, "nan_inf_to_errors": True})
B = {"font_name": FN, "font_size": 9, "border": 1, "border_color": "#D9D9D9", "valign": "vcenter"}
fmt_hdr = wb.add_format({**B, "bold": True, "font_color": "#FFFFFF", "bg_color": "#1F4E79",
                         "align": "center", "text_wrap": True})
fmt_body = wb.add_format({**B, "text_wrap": False})
fmt_wrap = wb.add_format({**B, "text_wrap": True})
fmt_num = wb.add_format({**B, "num_format": "#,##0.####", "align": "right"})
fmt_title = wb.add_format({"font_name": FN, "font_size": 11, "bold": True, "font_color": "#1F4E79",
                           "bg_color": "#DDEBF7", "border": 1, "border_color": "#9DC3E6"})
f_bad = wb.add_format({"bg_color": "#FFC7CE"})
f_warn = wb.add_format({"bg_color": "#FFEB9C"})
f_ok = wb.add_format({"bg_color": "#C6EFCE"})

def cell(v):
    if v is None:
        return None
    if isinstance(v, float) and (np.isnan(v) or np.isinf(v)):
        return None
    if isinstance(v, (np.floating, np.integer)):
        v = v.item()
    if isinstance(v, (pd.Timestamp,)):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and v != v:
        return None
    return v

def write_df(ws, df, r0, widths=None, wrap_cols=(), start_col=0):
    ncol = df.shape[1]
    for j, c in enumerate(df.columns):
        ws.write_string(r0, start_col + j, str(c), fmt_hdr)
    ws.set_row(r0, 30)
    for i in range(len(df)):
        row = df.iloc[i]
        for j in range(ncol):
            v = cell(row.iloc[j])
            col = start_col + j
            if v is None or (isinstance(v, str) and v == ""):
                ws.write_blank(i + r0 + 1, col, None, fmt_body)
            elif isinstance(v, (int, float, bool)):
                ws.write_number(i + r0 + 1, col, float(v), fmt_num)
            else:
                s = str(v)
                if len(s) > 32000:
                    s = s[:32000]
                ws.write_string(i + r0 + 1, col, s, fmt_wrap if j in wrap_cols else fmt_body)
    # 宽度
    for j, c in enumerate(df.columns):
        col = start_col + j
        if widths and j < len(widths):
            w = widths[j]
        else:
            base = len(str(c)) * 1.9 + 2
            sample = df.iloc[:300, j].astype(str)
            mx = sample.str.len().quantile(0.92) if len(sample) else 8
            w = max(base, min(44, mx * 1.35 + 4), 9)
        ws.set_column(col, col, w)
    return r0 + 1 + len(df) + 1

for name, obj, widths in SHEETS:
    ws = wb.add_worksheet(name[:31])
    ws.freeze_panes(1, 0)
    r = 0
    if isinstance(obj, list):
        for title, df in obj:
            ws.merge_range(r, 0, r, max(df.shape[1] - 1, 3), "▍" + title, fmt_title)
            r += 1
            r = write_df(ws, df, r, None)
    else:
        if name.startswith("④S1"):
            r = write_df(ws, obj, r, widths, wrap_cols=(1,))
            ws.merge_range(r, 0, r, 7, "▍S1-1 该商品该医院 2026-10 销售明细（逐批号）", fmt_title)
            r += 1
            r = write_df(ws, s1a, r, None)
            ws.merge_range(r, 0, r, 7, "▍S1-2 该商品当前批次库存（含效期与剩余天数）", fmt_title)
            r += 1
            r = write_df(ws, s1b, r, [10, 28, 12, 12, 11, 11, 10, 10, 10, 10, 10, 11, 10, 11])
        else:
            r = write_df(ws, obj, r, widths)
    ws.autofilter(0, 0, 0, 0)

# ---------- 条件格式 ----------
def cf(ws, rng, formula, fmt):
    ws.conditional_format(rng, {"type": "formula", "criteria": formula, "format": fmt})

def rng(ws, c1, c2, nrow):
    return "%s2:%s%d" % (c1, c2, nrow)

# ①口径：待确认高亮
ws = wb.get_worksheet_by_name("①口径与假设说明")
cf(ws, "A2:D200", '=$A2="待确认"', f_warn)

# ②字段映射：✗ 红、△/※ 黄
ws = wb.get_worksheet_by_name("②字段映射表")
cf(ws, "E2:E100", '=LEFT($E2,1)="✗"', f_bad)
cf(ws, "E2:E100", '=OR(LEFT($E2,1)="△",LEFT($E2,1)="※")', f_warn)

# ⑤D1-D6：无（分块表，不适合整行公式）

# ⑥近效期：过期红、30天内黄
ws = wb.get_worksheet_by_name("⑥近效期批次清单")
cf(ws, "Q2:Q200", '=OR($I2="已过期",$I2="效期缺失")', f_bad)
cf(ws, "Q2:Q200", '=OR($I2="≤30天",$I2="31-60天")', f_warn)

# ⑧需求A：风险红
ws = wb.get_worksheet_by_name("⑧需求A_分配建议矩阵")
cf(ws, "A2:O300", '=OR(ISNUMBER(SEARCH("无法",$O2)),ISNUMBER(SEARCH("禁止",$O2)),ISNUMBER(SEARCH("未能分配",$I2)))', f_bad)
cf(ws, "A2:O300", '=ISNUMBER(SEARCH("紧急",$O2))', f_warn)

# ⑨需求B：有订货量绿色，放量提示黄
ws = wb.get_worksheet_by_name("⑨需求B_建议订货量")
cols = None
cf(ws, "W2:W60", '=$W2>0', f_ok)
cf(ws, "A2:AE60", '=LEN($Y2)>0', f_warn)

# ⑩异常：不通过红
ws = wb.get_worksheet_by_name("⑩异常与校验")
cf(ws, "A2:F200", '=$E2="不通过"', f_bad)
cf(ws, "A2:F200", '=OR($E2="需核实",$E2="参考项")', f_warn)

wb.close()
print("已生成:", OUT, os.path.getsize(OUT) // 1024, "KB")

# 回读校验
from openpyxl import load_workbook
wb2 = load_workbook(OUT, read_only=True)
print("页签 %d 个:" % len(wb2.sheetnames))
for s in wb2.sheetnames:
    print("  -", s, wb2[s].max_row - 1, "行")
wb2.close()
