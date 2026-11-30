# -*- coding: utf-8 -*-
"""S3+S4 计算：医院用量习惯 / 近效期分配矩阵 / 建议订货量"""
import sys, os
import numpy as np
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cfg

MID = cfg.MID
d1 = pd.read_pickle(os.path.join(MID, "D1.pkl"))
d2 = pd.read_pickle(os.path.join(MID, "D2.pkl"))
d3 = pd.read_pickle(os.path.join(MID, "D3.pkl"))
d4 = pd.read_pickle(os.path.join(MID, "D4.pkl"))
d6 = pd.read_pickle(os.path.join(MID, "D6.pkl"))

# ================= 参数区（来自 cfg / monthly_config.json）=================
P = dict(
    BASE_MONTH=cfg.MONTH,
    BASE_START=cfg.BASE_START,
    BASE_END=cfg.BASE_END,
    BASE_DAY=cfg.BASE_DAY,
    M3_START=cfg.M3_START,
    M3_END=cfg.M3_END,
    M3_DAYS=cfg.M3_DAYS,
    M6_START=cfg.M6_START,
    M6_DAYS=cfg.M6_DAYS,
    M12_START=cfg.M12_START,
    PREV3_START=cfg.PREV3_START,
    YEAR_START=pd.Timestamp("%d-01-01" % cfg.BASE_START.year),
    LEAD_DAYS=cfg.CFG["lead_days"],
    SAFE_DAYS=cfg.CFG["safe_days"],
    COVER_DAYS=cfg.CFG["cover_days"],
    NEAR_EXP=cfg.CFG["near_exp"],
    HOSP_MIN_SHELF=cfg.CFG["hosp_min_shelf"],
)

# ================= 客户分类 =================
def classify(name):
    n = name or ""
    if "景润" in n:
        return "关联公司"
    if "医院" in n:
        return "终端医院"
    if "研究所" in n:
        return "终端科研"
    if "大学" in n:
        return "终端院校"
    if "公司" in n or "集团" in n or "厂" in n:
        return "经销/企业"
    return "其他"

u = d4[["客户编码", "客户名称"]].drop_duplicates("客户编码").copy()
u["客户类型"] = u["客户名称"].map(classify)
d3 = d3.merge(u, on=["客户编码"], how="left", suffixes=("", "_u"))
d3["客户名称"] = d3["客户名称"].fillna(d3["客户名称_u"])
d3 = d3.drop(columns=[c for c in ["客户名称_u"] if c in d3.columns])
d3["客户类型"] = d3["客户类型"].fillna("未知")

# 有效口径
d3["单据日期"] = pd.to_datetime(d3["单据日期"])
sale = d3[(d3["单据类型"] == 11) & (d3["红冲标志"] == 0)].copy()
ret = d3[(d3["单据类型"] == 45) & (d3["红冲标志"] == 0)].copy()
sale["是否赠品"] = (pd.to_numeric(sale["含税金额"], errors="coerce").fillna(0) <= 0)
sale["数量"] = pd.to_numeric(sale["数量"], errors="coerce").fillna(0)
ret["数量"] = pd.to_numeric(ret["数量"], errors="coerce").fillna(0)
sale["批号"] = sale["批号"].fillna("").astype(str).str.strip()

print("有效销售出库(非红冲,类型11): %d 行, 其中赠品(0元) %d 行" % (len(sale), sale["是否赠品"].sum()))
print("有效销售退货(非红冲,类型45): %d 行, 数量 %s" % (len(ret), ret["数量"].sum()))

def agg_sale(df, t0, t1):
    s = df[(df["单据日期"] >= t0) & (df["单据日期"] < t1)]
    return s

s_m3 = agg_sale(sale, P["M3_START"], P["M3_END"])
s_m6 = agg_sale(sale, P["M6_START"], P["BASE_END"])
s_m12 = agg_sale(sale, P["M12_START"], P["BASE_END"])
s_base = agg_sale(sale, P["BASE_START"], P["BASE_END"])

