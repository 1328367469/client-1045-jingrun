# -*- coding: utf-8 -*-
"""S6 输出：11 页签 Excel 报告"""
import sys, os
import numpy as np
import pandas as pd
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cfg
MID = cfg.MID
OUT = cfg.OUT_PATH

plan = pd.read_pickle(os.path.join(MID, "PLAN.pkl"))
alloc = pd.read_pickle(os.path.join(MID, "ALLOC.pkl"))
st = pd.read_pickle(os.path.join(MID, "ST.pkl"))
d1 = pd.read_pickle(os.path.join(MID, "D1.pkl"))
d1b = pd.read_pickle(os.path.join(MID, "D1b.pkl"))
d2 = pd.read_pickle(os.path.join(MID, "D2.pkl"))
d3 = pd.read_pickle(os.path.join(MID, "D3c.pkl"))
d4 = pd.read_pickle(os.path.join(MID, "D4.pkl"))
d6 = pd.read_pickle(os.path.join(MID, "D6.pkl"))
habit = pd.read_pickle(os.path.join(MID, "HABIT.pkl"))
chk = pd.read_pickle(os.path.join(MID, "CHECK.pkl"))
P = pd.read_pickle(os.path.join(MID, "PARAM.pkl")).to_dict()

d3["单据日期"] = pd.to_datetime(d3["单据日期"])
d6["订单日期"] = pd.to_datetime(d6["订单日期"])

# ============ ① 口径与假设说明 ============
rows = []
def S(sec, item, val, src):
    rows.append({"分类": sec, "项目": item, "内容": val, "数据来源": src})

S("运行参数", "@账套数据库名", "%s（%s）" % (cfg.DB, "美渡" if cfg.DB == "MD2025" else ""), "外部指定")
S("运行参数", "@统计基准月", "%s（基准日 %s）" % (cfg.MONTH, cfg.BASE_DAY_STR), "外部参数")
S("运行参数", "@前三个月", "%s ~ %s（%d天）" % (cfg.M3_START_STR, cfg.BASE_DAY_STR, cfg.M3_DAYS), "外部参数")
S("运行参数", "@近6月区间", "%s ~ %s" % (cfg.M6_START_STR, cfg.BASE_DAY_STR), "外部参数")
S("运行参数", "@近12月区间", "%s ~ %s" % (cfg.M12_START_STR, cfg.BASE_DAY_STR), "外部参数")
S("运行参数", "@近效期阈值(天)", "30 / 60 / 90 / 180（四段分层）", "外部参数")
S("运行参数", "@采购提前期(天)", "7", "外部参数（系统无此字段）")
S("运行参数", "@安全库存(天)", "15", "外部参数（系统无此字段）")
S("运行参数", "@目标覆盖天数", "30", "外部参数（系统无此字段）")
S("运行参数", "@需求覆盖总天数", "7+30+15 = 52 天", "计算值")
S("运行参数", "@医院可接受最短剩余效期(天)", "180", "外部参数（系统无此字段，待确认）")
S("运行参数", "@厂家最新效期", "空（系统无字段，待外部录入）", "外部录入")
S("运行参数", "@输出路径", "当前工作区", "外部参数")

