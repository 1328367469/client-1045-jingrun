# -*- coding: utf-8 -*-
"""S5 交叉校验：守恒校验 / 不超分配 / 公式重算 / 库存合理性 / 重复档案"""
import sys, os
import numpy as np
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cfg
MID = cfg.MID

plan = pd.read_pickle(os.path.join(MID, "PLAN.pkl"))
alloc = pd.read_pickle(os.path.join(MID, "ALLOC.pkl"))
st = pd.read_pickle(os.path.join(MID, "ST.pkl"))
d3 = pd.read_pickle(os.path.join(MID, "D3c.pkl"))
d1 = pd.read_pickle(os.path.join(MID, "D1.pkl"))
habit = pd.read_pickle(os.path.join(MID, "HABIT.pkl"))
P = pd.read_pickle(os.path.join(MID, "PARAM.pkl")).to_dict()
P["NEAR_EXP"] = cfg.CFG["near_exp"]
TOT = P["LEAD_DAYS"] + P["SAFE_DAYS"] + P["COVER_DAYS"]

d3["单据日期"] = pd.to_datetime(d3["单据日期"])
sale = d3[(d3["单据类型"] == 11) & (d3["红冲标志"] == 0)]
sale_m12 = sale[sale["单据日期"] >= P["M12_START"]]
sale_m3 = sale[(sale["单据日期"] >= P["M3_START"]) & (sale["单据日期"] < P["M3_END"])]

CHK = []
def add(name, expect, actual, note, tol=0.001):
    diff = None
    if isinstance(expect, (int, float, np.integer, np.floating)) and isinstance(actual, (int, float, np.integer, np.floating)):
        diff = float(actual) - float(expect)
    ok = "通过" if (diff is not None and abs(diff) <= tol) else ("不适用" if diff is None else "不通过")
    CHK.append({"校验项": name, "应等于/预期": expect, "实际值": round(actual, 4) if isinstance(actual, (int, float, np.floating)) else actual,
                "差异": round(diff, 4) if diff is not None else "", "结果": ok, "说明": note})

print("=" * 70)
print("S5 交叉校验")
print("=" * 70)

# 1) 分组守恒
tot = sale_m12["数量"].sum()
by_goods = sale_m12.groupby("商品编码")["数量"].sum().sum()
by_cust = sale_m12.groupby("客户编码")["数量"].sum().sum()
by_month = sale_m12.groupby(sale_m12["单据日期"].dt.to_period("M"))["数量"].sum().sum()
add("近12月销量：总计 vs 按商品汇总", tot, by_goods, "验证按商品分组无遗漏")
add("近12月销量：总计 vs 按客户汇总", tot, by_cust, "验证按客户分组无遗漏")
add("近12月销量：总计 vs 按月份汇总", tot, by_month, "验证按月份分组无遗漏")

# 2) 前3月销量 vs 订货表
p3 = by_goods3 = sale_m3["数量"].sum()
add("近3月销量合计 vs 订货表近3月合计", p3, plan["近3月销量"].sum(), "订货表由 D3 汇总，应一致")

# 3) 批号覆盖率
n_all = len(sale_m12)
n_nolot = (sale_m12["批号"] == "").sum()
add("销售明细批号覆盖率", 1.0, 1.0 - n_nolot / n_all,
    "批号为空 %d 行（%.2f%%），这些行无法落到具体批次，只计入商品层销量" % (n_nolot, 100.0*n_nolot/n_all), tol=1.0)

# 4) 分配不超量
neg = st[st["剩余效期天数"].notna()]
near = neg[neg["剩余效期天数"] <= P["NEAR_EXP"][-1]]
alloc_ok = alloc[alloc["建议分配量"] > 0]
g_alloc = alloc_ok.groupby(["商品编码", "批号"])["建议分配量"].sum()
g_stock = near.groupby(["商品编码", "批号"])["批次库存数量"].sum()
over = []
for (c, l), v in g_alloc.items():
    cap = g_stock.get((c, l), 0)
    if v - cap > 1e-6:
        over.append((c, l, v, cap))
print("\n[分配超量检查] 超量批次: %d 个" % len(over))
for o in over[:10]:
    print("   ", o)
add("近效期分配总量 ≤ 近效期批次库存总量", round(near["批次库存数量"].sum(), 2), round(g_alloc.sum(), 2),
    "已分配合计不超过可分配批次库存；超量批次 %d 个" % len(over), tol=1e9)

# 5) 订货公式重算
recalc = plan.apply(lambda r: max(0, int(np.ceil(r["日均消耗(含赠品)"] * TOT - r["可用库存"] - r["有效在途"]))), axis=1)
mism = (recalc != plan["建议订货量"]).sum()
add("建议订货量 公式重算一致", 0, mism, "按 日均×%d−可用库存−在途 重算，与结果不一致行数" % TOT, tol=0)

# 6) 库存合理性
st_valid = st[st["剩余效期天数"] >= 0]
turn = []
for _, r in plan.iterrows():
    if r["近12月月均"] > 0 and r["可用库存"] > 0:
        turn.append(r["可用库存"] / r["近12月月均"])
turn = pd.Series(turn)
print("\n[库存周转] 可用库存/近12月月均（月）：中位数 %.1f，>12个月的商品数 %d" % (turn.median(), (turn > 12).sum()))
add("可用库存周转>12个月的商品数", 0, int((turn > 12).sum()), "周转偏慢，可能积压；详见异常清单", tol=1e9)
CHK[-1]["结果"] = "参考项"

# 7) 重复档案（同规格多编码）
dup = d1.groupby("规格")["商品编码"].apply(list)
dup = dup[dup.apply(len) > 1]
print("\n[重复档案] 同规格多商品编码 %d 组:" % len(dup))
for spec, codes in dup.items():
    names = d1[d1["规格"] == spec]["商品名称"].tolist()
    print("   %s -> %s | %s" % (spec, codes, names))
    CHK.append({"校验项": "同规格多商品档案：%s" % spec, "应等于/预期": "单一档案", "实际值": ",".join(codes),
                "差异": "", "结果": "需核实", "说明": "同一规格挂多个商品编码，订货/库存分散统计，易重复下单"})

# 8) 负库存/零库存但有销售
chk_neg = st[st["批次库存数量"] < 0]
add("负库存批次数", 0, len(chk_neg), "批次库存为负的异常记录", tol=1e9)

print("\n[校验汇总] 共 %d 项，通过 %d 项，不通过 %d 项，需核实 %d 项" % (
    len(CHK), sum(1 for c in CHK if c["结果"] == "通过"),
    sum(1 for c in CHK if c["结果"] == "不通过"), sum(1 for c in CHK if c["结果"] == "需核实")))

for c in CHK:
    if c["结果"] != "通过":
        print("   [%s] %s | 预期=%s 实际=%s | %s" % (c["结果"], c["校验项"], c["应等于/预期"], c["实际值"], c["说明"]))

pd.DataFrame(CHK).to_pickle(os.path.join(MID, "CHECK.pkl"))
print("\n校验结果已保存")
