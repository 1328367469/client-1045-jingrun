-- ============================================================
-- 脚本1 只读结构抽取 SQL（千方百计 / SQL Server 2008 R2 兼容）
-- 全程无写操作；仅系统目录视图与 SELECT；大表请配合 TOP/分批
-- 目标库示例：MD2025（美渡）；替换库名即可用于 JRZL/JRHY/THZH/QFMASTER
-- ============================================================

-- Q0 实例与库清单
SELECT d.database_id, d.name, d.create_date, d.state_desc,
       (SELECT COUNT(*) FROM sys.tables t WHERE t.database_id IS NULL) AS dummy
FROM sys.databases d
ORDER BY d.database_id;
-- 各库用户表数量（判断业务账套）
SELECT d.name AS dbname, COUNT(t.object_id) AS user_tables
FROM sys.databases d
LEFT JOIN [MD2025].sys.tables t ON 1=0   -- 逐库替换执行更稳妥：
GROUP BY d.name;
-- 逐库版本（示例 MD2025）：SELECT @@VERSION;

-- Q1 表级：schema、行数、主键、自增、时间
SELECT s.name AS schema_name, t.name AS table_name, t.create_date, t.modify_date,
       p.rows AS row_count,
       CASE WHEN EXISTS (SELECT 1 FROM sys.key_constraints k WHERE k.parent_object_id=t.object_id AND k.type='PK') THEN 1 ELSE 0 END AS has_pk,
       CASE WHEN EXISTS (SELECT 1 FROM sys.columns c WHERE c.object_id=t.object_id AND c.is_identity=1) THEN 1 ELSE 0 END AS has_identity
FROM sys.tables t
JOIN sys.schemas s ON t.schema_id=s.schema_id
JOIN sys.partitions p ON t.object_id=p.object_id AND p.index_id IN (0,1)
ORDER BY p.rows DESC;
-- 视图与同义词
SELECT s.name AS schema_name, o.name AS object_name, o.type_desc
FROM sys.objects o JOIN sys.schemas s ON o.schema_id=s.schema_id
WHERE o.type IN ('V','SN');

-- Q2 字段级：类型、长度、精度、可空、自增、计算列、默认值、排序规则
SELECT c.column_id, c.name AS column_name, ty.name AS type_name,
       c.max_length, c.precision, c.scale, c.is_nullable, c.is_identity,
       c.is_computed, cc.definition AS computed_def,
       dc.definition AS default_def, c.collation_name,
       ep.value AS column_comment
FROM sys.columns c
JOIN sys.types ty ON c.user_type_id=ty.user_type_id
LEFT JOIN sys.computed_columns cc ON cc.object_id=c.object_id AND cc.column_id=c.column_id
LEFT JOIN sys.default_constraints dc ON dc.parent_object_id=c.object_id AND dc.parent_column_id=c.column_id
LEFT JOIN sys.extended_properties ep ON ep.major_id=c.object_id AND ep.minor_id=c.column_id AND ep.major_id>0
WHERE c.object_id=OBJECT_ID('dbo.ptype')      -- 逐表替换
ORDER BY c.column_id;

-- Q3 外键（注意：该系统实测外键=0）
SELECT fk.name, tp.name AS parent_table, cp.name AS parent_col,
       tr.name AS ref_table, cr.name AS ref_col
FROM sys.foreign_keys fk
JOIN sys.foreign_key_columns fkc ON fk.object_id=fkc.constraint_object_id
JOIN sys.tables tp ON fk.parent_object_id=tp.object_id
JOIN sys.tables tr ON fk.referenced_object_id=tr.object_id
JOIN sys.columns cp ON fkc.parent_object_id=cp.object_id AND fkc.parent_column_id=cp.column_id
JOIN sys.columns cr ON fkc.referenced_object_id=cr.object_id AND fkc.referenced_column_id=cr.column_id;

-- Q4 索引（含包含列）
SELECT i.name, t.name AS table_name, i.type_desc, i.is_unique,
       STUFF((SELECT ','+c.name FROM sys.index_columns ic JOIN sys.columns c
              ON ic.object_id=c.object_id AND ic.column_id=c.column_id
              WHERE ic.object_id=i.object_id AND ic.index_id=i.index_id AND ic.is_included_column=0
              FOR XML PATH('')),1,1,'') AS key_cols,
       STUFF((SELECT ','+c.name FROM sys.index_columns ic JOIN sys.columns c
              ON ic.object_id=c.object_id AND ic.column_id=c.column_id
              WHERE ic.object_id=i.object_id AND ic.index_id=i.index_id AND ic.is_included_column=1
              FOR XML PATH('')),1,1,'') AS included_cols