S("口径定义", "商品范围", "商品分类树 ParId 前缀 00007/00008/00012 的末级商品，共 45 个（全部未停用）", "系统原始数据")
S("口径定义", "销售出库口径", "BillIndex.BillType=11（XS，销售出库），IFChecked=1，RedWord=0，draft=0", "系统原始数据")
S("口径定义", "排除项", "红冲单（RedWord=1，12个月共110行）、销售退货（BillType=45）、草稿单（draft=1）", "系统原始数据")
S("口径定义", "赠品处理", "系统无赠品标识字段。以「含税金额=0 且单价=0」识别赠品，计费销量已剔除；另设「消耗量(含赠品)」列用于订货计算", "推算值")
S("口径定义", "批次销量", "按 商品编码+批号 关联 D3 汇总，SaleBill.jobnumber 为系统原生批号字段，未使用 FIFO 推算", "系统原始数据")
S("口径定义", "单位统一", "耗材类 ptype.if_tiny 全为 False、UnitRate=1、销售明细 UnitRate 全为 1，换算系数恒为 1，无单位折算", "系统原始数据")
S("口径定义", "批次库存", "GoodsStocks.Qty（当前余额），不受时间参数影响；库存口径为「截至查询时刻」而非「截至%s」" % cfg.BASE_DAY_STR, "系统原始数据")
S("口径定义", "可用库存", "有效期至 ≥ 基准日 的批次库存合计；已过期批次与效期缺失批次不计入", "推算值")
S("口径定义", "锁定/占用数量", "系统无此字段，可用库存未扣减锁定部分", "系统无此字段")
S("口径定义", "有效在途", "2026年、已审核、未关闭的 301（JD 进货订单）中 qty−ReachQty。本期实为 0", "系统原始数据")
S("口径定义", "月均/日均", "月均=三个月销量合计/3；日均=三个月销量合计/92 天", "计算值")
S("口径定义", "波动系数CV", "近12月逐月销量的标准差/均值；CV 越大越不稳定", "计算值")
S("口径定义", "连续领用月数", "从基准月 %s 往前逐月回溯，连续有销售记录的月数" % cfg.MONTH, "计算值")
S("口径定义", "建议订货量", "向上取整[ 日均消耗 × 52 − 可用库存 − 有效在途 ]，≤0 时取 0", "计算值")
S("口径定义", "取整规则", "向上取整至整数；耗材无小包装/整件包装，无按箱取整", "计算值")
S("口径定义", "近效期分配优先级", "①剩余效期升序 ②该医院该商品月均消耗降序 ③历史用过该批号优先；分配量≤该院效期内可消化量", "计算值")
S("口径定义", "过期批次处理", "剩余效期<0 的批次不进入分配矩阵（不可销售），仅在⑥清单与⑩异常中列出并标注处置建议；其库存不计入可用库存", "计算值")
S("口径定义", "终端客户识别", "名称含「医院」→终端医院；含「研究所」→终端科研；含「大学」→终端院校；含「景润」→关联公司；其余含「公司/集团」→经销企业。分配矩阵仅面向终端", "推算值（人工规则）")

S("数据完整性", "D1 商品档案", "45 行 × 22 列；型号/商标/辅助单位/小包装单位/备注 5 字段 100% 为空", "系统原始数据")
S("数据完整性", "D2 批次库存", "115 行 × 16 列；批号空 5 行(4.3%)、生产日期与有效期至空 6 行(5.2%)", "系统原始数据")
S("数据完整性", "D3 销售明细", "2533 行 × 22 列（含退货）；批号空 18 行(0.7%)、明细效期空 27 行(1.1%)", "系统原始数据")
S("数据完整性", "D4 往来单位", "299 行；电话 100% 空、地址 99.7% 空", "系统原始数据")
S("数据完整性", "D6 采购在途", "36 行（全部为 2025 年遗留，2026 年 0 行未到货）", "系统原始数据")

S("待确认", "Q1 账套范围", "当前仅统计 MD2025（美渡）。是否需合并 JRZL/JRHY/THZH？", "待确认")
S("待确认", "Q2 分类口径", "耗材按商品分类树 00007/00008/00012 三个节点识别，是否与业务口径一致？", "待确认")
S("待确认", "Q3 单据类型", "仅取 BillType=11。是否需纳入领用/消耗类单据（系统内未见独立消耗单类型）？", "待确认")
S("待确认", "Q4 厂家最新效期", "系统无此字段，D5 效期压减逻辑未启用。请提供各商品厂家最新效期", "待确认")
S("待确认", "Q5 医院效期接受标准", "暂按 180 天。是否按医院分别设定？", "待确认")
S("待确认", "Q6 安全库存/提前期", "暂按 7/15/30 天。是否有实际采购提前期数据？", "待确认")
S("待确认", "Q7 库存时点", "GoodsStocks 为实时余额，非 %s 快照。如需历史时点库存，需按单据回滚" % cfg.BASE_DAY_STR, "待确认")
S("待确认", "Q8 重复档案", "956-613 存在两个商品编码（01080001/010800003），需确认是否合并", "待确认")
S("待确认", "Q9 过期库存", "35 批、122 件已过期仍挂库存（金额 29.3 万），是否已走报损流程？", "待确认")
df_note = pd.DataFrame(rows)

