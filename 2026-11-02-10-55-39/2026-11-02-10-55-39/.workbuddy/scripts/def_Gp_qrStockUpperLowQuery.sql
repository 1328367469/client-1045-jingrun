CREATE PROC Gp_qrStockUpperLowQuery
    (
      @szKtypeId VARCHAR(25)  ,
      @BaseInfo1 VARCHAR(66) = '' ,
      @BaseInfo2 VARCHAR(30) = '' ,
      @BaseInfo3 VARCHAR(26) = '' ,
      @BaseInfo4 VARCHAR(20) = '' ,
      @BaseInfo5 VARCHAR(66) = '' ,
      @BaseInfo6 VARCHAR(256) = '' ,
      @BaseInfo7 VARCHAR(66) = '' ,
      @BaseInfo8 VARCHAR(256) = '' ,
      @BaseInfo9 VARCHAR(256) = '' ,
      @BaseInfo10 VARCHAR(256) = '' ,
      @BaseInfo11 VARCHAR(256) = '' ,
      @BaseInfo12 VARCHAR(256) = '' ,
      @BaseInfo13 VARCHAR(256) = '' ,
      @BaseInfo14 VARCHAR(256) = '' ,
      @BaseInfo15 INTEGER = -1 ,
      @ERec INT = 0
    )
AS
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
    DECLARE @Sql1 VARCHAR(8000) ,
        @SQLWhere VARCHAR(8000)
    DECLARE @tmpKtypeId VARCHAR(26)
    CREATE TABLE #Temp1
        (
          typeid VARCHAR(25) ,
          qty NUMERIC(18, 4) ,
          upperlimit NUMERIC(18, 4) ,
          lowLimit NUMERIC(18, 4)
        )
    CREATE TABLE #Temp2
        (
          typeid VARCHAR(25) ,
          qty NUMERIC(18, 4) ,
          upperlimit NUMERIC(18, 4) ,
          lowLimit NUMERIC(18, 4)
        )
 
    DECLARE @szKtypeid1 VARCHAR(25)
    IF ( ( @szKtypeid = '' )
         OR ( @szKtypeid = '%' )
       )
        SET @szKtypeid1 = 'A'
    ELSE
        SET @szKtypeid1 = @szKtypeid
    SET @tmpKtypeId = @szKtypeid + '%'
   
    CREATE TABLE #TABLEKK
        (
          REC INT ,
          OBJECTID VARCHAR(50)
        )
    CREATE TABLE #tmpPtype
        (
          typeid VARCHAR(50) ,
          REC INT
        )
	
	
    INSERT  INTO #tableKK
            SELECT  Rec ,
                    typeid objectId
            FROM    dbo.fn_KTypeRight(@ERec)
            WHERE   typeid NOT LIKE '[DTCR]%'
                    AND StockUse <> 1
    IF @szKtypeid1 <> 'A'
        BEGIN
            DELETE  FROM #tablekk
            WHERE   objectId NOT LIKE @tmpKtypeId
        END
    INSERT  INTO #tableKK
            SELECT  0 ,
                    'A'
   
    CREATE TABLE #tempGoodsstocks
        (
          qty NUMERIC(18, 4) ,
          ktypeid VARCHAR(50) ,
          Ptypeid VARCHAR(50)
        )
   