FROM sys.indexes i JOIN sys.tables t ON i.object_id=t.object_id
WHERE i.index_id>0;

-- Q5 视图/存储过程定义（只读查看，绝不 EXEC）
SELECT o.name, o.type_desc, m.definition
FROM sys.sql_modules m JOIN sys.objects o ON m.object_id=o.object_id
WHERE o.type IN ('V','P')
  AND (o.name LIKE '%ZNBH%' OR o.name LIKE '%LowLimit%' OR m.definition LIKE '%ValidityPeriod%')
ORDER BY o.type_desc, o.name;
-- 官方口径重点对象（只读）：GP_GETZNBH（智能补货）、Y_LowLimitBulidBill（补货建单）、gpz_pstopsale（停售批次台账）

-- Q6 分表/归档识别（名称含年份/归档关键词）
SELECT t.name, SUM(p.rows) AS total_rows, MAX(t.create_date) AS created
FROM sys.tables t JOIN sys.partitions p ON t.object_id=p.object_id AND p.index_id IN (0,1)
WHERE t.name LIKE '%20[0-9][0-9]%' OR t.name LIKE '%2[0-9][0-9][0-9][0-9][0-9]%'
   OR t.name LIKE '%bak%' OR t.name LIKE '%Bak%' OR t.name LIKE '%hist%'
   OR t.name LIKE '%Hist%' OR t.name LIKE '%temp%' OR t.name LIKE '%Temp%' OR t.name LIKE '%arch%'
GROUP BY t.name ORDER BY total_rows DESC;
-- 结论参考：无按年月分表；Bak/Temp/History 全 0 行 → 历史数据全部在主表

-- Q7 枚举统计 SQL 生成器（只生成不执行）
SELECT 'SELECT ''' + c.name + ''', ' + c.name + ', COUNT(*) FROM dbo.BillIndex GROUP BY ' + c.name + ';' AS enum_sql
FROM sys.columns c JOIN sys.types ty ON c.user_type_id=ty.user_type_id
WHERE c.object_id=OBJECT_ID('dbo.BillIndex') AND ty.name IN ('tinyint','smallint','bit','int');

-- Q8 数据画像模板（逐表：行数/日期范围/关键空值率）
SELECT COUNT(*) AS rows_, MIN(bi.BillDate) AS min_date, MAX(bi.BillDate) AS max_date,
       SUM(CASE WHEN bi.IFChecked=1 THEN 0 ELSE 1 END) AS unaudited,
       SUM(CASE WHEN bi.RedWord=1 THEN 1 ELSE 0 END) AS red_word
FROM dbo.BillIndex bi WITH (NOLOCK);
-- 批次画像：
SELECT COUNT(*) AS lots, SUM(CASE WHEN JobNumber IS NULL OR LTRIM(RTRIM(JobNumber))='' THEN 1 ELSE 0 END) AS lot_blank,
       SUM(CASE WHEN ValidityPeriod IS NULL THEN 1 ELSE 0 END) AS shelf_null,
       SUM(CASE WHEN ValidityPeriod < '2026-10-31' THEN 1 ELSE 0 END) AS expired
FROM dbo.GoodsStocks WITH (NOLOCK);
-- 批号命中率（2026-10）：
WITH s AS (SELECT LTRIM(RTRIM(sb.jobnumber)) lot, COUNT(*) n FROM dbo.SaleBill sb WITH (NOLOCK)
           JOIN dbo.BillIndex bi ON sb.BillID=bi.BillID
           WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
             AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01' GROUP BY LTRIM(RTRIM(sb.jobnumber))),
     k AS (SELECT LTRIM(RTRIM(JobNumber)) lot FROM dbo.GoodsStocks WITH (NOLOCK) GROUP BY LTRIM(RTRIM(JobNumber)))
SELECT (SELECT COUNT(*) FROM s) AS sale_lots,
       (SELECT COUNT(*) FROM s WHERE lot IN (SELECT lot FROM k)) AS hit_lots;
