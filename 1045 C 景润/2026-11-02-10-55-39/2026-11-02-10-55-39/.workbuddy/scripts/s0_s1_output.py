# -*- coding: utf-8 -*-
"""S0/S1 阶段产出：字段映射表 + 试取样例，输出 Excel"""
import sys, pyodbc
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=20)

MAP_ROWS = [
 # 数据项, 需求字段, 系统实际位置, 字段类型, 状态, 说明/替代方案
 ("D1","商品编码","ptype.UserCode","varchar(50)","√系统原生",""),
 ("D1","商品名称","ptype.FullName","varchar(500)","√系统原生",""),
 ("D1","规格","ptype.Standard","varchar(256)","√系统原生",""),
 ("D1","型号","ptype.Type","varchar(256)","√系统原生","当前耗材类该字段基本为空"),
 ("D1","分类(耗材)","ptype.typeId 前缀 00007/00008/00012","varchar(26)","√系统原生","树形分类；PTYPECLASSINFO 为药监分类，未启用"),
 ("D1","计量单位","ptype.Unit1 / Unit2 / TinyUnit","varchar(8)","√系统原生","Unit1=基本单位"),
 ("D1","生产厂家","ptype.TradeMark（商标）","varchar(50)","△部分可用","耗材类该字段为空；厂家信息主要靠分类节点(如'丹麦雷度米特')+供应商"),
 ("D1","有效期管理标志","ptype.ValidityDays>0 推断","int","△间接推断","系统无独立布尔标志"),
 ("D1","停用/冻结标志","ptype.StopSale / Status / deleted","int/bit","√系统原生","耗材45个商品全为 StopSale=0,Status=0,deleted=0"),
 ("D1","默认保质期天数","ptype.ValidityDays","int","√系统原生","如肌钙蛋白I=75天；UsefulLifeDay/Month 均为0"),
 ("D1","最小包装/整件换算系数","ptype.if_tiny/TinyRate/TinyUnit, UnitRate1","decimal","△部分可用","耗材类 if_tiny 全部=False，即无小包装拆分，系数=1"),
 ("D2","批号","GoodsStocks.JobNumber","varchar(50)","√系统原生","与 SaleBill.jobnumber 可直接关联"),
 ("D2","生产日期","GoodsStocks.OutFactoryDate","datetime","√系统原生",""),
 ("D2","有效期至","GoodsStocks.ValidityPeriod","datetime","√系统原生","6条记录为空值"),
 ("D2","批次库存数量","GoodsStocks.Qty","decimal(18,6)","√系统原生",""),
 ("D2","辅数量","GoodsStocks.TinyQty","decimal","√系统原生","本期均为0"),
 ("D2","可用数量","Qty − 锁定/占用","—","✗系统无此字段","系统无独立'锁定/占用'数量；只能以 Qty 近似"),
 ("D2","锁定/占用数量","—","—","✗系统无此字段","建议以 Qty 作为可用量，或从出库未审核单据反算"),
 ("D2","仓库","Stock.Rec = GoodsStocks.KRec","int","△名称缺失","Stock.Name 在51个仓库档案中除'不合格品仓库'外全为空"),
 ("D2","货主/机构","GoodsStocks / 账套本身","—","✗系统无此字段","单账套账套即机构；多账套需跨库合并"),
 ("D2","单价","GoodsStocks.Price","decimal","√系统原生",""),
 ("D2","金额","GoodsStocks.Total","decimal","√系统原生",""),
 ("D2","入库日期","GoodsStocks.intime","datetime","√系统原生",""),
 ("D2","剩余效期天数","ValidityPeriod − 统计基准日","—","※计算值","SQL 计算"),
 ("D3","单据号","BillIndex.BillCode","varchar(50)","√系统原生",""),
 ("D3","单据日期","BillIndex.BillDate","datetime","√系统原生",""),
 ("D3","单据类型","BillIndex.BillType","smallint","√系统原生","11=销售出库XS, 45=销售退货XT, 6=采购退货JT, 34=进货JH"),
 ("D3","审核状态","BillIndex.IFChecked","bit","√系统原生",""),
 ("D3","红冲状态","BillIndex.RedWord / IsRedWordNew","bit/tinyint","√系统原生",""),
 ("D3","客户编码/名称","btype.UserCode / FullName","varchar","√系统原生",""),
 ("D3","商品编码","ptype.UserCode (via SaleBill.PRec)","varchar","√系统原生",""),
 ("D3","批号","SaleBill.jobnumber","varchar(50)","√系统原生","★关键：D3 有批号字段，无需FIFO推算"),
 ("D3","数量","SaleBill.Qty","decimal(18,6)","√系统原生",""),
 ("D3","单位","SaleBill.unit (1=基本单位)","tinyint","√系统原生",""),
 ("D3","仓库","SaleBill.KRec → Stock","int","△名称缺失","同D2"),
 ("D3","单价/金额","SaleBill.SalePrice / TaxPrice / TaxTotal","decimal","√系统原生","TaxTotal为含税金额"),
 ("D4","医院编码/名称","btype.UserCode / FullName","varchar","√系统原生",""),
 ("D4","等级/类型","—","—","✗系统无此字段","系统无医院等级(三甲/二甲)字段"),
 ("D4","区域","btype.Area","int","△部分可用","多为0，需与Area表关联，实际使用率低"),
 ("D4","状态/是否停用","btype.deleted / StopSale","bit/int","√系统原生",""),
 ("D5","近效期预警阈值","—","—","✗系统无此字段","需外部参数化（默认30/60/90/180）"),
 ("D5","安全库存天数","—","—","✗系统无此字段","需外部参数（默认15）"),
 ("D5","采购提前期","—","—","✗系统无此字段","需外部参数（默认7）"),
 ("D5","目标覆盖天数","—","—","✗系统无此字段","需外部参数（默认30）"),
 ("D5","最小起订量","—","—","✗系统无此字段","ptype 无MOQ字段"),
 ("D5","包装/整件规格","ptype.if_tiny/TinyRate","decimal","△部分可用","耗材类全部为1，实际无整件包装概念"),
 ("D5","厂家最新效期","—","—","✗外部录入","系统无此字段，需人工维护"),
 ("D5","医院可接受最短剩余效期","—","—","✗外部录入","系统无此字段，需人工维护(默认180天)"),
 ("D5","库存上下限","UpperLowLimit.UpperLimit/LowLimit","decimal","✗数据为空","表结构存在但0条记录"),
 ("D6","采购订单号","OrderIndex.Billcode","varchar","√系统原生","XD前缀=300, JD前缀=301"),
 ("D6","商品编码","OrderBill.PRec → ptype","int","√系统原生",""),
 ("D6","订购数量","OrderBill.qty","decimal","√系统原生",""),
 ("D6","已到货数量","OrderBill.ReachQty","decimal","√系统原生",""),
 ("D6","在途数量","qty − ReachQty","—","※计算值",""),
 ("D6","预计到货日期","OrderIndex.ReachDate","datetime","√系统原生",""),
 ("D6","订单状态","OrderIndex.checked / BillOver","bit/tinyint","√系统原生",""),
]
df_map = pd.DataFrame(MAP_ROWS, columns=["数据项","需求字段","系统实际位置","字段类型","状态","说明/替代方案"])