# ============ ② 字段映射表 ============
MAP = [
 ("D1","商品编码","ptype.UserCode","varchar(50)","√系统原生",""),
 ("D1","商品名称","ptype.FullName","varchar(500)","√系统原生",""),
 ("D1","规格","ptype.Standard","varchar(256)","√系统原生",""),
 ("D1","型号","ptype.Type","varchar(256)","√系统原生","45个耗材该字段100%为空"),
 ("D1","分类(耗材)","ptype.typeId 树 + ParId 前缀 00007/00008/00012","varchar(26)","√系统原生","PTYPECLASSINFO 为药监分类，未启用"),
 ("D1","计量单位","ptype.Unit1 / Unit2 / TinyUnit","varchar(8)","√系统原生","Unit1=基本单位"),
 ("D1","生产厂家","ptype.TradeMark（商标）","varchar(50)","△部分可用","耗材类该字段100%为空；厂家靠分类节点+供应商推断"),
 ("D1","有效期管理标志","ptype.ValidityDays>0 推断","int","△间接推断","系统无独立布尔标志"),
 ("D1","停用/冻结标志","ptype.StopSale / Status / deleted","int/bit","√系统原生","45个商品全部未停用"),
 ("D1","默认保质期天数","ptype.ValidityDays","int","√系统原生","测试卡类=75天"),
 ("D1","最小包装/整件换算系数","ptype.if_tiny / TinyRate / UnitRate1","decimal","△部分可用","全部 if_tiny=False、系数=1，无小包装概念"),
 ("D1","近效期停售天数","ptype.BeforeStopDays","int","√系统原生","本期为0/未使用"),
 ("D2","批号","GoodsStocks.JobNumber","varchar(50)","√系统原生","与 SaleBill.jobnumber 直接关联"),
 ("D2","生产日期","GoodsStocks.OutFactoryDate","datetime","√系统原生",""),
 ("D2","有效期至","GoodsStocks.ValidityPeriod","datetime","√系统原生","6条为空"),
 ("D2","批次库存数量","GoodsStocks.Qty","decimal(18,6)","√系统原生",""),
 ("D2","可用数量","Qty − 锁定占用","—","✗系统无此字段","系统无锁定/占用数量"),
 ("D2","锁定/占用数量","—","—","✗系统无此字段","无法取得"),
 ("D2","仓库","Stock.Rec = GoodsStocks.KRec","int","△名称缺失","Stock.Name 除「不合格品仓库」外全为空"),
 ("D2","货主/机构","账套本身","—","✗系统无此字段","单账套即单机构"),
 ("D2","单价","GoodsStocks.Price","decimal","√系统原生",""),
 ("D2","金额","GoodsStocks.Total","decimal","√系统原生",""),
 ("D2","入库日期","GoodsStocks.intime","datetime","√系统原生",""),
 ("D2","剩余效期天数","ValidityPeriod − %s" % cfg.BASE_DAY_STR,"—","※计算值","SQL DATEDIFF 计算"),
 ("D2","效期分层","≤30/31-60/61-90/91-180/>180/已过期/效期缺失","—","※计算值",""),
 ("D3","单据号","BillIndex.BillCode","varchar(50)","√系统原生",""),
 ("D3","单据日期","BillIndex.BillDate","datetime","√系统原生",""),
 ("D3","单据类型","BillIndex.BillType","smallint","√系统原生","11=销售出库XS 45=销售退货XT 34=进货JH 6=采购退货JT"),
 ("D3","审核状态","BillIndex.IFChecked","bit","√系统原生",""),
 ("D3","红冲状态","BillIndex.RedWord","bit","√系统原生","12个月销售出库中110行为红冲，已剔除"),
 ("D3","客户编码/名称","btype.UserCode / FullName","varchar","√系统原生",""),
 ("D3","商品编码","ptype.UserCode（via SaleBill.PRec）","varchar","√系统原生",""),
 ("D3","批号","SaleBill.jobnumber","varchar(50)","√系统原生","★原生批号，无需FIFO推算"),
 ("D3","数量","SaleBill.Qty","decimal(18,6)","√系统原生",""),
 ("D3","单位","SaleBill.Unit / UnitRate","tinyint/smallmoney","√系统原生","UnitRate 全部=1"),
 ("D3","仓库","SaleBill.KRec → Stock","int","△名称缺失","同D2"),
 ("D3","单价/金额","SaleBill.SalePrice / TaxPrice / TaxTotal","decimal","√系统原生","TaxTotal=含税金额"),
 ("D3","赠品标识","—","—","✗系统无此字段","以 TaxTotal=0 间接识别（12个月726行）"),
 ("D4","医院编码/名称","btype.UserCode / FullName","varchar","√系统原生",""),
 ("D4","等级/类型","—","—","✗系统无此字段","无三甲/二甲字段，按名称规则推断终端类型"),
 ("D4","区域","btype.Area","int","△部分可用","多为0，未使用"),
 ("D4","状态/是否停用","btype.deleted / StopSale","bit/int","√系统原生",""),
 ("D5","近效期预警阈值","—","—","✗系统无此字段","外部参数 30/60/90/180"),
 ("D5","安全库存天数","—","—","✗系统无此字段","外部参数 15"),
 ("D5","采购提前期","—","—","✗系统无此字段","外部参数 7"),
 ("D5","目标覆盖天数","—","—","✗系统无此字段","外部参数 30"),
 ("D5","最小起订量","—","—","✗系统无此字段","ptype 无 MOQ 字段"),
 ("D5","包装/整件规格","ptype.if_tiny / TinyRate","decimal","△部分可用","全部=1，无整件概念"),
 ("D5","厂家最新效期","—","—","✗外部录入","系统无此字段，D5效期压减未启用"),
 ("D5","医院可接受最短剩余效期","—","—","✗外部录入","系统无此字段，默认180天"),
 ("D5","库存上下限","UpperLowLimit.UpperLimit/LowLimit","decimal","✗数据为空","表结构存在但0条记录"),
 ("D6","采购订单号","OrderIndex.Billcode","varchar","√系统原生","XD前缀=300(销售订单) JD前缀=301(进货订单)"),
 ("D6","商品编码","OrderBill.PRec → ptype","int","√系统原生",""),
 ("D6","订购数量","OrderBill.qty","decimal","√系统原生",""),
 ("D6","已到货数量","OrderBill.ReachQty","decimal","√系统原生",""),
 ("D6","在途数量","qty − ReachQty","—","※计算值",""),
 ("D6","预计到货日期","OrderIndex.ReachDate","datetime","√系统原生",""),
 ("D6","订单状态","OrderIndex.BillOver / checked","tinyint/bit","√系统原生","2026年订单全部已关闭、全额到货"),
]
df_map = pd.DataFrame(MAP, columns=["数据项", "需求字段", "系统实际位置", "字段类型", "状态", "说明/替代方案"])