# ================= ④ 近效期批次清单 =================
st = d2.copy()
st["批号"] = st["批号"].fillna("(无批次)").astype(str).str.strip()
st["剩余效期天数"] = pd.to_numeric(st["剩余效期天数"], errors="coerce")
st["批次库存数量"] = pd.to_numeric(st["批次库存数量"], errors="coerce").fillna(0)
st["批次金额"] = pd.to_numeric(st["批次金额"], errors="coerce").fillna(0)

def shelf_bin(d):
    if pd.isna(d):
        return "效期缺失"
    if d < 0:
        return "已过期"
    if d <= 30:
        return "≤30天"
    if d <= 60:
        return "31-60天"
    if d <= 90:
        return "61-90天"
    if d <= 180:
        return "91-180天"
    return ">180天"
st["效期分层"] = st["剩余效期天数"].map(shelf_bin)
st["是否可用"] = np.where((st["剩余效期天数"] >= 0), "可用", "不可用(已过期)")

# 该批号基准月销售（按 商品+批号 汇总，全客户）
lot_sale = s_base.groupby(["商品编码", "批号"])["数量"].sum().rename("基准月批次销量").reset_index()
lot_sale_all = s_m12.groupby(["商品编码", "批号"])["数量"].sum().rename("近12月该批号销量").reset_index()
st = st.merge(lot_sale, on=["商品编码", "批号"], how="left").merge(lot_sale_all, on=["商品编码", "批号"], how="left")
st[["基准月批次销量", "近12月该批号销量"]] = st[["基准月批次销量", "近12月该批号销量"]].fillna(0)

# ================= ⑤ 医院用量与使用习惯 =================
groups = []
for (cust, code), g in s_m12.groupby(["客户编码", "商品编码"]):
    g3 = g[(g["单据日期"] >= P["M3_START"]) & (g["单据日期"] < P["M3_END"])]
    g6 = g[(g["单据日期"] >= P["M6_START"])]
    gb = g[g["单据日期"] >= P["BASE_START"]]
    months12 = g["单据日期"].dt.to_period("M").nunique()
    # 连续领用月数（从基准月往前推）
    pm = set(g["单据日期"].dt.to_period("M").astype(str))
    cont = 0
    cur = pd.Period(P["BASE_MONTH"], "M")
    while str(cur) in pm:
        cont += 1
        cur = cur - 1
    m12_sum = g["数量"].sum()
    avg12 = m12_sum / 12.0
    # 波动系数：12个月逐月量的标准差/均值
    mm = g.groupby(g["单据日期"].dt.to_period("M"))["数量"].sum()
    full = pd.Series(0.0, index=pd.period_range(P["M12_START"].strftime("%Y-%m"), P["BASE_MONTH"], freq="M"))
    for k, v in mm.items():
        if k in full.index:
            full[k] = v
    cv = (full.std(ddof=0) / full.mean()) if full.mean() > 0 else np.nan
    top_lot = g.groupby("批号")["数量"].sum().sort_values(ascending=False)
    top_lot = top_lot.index[0] if len(top_lot) and top_lot.iloc[0] > 0 else ""
    prev3 = g[(g["单据日期"] >= P["PREV3_START"]) & (g["单据日期"] < P["M3_START"])]["数量"].sum()
    cur3 = g3["数量"].sum()
    trend = ((cur3 - prev3) / prev3 * 100) if prev3 > 0 else (np.nan if cur3 == 0 else np.inf)
    groups.append({
        "客户编码": cust, "客户名称": g["客户名称"].iloc[0], "客户类型": g["客户类型"].iloc[0],
        "商品编码": code, "商品名称": g["商品名称"].iloc[0], "规格": g["规格"].iloc[0],
        "近12月销量": round(m12_sum, 2), "近12月月均": round(avg12, 3),
        "近6月销量": round(g6["数量"].sum(), 2), "近6月月均": round(g6["数量"].sum() / 6.0, 3),
        "近3月销量": round(g3["数量"].sum(), 2), "近3月月均": round(g3["数量"].sum() / 3.0, 3),
        "基准月(10月)销量": round(gb["数量"].sum(), 2),
        "最大月销量": round(full.max(), 2),
        "波动系数CV": round(cv, 3) if pd.notna(cv) else "NA",
        "连续领用月数": cont, "覆盖月数(12月内)": months12,
        "近6月领用次数(单据数)": g6["单据号"].nunique(),
        "近6月平均单次批量": round(g6["数量"].sum() / max(g6["单据号"].nunique(), 1), 3),
        "最近领用日期": g["单据日期"].max().strftime("%Y-%m-%d"),
        "常用批号": top_lot,
        "趋势(近3月 vs 前3月)": ("新增" if trend == np.inf else (round(trend, 1) if pd.notna(trend) else "无对比")),
    })