# 关联关系
df_rel = pd.DataFrame([
 ("ptype.Rec","GoodsStocks.PRec","商品→批次库存","1:N","商品档案下的各批次"),
 ("ptype.Rec","SaleBill.PRec","商品→销售明细","1:N",""),
 ("ptype.Rec","OrderBill.PRec","商品→采购订单明细","1:N",""),
 ("ptype.Rec","UpperLowLimit.PRec","商品→库存上下限","1:N","表为空"),
 ("ptype.typeId","ptype.ParId","商品分类树自关联","1:N","ParId 为父节点 typeId"),
 ("SaleBill.BillID","BillIndex.BillID","销售明细→单据头","N:1",""),
 ("BillIndex.BRec","btype.Rec","单据→客户/医院","N:1",""),
 ("SaleBill.KRec","Stock.Rec","销售明细→仓库","N:1","Stock.Name 多为空"),
 ("GoodsStocks.KRec","Stock.Rec","批次库存→仓库","N:1",""),
 ("GoodsStocks.JobNumber","SaleBill.jobnumber","★批次关联键（商品编码+批号）","业务键","无外键约束，字符串匹配"),
 ("OrderBill.BillID","OrderIndex.BillID","订单明细→订单头","N:1",""),
 ("OrderIndex.BRec","btype.Rec","订单→供应商","N:1",""),
 ("BillIndex.KRec","Stock.Rec","单据头→仓库","N:1",""),
], columns=["主表.字段","从表.字段","关系","基数","说明"])

