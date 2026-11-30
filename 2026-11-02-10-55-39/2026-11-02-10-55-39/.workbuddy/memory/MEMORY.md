# 项目长期备忘

## 千方百剂数据库连接
- 环境：本机 SQL Server 2008 R2 (RTM 10.50.1600.1, x86)，命名实例 `SQL2008`
- 实际连接参数：Server=127.0.0.1, Port=55180, UID=sa, PWD=123, Database=JRZL
- 注意：不能用默认 1433 端口（动态端口）；驱动用 pyodbc + "SQL Server Native Client 10.0"，pymssql 不兼容
- 可复用模块：`.workbuddy/scripts/db.py`（默认连 JRZL，其他账套传库名）
- 各账套分工（结构相同，均 773 张表）：
  - MD2025 = 美渡（医院直销主力：空军986医院、西京、唐都、西京口腔等）
  - JRHY = 景润汇元（森工医院、铜川市人民医院南/北区）
  - THZH = 天泓众合（咸阳市第一人民医院）
  - JRZL = 景润智疗（销售走经销商国药控股元和华盛，无医院直销）
  - QFMASTER、MD2025 等为配套库
- 出库/销售表结构：单据头 BillIndex（BillID/BillDate/BRec→btype客户/BillType/draft），明细 SaleBill（PRec→ptype商品/Qty/TaxTotal），BillType=11 为销售出库(XS前缀)，45=XT销售退货，6=JT采购退货，34=JH进货
- 出库月报脚本：`.workbuddy/scripts/outbound_report.py`（2026-11-02 生成 9-10月医院耗材增减报告）

## 千方百剂 数据口径铁律（踩过坑，勿再犯）
1. **无按年/按月分表**，归档表全部 0 行 → 直接查主表即可，不要去找历史表。
2. **`InOutstocktable` 是全部出入库流水总表**，Qty 带符号（出库为负）。勾稽式：期初(IniGoodsStocks) + Σ流水 = Σ GoodsStocks。
3. **`Stock.Name` 除"不合格品仓库"外全为空串**，仓库名必须用 `Stock.FullName` / `UserCode`（00001 冷链、00002 常温、99999 不合格品）。
4. **`SaleBill.unit` 恒为数字 1**，不代表单位；单位取 `ptype.Unit1`。UnitRate1 恒=1，无需单位换算。
5. **无货主字段**；货主概念 = `Stock.UserCode` 以 J 开头（借出仓）/ R 开头（借入仓）。
6. **批号在 `SaleBill.jobnumber` 行上，无独立批次子表**。批次级命中率仅 ~54~64%（库存表只存余额不存历史，已售罄批次必然命中不了）→ 不可宣称全量批次级实测。
7. **系统参数总表 `sysdata`**；近效期/预警/停售相关开关全部 =0（未启用），`ptype.BeforeStopDays` 全 =0，`UpperLowLimit` 0 行。
   → 系统没有可用的"官方阈值"，必须外部参数化，并如实标注"系统未配置"。
8. **`ptype.SafeStockDays` 45 个耗材商品全 =30**，但不参与补货计算（仅供参考）。`cgday/zdday` 是 GSP 养护天数，**不是采购提前期**。
9. **智能补货官方口径** `GP_GETZNBH`：可用库存 = 非停用批次库存 + 草稿单 + 零售草稿 + 实时草稿；日均销量 = 期间销量 ÷ @SaleDays。
10. **★分类口径陷阱**：`ptype` 分类与商品同表（`sonnum>0` 分类 / `=0` 商品）。84 个商品直挂根节点 00000 无分类，
    却贡献了 98.9% 的销量（心电电极 00038 等）；"耗材"三节点 00007/8/12 只覆盖 1.1%。**按分类筛会漏掉销量主体。**
11. **重复档案严重**：同名多码（心电电极 6 个未删除码、单位片/盒/袋混用）→ 统计前必须先定归并规则。