# ============ ③ 表关联关系 ============
df_rel = pd.DataFrame([
 ("ptype.Rec", "GoodsStocks.PRec", "商品→批次库存", "1:N", "商品档案下的各批次"),
 ("ptype.Rec", "SaleBill.PRec", "商品→销售明细", "1:N", ""),
 ("ptype.Rec", "OrderBill.PRec", "商品→采购订单明细", "1:N", ""),
 ("ptype.Rec", "UpperLowLimit.PRec", "商品→库存上下限", "1:N", "表为空"),
 ("ptype.typeId", "ptype.ParId", "商品分类树自关联", "1:N", "ParId 指向父节点 typeId"),
 ("SaleBill.BillID", "BillIndex.BillID", "销售明细→单据头", "N:1", ""),
 ("BillIndex.BRec", "btype.Rec", "单据→客户/医院", "N:1", ""),
 ("SaleBill.KRec", "Stock.Rec", "销售明细→仓库", "N:1", "Stock.Name 多为空"),
 ("GoodsStocks.KRec", "Stock.Rec", "批次库存→仓库", "N:1", ""),
 ("GoodsStocks.JobNumber", "SaleBill.jobnumber", "★批次关联键（商品编码+批号）", "业务键", "无外键约束，字符串 LTRIM/RTRIM 匹配"),
 ("OrderBill.BillID", "OrderIndex.BillID", "订单明细→订单头", "N:1", ""),
 ("OrderIndex.BRec", "btype.Rec", "订单→供应商/客户", "N:1", ""),
 ("BillIndex.KRec", "Stock.Rec", "单据头→仓库", "N:1", ""),
 ("GoodsStocks.ProviderId", "btype.Rec(供应商)", "批次库存→供应商", "N:1", "用于厂家偏好分析"),
], columns=["主表.字段", "从表.字段", "关系", "基数", "说明"])