SELECT * INTO #ptype  FROM dbo.fn_PTypeRight(@ERec)
    SELECT  @SQLWhere = ''
    IF @BaseInfo1 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.fullname like ' + CHAR(39)
                + '%' + @baseinfo1 + '%' + CHAR(39) 
    IF @BaseInfo2 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.PYZJM like ' + CHAR(39) + '%'
                + @baseinfo2 + '%' + CHAR(39)
    IF @BaseInfo3 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.usercode like ' + CHAR(39)
                + '%' + @baseinfo3 + '%' + CHAR(39)
    IF @baseinfo4 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.Type like ' + CHAR(39) + '%'
                + @baseinfo4 + '%' + CHAR(39)
    IF @baseinfo5 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.standard like ' + CHAR(39)
                + '%' + @baseinfo5 + '%' + CHAR(39)
    IF @baseinfo6 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and (p.unit1 like ' + CHAR(39) + '%'
                + @baseinfo6 + '%' + CHAR(39) + ' or p.unit2 like ' + CHAR(39)
                + '%' + @baseinfo6 + '%' + CHAR(39) + ' or p.unit3 like '
                + CHAR(39) + '%' + @baseinfo6 + '%' + CHAR(39) + ')'
    IF @baseinfo7 <> ''
        SELECT  @SQLWhere = @SQLWhere
                + ' and p.ARea in (select rec from cstype where fullname = '
                + CHAR(39) + @baseinfo7 + CHAR(39) + ')'
    IF @baseinfo8 <> ''
        SELECT  @SQLWhere = @SQLWhere
                + ' and p.Rec in(select distinct PRec from pbarcode where BarCode like '
                + CHAR(39) + '%' + @baseinfo8 + '%' + CHAR(39) + ')'
    IF @baseinfo9 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.name like ' + CHAR(39) + '%'
                + @baseinfo9 + '%' + CHAR(39)
    IF @baseinfo10 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.namepy like ' + CHAR(39) + '%'
                + @baseinfo10 + '%' + CHAR(39)
    IF @baseinfo11 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.permitno like ' + CHAR(39)
                + '%' + @baseinfo11 + '%' + CHAR(39)
    IF @baseinfo12 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.proarea like ' + CHAR(39)
                + '%' + @baseinfo12 + '%' + CHAR(39)
    IF @baseinfo13 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.StorageCondition like '
                + CHAR(39) + '%' + @baseinfo13 + '%' + CHAR(39)
    IF @baseinfo14 <> ''
        SELECT  @SQLWhere = @SQLWhere + ' and p.Comment like ' + CHAR(39)
                + '%' + @baseinfo14 + '%' + CHAR(39)
    IF @baseinfo15 <> -1
        SELECT  @SQLWhere = @SQLWhere + ' and p.Conserve =' + CHAR(39)
                + CONVERT(VARCHAR, @baseinfo15) + CHAR(39)
    SELECT  @SQLWhere = @SQLWhere + ' and p.sonnum=0 '
    EXECUTE('insert #tmpPtype SELECT p.typeId ,Rec    FROM #ptype p '
    +'WHERE p.Deleted = 0 and dbo.GetBitValue(flags,25) = 0 ' + @SQLWhere)
    IF @szKtypeid1 = 'A'
        BEGIN
            INSERT  INTO #tempGoodsstocks
                    SELECT  SUM(a.Qty) QTY ,
                            'A' Ktypeid ,
                            c.typeid Ptypeid
                    FROM    goodsstocks a ,
                            stock b ,
                            #tmpPtype c
                    WHERE   a.Krec = b.rec
                            AND a.prec = c.rec
                            AND KRec IN ( SELECT    Rec
                                          FROM      #tablekk )
                    GROUP BY c.typeid
        END
    ELSE
        BEGIN
            INSERT  INTO #tempGoodsstocks
                    SELECT  SUM(a.Qty) QTY ,
                            b.typeId Ktypeid ,
                            c.typeid Ptypeid
                    FROM    goodsstocks a ,
                            stock b ,
                            #tmpPtype c
                    WHERE   a.Krec = b.rec
                            AND a.prec = c.rec
                            AND KRec IN ( SELECT    Rec
                                          FROM      #tablekk )
                    GROUP BY c.typeid ,
                            b.typeId
        END
        
        
    INSERT  INTO #Temp2
            SELECT  a.typeid ,
                    SUM(b.qty) qty ,
                    CAST(0 AS NUMERIC(18, 4)) AS upperlimit ,
                    CAST(0 AS NUMERIC(18, 4)) AS lowLimit -- into #Temp2
            FROM    #tmpPtype a ,
                    #tempGoodsstocks b
            WHERE   a.typeid = b.ptypeid
                    AND b.Ktypeid LIKE @tmpKtypeId
            GROUP BY typeid
    INSERT  INTO #Temp2
            ( typeid ,
              qty ,
              upperlimit ,
              lowLimit
            )
            SELECT  a.typeid ,
                    0 ,
                    0 ,
                    0
            FROM    #tmpPtype a
            
    INSERT  INTO #Temp2
            ( typeid ,
              qty ,
              upperlimit ,
              lowLimit
            )
            SELECT  a.typeid ,
                    0 ,
                    SUM(upperlimit) upperlimit ,
                    SUM(lowLimit) lowLimit
            FROM    #tmpPtype a ,
                    upperlowLimit c
            WHERE   c.ktypeid IN ( SELECT   ObjectId
                                   FROM     #tableKK )
                    AND c.ktypeid = @szktypeid1
                    AND a.rec = c.PRec
            GROUP BY typeid
            
                        
    SELECT  p.typeid ptypeid ,
            ISNULL(ls.qty, 0) qty ,
            ISNULL(ls.upperlimit, 0) upperlimit ,
            ISNULL(ls.lowLimit, 0) lowLimit
    FROM    ( SELECT    typeid ,
                        SUM(qty) qty ,
                        SUM(upperlimit) upperlimit ,
                        SUM(lowLimit) lowLimit
              FROM      #Temp2
              GROUP BY  typeid
            ) ls ,
            dbo.fn_Ptypeall('') p
    WHERE   p.typeid = ls.typeid
            AND dbo.GetBitValue(p.flags, 25) = 0
    ORDER BY p.RowOrd
    
    DROP TABLE #Temp2              
    DROP TABLE #tmpPtype              
    DROP TABLE #tempGoodsstocks              
    DROP TABLE #Temp1              
    DROP TABLE #tableKK              
        