habit = pd.DataFrame(groups).sort_values(["客户类型", "客户名称", "近3月销量"], ascending=[True, True, False])

# ================= 商品层销量汇总（用于订货量） =================
def qty_by_goods(df, key="商品编码"):
    return df.groupby(key)["数量"].sum()

goods_m3 = qty_by_goods(s_m3); goods_m6 = qty_by_goods(s_m6)
goods_base = qty_by_goods(s_base); goods_12 = qty_by_goods(s_m12)
# 消耗口径（含0元赠品）
cons_m3 = s_m3.groupby("商品编码")["数量"].sum(); cons_base = s_base.groupby("商品编码")["数量"].sum()

stock_ok = st[st["剩余效期天数"] >= 0].groupby("商品编码")["批次库存数量"].sum()
stock_all = st.groupby("商品编码")["批次库存数量"].sum()
stock_exp = st[st["剩余效期天数"] < 0].groupby("商品编码")["批次库存数量"].sum()
stock_near90 = st[(st["剩余效期天数"] >= 0) & (st["剩余效期天数"] <= 90)].groupby("商品编码")["批次库存数量"].sum()
lots_cnt = st.groupby("商品编码")["批号"].nunique()
ret_base = ret[(ret["单据日期"] >= P["BASE_START"]) & (ret["单据日期"] < P["BASE_END"])].groupby("商品编码")["数量"].sum()

# 有效在途：2026 年、已审核、未关闭、301 进货订单
d6["订单日期"] = pd.to_datetime(d6["订单日期"])
intransit = (d6[(d6["订单日期"] >= P["YEAR_START"]) & (d6["审核标志"] == 1) & (d6["关闭标志"] == 0)]
             .groupby("商品编码")["在途数量"].sum())

plan = d1.copy()
plan["近3月销量"] = plan["商品编码"].map(goods_m3).fillna(0)
plan["近3月月均"] = (plan["近3月销量"] / 3.0).round(3)
plan["近3月消耗(含赠品)"] = plan["商品编码"].map(cons_m3).fillna(0)
plan["日均销量"] = (plan["近3月销量"] / float(P["M3_DAYS"])).round(4)
plan["日均消耗(含赠品)"] = (plan["近3月消耗(含赠品)"] / float(P["M3_DAYS"])).round(4)
plan["近6月月均"] = (plan["商品编码"].map(goods_m6).fillna(0) / 6.0).round(3)
plan["近12月月均"] = (plan["商品编码"].map(goods_12).fillna(0) / 12.0).round(3)
plan["基准月销量"] = plan["商品编码"].map(goods_base).fillna(0)
plan["基准月退货"] = plan["商品编码"].map(ret_base).fillna(0)
plan["批次库存合计"] = plan["商品编码"].map(stock_all).fillna(0)
plan["其中已过期库存"] = plan["商品编码"].map(stock_exp).fillna(0)
plan["可用库存"] = plan["商品编码"].map(stock_ok).fillna(0)
plan["其中≤90天近效期"] = plan["商品编码"].map(stock_near90).fillna(0)
plan["批次数"] = plan["商品编码"].map(lots_cnt).fillna(0).astype(int)
plan["有效在途"] = plan["商品编码"].map(intransit).fillna(0)

TOTAL_DAYS = P["LEAD_DAYS"] + P["COVER_DAYS"] + P["SAFE_DAYS"]
plan["需求天数"] = TOTAL_DAYS
plan["理论需求"] = (plan["日均消耗(含赠品)"] * TOTAL_DAYS).round(2)
plan["建议订货量(未取整)"] = (plan["理论需求"] - plan["可用库存"] - plan["有效在途"]).round(2)
plan["建议订货量"] = plan["建议订货量(未取整)"].apply(lambda x: max(0, int(np.ceil(x))))