# ============ ④ S1 试取样例 ============
S1C, S1H = cfg.CFG["s1_goods"], cfg.CFG["s1_hosp"]
s1s = d3[(d3["商品编码"] == S1C) & (d3["客户编码"] == S1H)
         & (d3["单据日期"] >= cfg.BASE_START) & (d3["单据日期"] < cfg.BASE_END)
         & (d3["单据类型"] == 11) & (d3["红冲标志"] == 0)]
df_s1a = s1s[["单据号", "单据日期", "单据类型名", "已审核标志", "红冲标志", "客户名称", "商品编码",
               "商品名称", "规格", "批号", "数量", "含税金额", "仓库名称"]].copy()
df_s1a["单据日期"] = df_s1a["单据日期"].dt.strftime("%Y-%m-%d")
df_s1b = st[st["商品编码"] == S1C][["商品编码", "商品名称", "规格", "批号", "生产日期", "有效期至",
                                            "剩余效期天数", "效期分层", "批次库存数量", "批次单价", "批次金额",
                                            "入库日期", "仓库名称", "基准月批次销量"]].copy()
for c in ["生产日期", "有效期至", "入库日期"]:
    df_s1b[c] = pd.to_datetime(df_s1b[c], errors="coerce").dt.strftime("%Y-%m-%d").fillna("(空)")
df_s1c = pd.DataFrame([
 {"项目": "样本", "值": "商品 %s × 医院 %s × %s（自动选取：基准月有批号销售且库存在效期内的样本）" % (S1C, S1H, cfg.MONTH)},
 {"项目": "关联键", "值": "商品编码 + 批号（GoodsStocks.JobNumber ⟷ SaleBill.jobnumber）"},
 {"项目": "10月销售批号数", "值": str(s1s["批号"].nunique())},
 {"项目": "当前库存批号数", "值": str(df_s1b["批号"].nunique())},
 {"项目": "双向匹配批号", "值": ", ".join(sorted(set(s1s["批号"]) & set(df_s1b["批号"])))},
 {"项目": "仅销售有(已售罄)", "值": ", ".join(sorted(set(s1s["批号"]) - set(df_s1b["批号"]))) or "无"},
 {"项目": "按批号命中率", "值": "%.1f%%（未命中为已售罄批次，属正常）" % (100.0 * len(set(s1s["批号"]) & set(df_s1b["批号"])) / max(s1s["批号"].nunique(), 1))},
 {"项目": "结论", "值": "D3 有原生批号字段，可直接与 D2 关联，无需降级为 FIFO 推算"},
])

# ============ ⑤ D1-D6 中间数据（分块） ============
blocks = []
def blk(df, tag):
    x = df.copy()
    for c in x.columns:
        if pd.api.types.is_datetime64_any_dtype(x[c]):
            x[c] = x[c].dt.strftime("%Y-%m-%d")
    x.insert(0, "数据区", tag)
    x.insert(1, "行号", range(1, len(x) + 1))
    return x