# S1 样例数据
df_sale = pd.read_sql("""
SELECT bi.BillCode AS 单据号, bi.BillDate AS 单据日期, bi.BillType AS 单据类型,
       bi.IFChecked AS 已审核, bi.RedWord AS 红冲,
       btype.UserCode AS 医院编码, btype.FullName AS 医院,
       pt.UserCode AS 商品编码, pt.FullName AS 商品, pt.Standard AS 规格,
       sb.jobnumber AS 批号, sb.Qty AS 数量, sb.unit AS 单位编码, sb.TaxTotal AS 含税金额
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID=bi.BillID
JOIN ptype pt ON sb.PRec=pt.Rec
JOIN btype ON bi.BRec=btype.Rec
WHERE pt.UserCode='01010001' AND btype.UserCode='00066'
  AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'
  AND bi.BillType=11 AND bi.draft=0
""", conn)
df_stock = pd.read_sql("""
SELECT pt.UserCode AS 商品编码, pt.FullName AS 商品, pt.Standard AS 规格,
       gs.JobNumber AS 批号, gs.OutFactoryDate AS 生产日期, gs.ValidityPeriod AS 有效期至,
       DATEDIFF(day,'2026-10-31',gs.ValidityPeriod) AS 剩余效期天数,
       gs.Qty AS 批次库存数量, gs.Price AS 批次单价, gs.Total AS 批次金额,
       gs.intime AS 入库日期, gs.KRec AS 仓库Rec, s.Name AS 仓库名称
FROM GoodsStocks gs
JOIN ptype pt ON gs.PRec=pt.Rec
JOIN Stock s ON gs.KRec=s.Rec
WHERE pt.UserCode='01010001'
""", conn)
conn.close()
for c in ["单据日期"]:
    df_sale[c] = df_sale[c].dt.strftime("%Y-%m-%d")
for c in ["生产日期","有效期至","入库日期"]:
    df_stock[c] = pd.to_datetime(df_stock[c]).dt.strftime("%Y-%m-%d").replace("NaT","(空)")

out = r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\S0_S1_结构探查与试取_2026-11-10.xlsx"
with pd.ExcelWriter(out, engine="openpyxl") as w:
    pd.DataFrame({"S0/S1 阶段说明":[
      "阶段：S0 结构探查 + S1 小样本试取（未跑全量、未下业务结论）",
      "账套：MD2025（美渡）｜数据库版本：SQL Server 2008 R2 10.50.1600.1",
      "库规模：773表 / 80视图 / 2467存储过程 / 外键 0 个 / 列注释 21 条",
      "重要：全库无外键约束，表间关系均靠业务字段隐式关联（本表'表关联关系'为人工梳理）",
      "S1 样本：商品01010001 肌钙蛋白I测试卡 × 医院00066 陕西天泓众合 × 2026-10",
      "S1 结论：D3 销售明细含批号字段(jobnumber)，可与 D2 批次库存(JobNumber)直接关联，无需FIFO推算",
      "生成时间：2026-11-10 15:30",
    ]}).to_excel(w, sheet_name="①阶段说明", index=False)
    df_map.to_excel(w, sheet_name="②字段映射表", index=False)
    df_rel.to_excel(w, sheet_name="③表关联关系", index=False)
    df_sale.to_excel(w, sheet_name="④S1_10月销售明细", index=False)
    df_stock.to_excel(w, sheet_name="⑤S1_批次库存", index=False)

print("已生成:", out)
print("字段映射 %d 条 / 关联关系 %d 条" % (len(df_map), len(df_rel)))
print("\n状态统计：")
print(df_map["状态"].value_counts().to_string())