def reason(r):
    if r["建议订货量"] > 0:
        return "正常补货"
    if r["可用库存"] <= 0 and r["近3月销量"] == 0:
        return "近3月无销量且无库存，不订货"
    if r["理论需求"] <= 0:
        return "近3月无销售，不订货"
    return "库存+在途已覆盖 %d 天需求，无需订货" % TOTAL_DAYS
plan["订货结论"] = plan.apply(reason, axis=1)

# 异常放量识别：近3月月均 / 近12月月均
plan["近3月vs近12月倍数"] = np.where(plan["近12月月均"] > 0,
                                  (plan["近3月月均"] / plan["近12月月均"]).round(2),
                                  np.where(plan["近3月月均"] > 0, 999, 0))
def surge(r):
    if r["近12月月均"] > 0 and r["近3月月均"] / r["近12月月均"] >= 3 and r["近3月月均"] >= 5:
        return "近3月为近12月月均的%.1f倍，疑似集中放量/一次性项目，建议核实后再下单" % (r["近3月月均"] / r["近12月月均"])
    if r["近12月月均"] == 0 and r["近3月月均"] > 0:
        return "近3月新增销售，无历史基准可参照"
    return ""
plan["放量提示"] = plan.apply(surge, axis=1)

# S4 补齐：效期相关（外部录入项）
plan["厂家最新效期"] = ""          # 系统无字段，待外部录入
plan["预计到货日"] = (P["BASE_DAY"] + pd.Timedelta(days=P["LEAD_DAYS"])).strftime("%Y-%m-%d")
plan["到货后剩余效期天数"] = ""     # 依赖厂家最新效期，未录入无法计算
plan["效期压减"] = "未压减（厂家最新效期未录入，无法判断到货后是否满足≥%d天要求）" % P["HOSP_MIN_SHELF"]
plan["取整规则"] = "向上取整至整数（该商品无小包装，换算系数=1）"
plan["计算过程"] = plan.apply(lambda r: "日均消耗%.4f ×%d天 = %.2f − 可用库存%.2f − 在途%.2f = %.2f → 取整 %d"
                            % (r["日均消耗(含赠品)"], TOTAL_DAYS, r["理论需求"], r["可用库存"], r["有效在途"],
                               r["建议订货量(未取整)"], r["建议订货量"]), axis=1)

# ================= ⑥ 需求A 近效期分配矩阵 =================
# 候选：终端医院（含科研/院校），近6月有该商品消耗
HOSP_TYPES = ["终端医院", "终端科研", "终端院校"]
h6 = s_m6[s_m6["客户类型"].isin(HOSP_TYPES)]
hosp_goods = h6.groupby(["商品编码", "客户编码"]).agg(
    近6月销量=("数量", "sum"), 客户名称=("客户名称", "first"), 客户类型=("客户类型", "first")).reset_index()
hosp_goods["月均消耗"] = (hosp_goods["近6月销量"] / 6.0).round(3)
hosp_goods["日均消耗"] = (hosp_goods["近6月销量"] / float(P["M6_DAYS"])).round(4)

# 历史用过该批号的医院
hist_lot = s_m12.groupby(["商品编码", "批号", "客户编码"])["数量"].sum().rename("该批号历史用量").reset_index()

near = st[(st["剩余效期天数"].notna()) & (st["剩余效期天数"] >= 0)
          & (st["剩余效期天数"] <= P["NEAR_EXP"][-1])].copy()