BLOCKS_MID = [
    ("D1 商品档案（45 个耗材末级商品）", d1),
    ("D1b 商品分类树（3 个一级节点及其子节点）", d1b.rename(columns={"typeId": "分类ID", "ParId": "父分类ID", "FullName": "分类名称", "sonnum": "是否末级"})),
    ("D2 批次库存（115 条批次）", d2),
    ("D4 往来单位档案（299 家）", d4),
    ("D6 采购在途（36 条，均为 2025 年遗留）", d6),
]
df_mid = pd.concat([b[1] for b in BLOCKS_MID], axis=0, ignore_index=True).fillna("")
d3x = d3[(d3["单据类型"] == 11) | (d3["单据类型"] == 45)].copy()

# ============ ⑥ 近效期批次清单 ============
near_cols = ["商品编码", "商品名称", "规格", "批号", "生产日期", "有效期至", "剩余效期天数", "效期分层",
             "仓库名称", "批次库存数量", "批次单价", "批次金额", "入库日期", "是否可用",
             "基准月批次销量", "近12月该批号销量"]
df_near = st[st["剩余效期天数"].notna() | st["效期分层"].eq("效期缺失")].copy()
df_near = df_near.sort_values(["剩余效期天数"], na_position="last")[near_cols].copy()
for c in ["生产日期", "有效期至", "入库日期"]:
    df_near[c] = pd.to_datetime(df_near[c], errors="coerce").dt.strftime("%Y-%m-%d").fillna("(空)")
def advice(r):
    d = r["剩余效期天数"]
    if pd.isna(d):
        return "效期缺失：请补录有效期后再判断，暂按不可用处理"
    if d < 0:
        return "已过期 %d 天：禁止销售，建议报损/退货处理" % abs(d)
    if d <= 30:
        return "≤30天：优先分配到月均消耗最大的终端医院，7日内消化"
    if d <= 60:
        return "31-60天：优先分配，2个月内消化"
    if d <= 90:
        return "61-90天：正常优先出库，控制新增同类批次采购"
    if d <= 180:
        return "91-180天：可正常销售，关注消耗进度"
    return ">180天：正常周转"
df_near["处置建议"] = df_near.apply(advice, axis=1)

# ============ ⑦ 医院用量与使用习惯 ============
df_habit = habit.copy()

# ============ ⑧ 需求A 分配建议矩阵 ============
a = alloc.copy()
a = a[a["建议医院"].notna()].copy()
a["_s"] = a["剩余效期天数"].fillna(9999)
a = a.sort_values(["商品编码", "_s", "建议分配量"], ascending=[True, True, False]).drop(columns=["_s"])
a.insert(0, "优先级", range(1, len(a) + 1))
cols_a = ["优先级", "商品编码", "商品名称", "规格", "批号", "有效期至", "剩余效期天数", "批次库存数量",
          "建议医院", "医院类型", "医院月均消耗", "建议分配量", "预计消耗天数", "分配依据", "风险提示"]
df_a = a[cols_a].copy()
df_a["有效期至"] = pd.to_datetime(df_a["有效期至"], errors="coerce").dt.strftime("%Y-%m-%d").fillna("(空)")

# ============ ⑨ 需求B 建议订货量 ============
pb = plan.copy()
pb["_o"] = (pb["建议订货量"] <= 0).astype(int)
pb = pb.sort_values(["_o", "建议订货量"], ascending=[True, False]).drop(columns=["_o"])
cols_b = ["商品编码", "商品名称", "规格", "分类ID", "近3月销量", "近3月月均", "日均销量", "近3月消耗(含赠品)",
          "近6月月均", "近12月月均", "基准月销量", "基准月退货", "近3月vs近12月倍数",
          "批次库存合计", "其中已过期库存", "可用库存", "其中≤90天近效期", "批次数", "有效在途",
          "需求天数", "理论需求", "建议订货量(未取整)", "建议订货量", "订货结论", "放量提示",
          "预计到货日", "厂家最新效期", "到货后剩余效期天数", "效期压减", "取整规则", "计算过程"]
df_b = pb[[c for c in cols_b if c in pb.columns]].copy()
df_b = df_b.rename(columns={"分类ID": "分类节点"})

# ============ ⑩ 异常与校验 ============
exc = []
def E(cat, obj, detail, impact, act):
    exc.append({"类别": cat, "对象": obj, "现象": detail, "影响": impact, "处理/建议": act})
for _, r in st[st["剩余效期天数"].notna() & (st["剩余效期天数"] < 0) & (st["批次库存数量"] > 0)].iterrows():
    E("过期库存", "%s %s / 批号%s" % (r["商品编码"], r["商品名称"], r["批号"]),
      "有效期至 %s，已过期 %d 天，库存 %.2f" % (pd.to_datetime(r["有效期至"]).strftime("%Y-%m-%d"), -r["剩余效期天数"], r["批次库存数量"]),
      "不可销售，账面库存虚高", "建议报损或退厂，已排除在可用库存外")
for _, r in st[st["效期分层"] == "效期缺失"].iterrows():
    E("效期缺失", "%s %s / 批号%s" % (r["商品编码"], r["商品名称"], r["批号"]),
      "有效期至为空，库存 %.2f" % r["批次库存数量"], "无法判断是否过期",
      "按不可用处理（保守），请补录效期")
zomb = d6[(d6["订单日期"] < pd.Timestamp("2026-01-01")) & (d6["在途数量"] > 0)]
if len(zomb):
    E("僵尸在途", "2025年采购订单 %d 行" % len(zomb),
      "2025-05~2025-10 的进货订单至今未到货未关闭，在途合计 %d" % zomb["在途数量"].sum(),
      "若计入在途会高估供应，导致少订", "判定为失效订单，不计入有效在途；建议清理关闭")
E("在途为0", "2026年全部耗材订单", "2026年 301 进货订单全部 BillOver=1 且 qty=ReachQty，有效在途=0",
  "订货量计算中在途项恒为0", "如实际有已下单未录入的采购，请补录订单后重算")
E("重复档案", "956-613 一次性使用人体动脉血样采集器", "存在两个商品编码：01080001 与 010800003",
  "库存与销量分散在两个档案，订货易重复", "建议合并档案或至少合并订货计划")
dupe = d3[(d3["单据类型"] == 11) & (d3["红冲标志"] == 0)]
gn = dupe[pd.to_numeric(dupe["含税金额"], errors="coerce").fillna(0) <= 0]
E("0元出库(赠品)", "无法从系统区分赠品与无偿调拨", "近12月 0 元明细 %d 行，数量 %.0f" % (len(gn), gn["数量"].sum()),
  "计费销量已剔除，但库存消耗仍计入消耗量", "订货量采用「消耗量(含赠品)」，销量口径采用「计费口径」，两列并列")
E("红冲单", "销售出库红冲", "近12月 BillType=11 中 RedWord=1 共 110 行，已全部剔除",
  "若不剔除会重复计销量", "已按 RedWord=0 过滤")
E("仓库名称缺失", "Stock.Name", "51 个仓库档案中除「不合格品仓库」外 Name 全为空",
  "无法按仓库维度分析库存分布", "以 KRec 编号替代（仓00001/仓00002 等）")
E("库存时点", "GoodsStocks", "批次库存为查询时刻实时余额，非 %s 快照" % cfg.BASE_DAY_STR,
  "10月31日之后发生的出入库会影响库存列", "如需历史时点库存需按单据回滚，本期未做")
E("负库存/零库存出库", "批次维度", "未发现 Qty<0 的批次；但存在库存为0仍有当月销售的批次（先出后入）",
  "批次销量与当前库存不可直接相减", "以「效期内可消化量」作为分配上限")
if len(df_b):
    surge = df_b[df_b["放量提示"] != ""]
    if len(surge):
        E("异常放量", "%d 个商品" % len(surge), "；".join("%s(%s)" % (r["商品名称"][:12], r["放量提示"][:28]) for _, r in surge.head(4).iterrows()),
          "按近3月均值订货可能高估", "已加「放量提示」列，建议人工核实后下单")

df_exc = pd.DataFrame(exc)