near = near.sort_values(["商品编码", "剩余效期天数", "入库日期"])
rows = []
for _, b in near.iterrows():
    code, lot = b["商品编码"], b["批号"]
    remain = float(b["批次库存数量"])
    cand = hosp_goods[hosp_goods["商品编码"] == code].copy()
    if len(cand) == 0 or remain <= 0:
        rows.append({**b.to_dict(), "建议医院": "无可分配对象", "建议分配量": 0,
                     "分配依据": "该商品近6月无终端医院消耗记录", "预计消耗天数": "", "风险提示": "无活跃终端，建议退货/调拨/促销"})
        continue
    cand = cand.merge(hist_lot[(hist_lot["商品编码"] == code) & (hist_lot["批号"] == lot)][["客户编码", "该批号历史用量"]],
                      on="客户编码", how="left")
    cand["该批号历史用量"] = cand["该批号历史用量"].fillna(0)
    # 剩余效期内可消耗量
    sd = b["剩余效期天数"]
    cand["效期内可消化"] = (cand["日均消耗"] * max(sd, 0)).round(2)
    cand["排序_历史用过"] = np.where(cand["该批号历史用量"] > 0, 0, 1)
    cand = cand.sort_values(["排序_历史用过", "月均消耗"], ascending=[True, False])
    for _, h in cand.iterrows():
        if remain <= 0:
            break
        cap = min(remain, float(h["效期内可消化"]) if sd > 0 else 0, remain)
        if cap <= 0:
            continue
        alloc = float(round(cap, 2))
        if alloc <= 0:
            continue
        d_cover = (alloc / h["日均消耗"]) if h["日均消耗"] > 0 else None
        risk = []
        if sd < 0:
            risk.append("批次已过期，禁止分配")
        elif d_cover is not None and d_cover > sd:
            risk.append("分配量超出效期内可消化量")
        if sd <= 30:
            risk.append("剩余效期≤30天，需紧急消化")
        elif sd <= 60:
            risk.append("剩余效期≤60天，优先消化")
        rows.append({**b.to_dict(),
                     "建议医院": h["客户名称"], "医院类型": h["客户类型"],
                     "医院月均消耗": h["月均消耗"], "医院日均消耗": h["日均消耗"],
                     "建议分配量": alloc,
                     "预计消耗天数": round(d_cover, 1) if d_cover is not None else "",
                     "分配依据": "%s；%s；月均消耗%.2f%s" % (
                         "剩余效期%d天" % sd,
                         "该医院历史用过此批号" if h["该批号历史用量"] > 0 else "该医院历史未用此批号",
                         h["月均消耗"], "，余量已排满" if remain - alloc <= 0 else ""),
                     "风险提示": "；".join(risk) if risk else "正常消化"})
        remain -= alloc
    if remain > 0:
        rows.append({**b.to_dict(), "建议医院": "(未能分配完)", "医院类型": "",
                     "医院月均消耗": "", "医院日均消耗": "", "建议分配量": round(remain, 2),
                     "预计消耗天数": "", "分配依据": "各院效期内可消化量合计不足以吸收该批次",
                     "风险提示": "余量 %.2f 无法在效期内消化，建议退货/调拨/促销或转赠" % remain})
alloc_df = pd.DataFrame(rows)

# ================= 保存 =================
alloc_df.to_pickle(os.path.join(MID, "ALLOC.pkl"))
habit.to_pickle(os.path.join(MID, "HABIT.pkl"))
plan.to_pickle(os.path.join(MID, "PLAN.pkl"))
st.to_pickle(os.path.join(MID, "ST.pkl"))
u.to_pickle(os.path.join(MID, "CUST.pkl"))
d3.to_pickle(os.path.join(MID, "D3c.pkl"))
pd.Series(P).to_pickle(os.path.join(MID, "PARAM.pkl"))

print("\n=== 近效期批次清单 ===")
print(st.groupby("效期分层").agg(批次数=("批号", "size"), 库存=("批次库存数量", "sum"), 金额=("批次金额", "sum")).to_string())
print("\n=== 分配矩阵 %d 行，其中可分配 %d 行 ===" % (len(alloc_df), (alloc_df["建议分配量"] > 0).sum()))
print(alloc_df[(alloc_df["建议分配量"] > 0)].groupby("商品名称").agg(分配条数=("建议分配量", "size"), 分配量=("建议分配量", "sum")).to_string())
print("\n=== 订货建议 ===")
print(plan[["商品编码", "商品名称", "规格", "近3月销量", "日均消耗(含赠品)", "可用库存", "有效在途", "建议订货量", "订货结论"]].to_string(index=False))
print("\n建议订货量合计: %d" % plan["建议订货量"].sum())