# ============ ⑪ 能力边界声明 ============
cap = [
 ("系统无「锁定/占用数量」字段", "可用库存无法扣减已锁定部分", "以 GoodsStocks.Qty 近似；如需精确可用量，可从未审核出库单反算占用"),
 ("系统无「赠品标识」字段", "无法可靠区分赠品、样品、无偿调拨", "以 TaxTotal=0 间接识别；建议在单据备注中规范填写"),
 ("系统无「厂家最新效期」字段", "无法判断到货后剩余效期是否满足医院要求，D5 效期压减条款无法自动执行", "需人工维护《商品-厂家效期》对照表后接入；本期该列留空并标注「未压减」"),
 ("系统无「医院可接受最短剩余效期」字段", "无法按医院差异化效期门槛筛选", "按统一 180 天参数处理，需业务确认"),
 ("系统无「采购提前期/安全库存/目标覆盖天数」字段", "订货参数无法从系统取值", "以外部参数 7/15/30 天计；如 ERP 中有实际供应商交期，建议录入标准交期表"),
 ("系统无「最小起订量(MOQ)」字段", "订货量无法按 MOQ 取整", "按 1 取整；需人工按厂家 MOQ 二次调整"),
 ("系统无「医院等级/类型」字段", "无法按三甲/二甲分层做分配策略", "按名称规则推断终端类型，精度有限"),
 ("Stock.Name 大面积为空", "无法按仓库维度分析、无法区分合格品/不合格品库", "以 KRec 编号替代；建议补录仓库名称"),
 ("无外键约束（全库 0 个）", "表关联靠字段业务含义，数据异常不会被数据库拦截", "所有关联均在 SQL 中显式 JOIN，并对空值/孤值单独统计"),
 ("批次库存为实时余额，无历史快照", "无法还原「%s 时点」的批次库存" % cfg.BASE_DAY_STR, "本期库存列 = 查询时刻余额；如需历史时点，须按出入库单据回滚重算"),
 ("无法做完整进销存勾稽", "系统无期初库存快照可对齐，无法验证「期初+入−出=期末」", "仅做分组守恒、公式重算、分配不超量等内部校验（8项全通过）"),
 ("销售明细批号有 0.7% 为空", "18 行销售无法落到具体批次", "这些行只计入商品层销量与消耗，不参与批次级分配"),
 ("订货量基于历史消耗外推", "不含促销、招标、新医院开发等未来变化", "结果为补货参考值，需业务按实际项目调整"),
]
df_cap = pd.DataFrame(cap, columns=["能力边界项", "说明", "替代方案/处理方式"])


# ============ 组装页签并落盘 ============
chk2 = chk.assign(类别="交叉校验").rename(columns={"校验项":"对象","应等于/预期":"现象","实际值":"结果值","说明":"处理/建议"})
chk2 = chk2[["类别","对象","现象","结果值","结果","处理/建议"]]
df_chk_all = pd.concat([chk2, df_exc], ignore_index=True)

SHEETS = [
    ("①口径与假设说明", df_note, [12,26,84,16]),
    ("②字段映射表", df_map, [7,22,44,14,14,52]),
    ("③表关联关系", df_rel, [26,30,30,10,40]),
    ("④S1试取样例", df_s1c, [24,80]),
    ("⑤D1-D6中间数据", BLOCKS_MID, None),
    ("⑤b_D3销售明细", d3x.sort_values("单据日期"), None),
    ("⑥近效期批次清单", df_near, [11,34,14,12,11,11,10,9,11,10,10,12,11,15,10,11,42]),
    ("⑦医院用量与使用习惯", df_habit, None),
    ("⑧需求A_分配建议矩阵", df_a, [6,10,34,13,11,10,9,9,30,10,10,9,10,50,30]),
    ("⑨需求B_建议订货量", df_b, None),
    ("⑩异常与校验", df_chk_all, [12,32,56,28,10,46]),
    ("⑪能力边界声明", df_cap, [34,52,60]),
]
import pickle
pickle.dump({"sheets": SHEETS, "s1a": df_s1a, "s1b": df_s1b}, open(os.path.join(MID,"SHEETS.pkl"),"wb"))
print("sheets ready:", len(SHEETS))
for n, d, _ in SHEETS:
    if isinstance(d, list): print("  ", n, sum(len(x[1]) for x in d), "行(分块", len(d), ")")
    else: print("  ", n, len(d), "行", d.shape[1], "列")
