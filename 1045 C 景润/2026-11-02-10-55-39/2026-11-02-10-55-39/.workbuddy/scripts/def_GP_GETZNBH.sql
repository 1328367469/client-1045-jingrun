/* 
	History:
		zhanxinyun@2015-03-18
			消除临时表中重复行，可能的表: #LastProviderId 和 #CCC
			最近进货商包含'受托代销入库'产生的业务	
		ZhanXinYun@2014-03-28:
			智能补货增加‘采购员’字段，该字段显示商品字典中商品对应的字段内容。		
*/
CREATE PROCEDURE [dbo].[GP_GETZNBH]
    (
      @Prec ctint ,
      @Krec ctint ,
      @PosIDrec ctint ,
      @buydays ctint ,
      @SaleDays ctint ,
      @loginuser ctint ,
      @Buybilltypelist VARCHAR(1000) ,
      @Salebilltypelist VARCHAR(1000) ,
      @ptype VARCHAR(20) = ''
	
	)
AS --商品,库存数量,可销数量,库存上限,库存下限,最近x天采购,最近y天销售,日均销售量,最近折后进价,最近供应商
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
	--ptypeid,kcqty,canqty,upperlimit,lowlimit,buyqty,saleqty,daysale,recprice,btypeid
    DECLARE @krecposid INT
    SELECT  @krecposid = ISNULL(PosId, 0)
    FROM    PosInfo
    WHERE   KRec = @Krec
    DECLARE @poscontype INT 
    SELECT  @poscontype = ISNULL(ConnectType, 0)
    FROM    PosInfo
    WHERE   PosId = @PosIDrec
	
    DECLARE @ptypeid cttypeid
    SELECT  @ptypeid = typeId
    FROM    ptype
    WHERE   rec = @Prec
	
    DECLARE @KPower INT
    SELECT  @KPower = SubValue
    FROM    sysdata
    WHERE   SubName = 'stockright'
    SELECT  *
    INTO    #Stock
    FROM    dbo.fn_KTypeRight(@loginuser)
    WHERE   deleted = 0 AND LEFT(typeId,1) NOT IN ('T','D','J','R') AND typeId <> '99999'
    select * into #Ptype from dbo.fn_PTypeRight(@loginuser) where deleted=0
    DECLARE @BPower INT
    SELECT  @KPower = SubValue
    FROM    sysdata
    WHERE   SubName = 'btyperight'
    SELECT  *
    INTO    #btype
    FROM    dbo.fn_BTypeRight(@loginuser)
    WHERE   deleted = 0
	
    CREATE TABLE #tmpPtype
        (
          prec INT ,
          ptypeid VARCHAR(26) ,
          recprice NUMERIC(18, 8)
        )
	
-- 	if @poscontype=0 and @krecposid>0 begin --门店最近进价
-- 		if @ptypeid='00000'
-- 			insert into #tmpPtype
-- 			select a.rec prec,a.typeid ptypeid,(select top 1 price from TrackSendPrice ts where ts.prec=a.rec and ts.PosID=@krecposid)
-- 			from ptype a
-- 			where a.sonnum=0 and a.deleted=0 and a.Status<>1
-- 		else
-- 			insert into #tmpPtype
-- 			select a.rec prec,a.typeid ptypeid,(select top 1 price from TrackSendPrice ts where ts.prec=a.rec and ts.PosID=@krecposid)
-- 			from ptype a
-- 			where a.typeid like @ptypeid+'%' and a.sonnum=0 and a.deleted=0 and a.Status<>1
-- 	end else begin
         --所有商品的最近进价都读取基本信息的 by  2012.05
    IF @ptypeid = '00000'       ----分开可以减少逻辑读
        INSERT  INTO #tmpPtype
                SELECT  a.rec prec ,
                        a.typeid ptypeid ,
                        recprice
                FROM    #Ptype a
                WHERE   a.sonnum = 0
                        AND a.deleted = 0
                        AND a.Status <> 1
                        AND typeId <> '00000'
                        AND type LIKE '%' + @ptype + '%'
                        AND dbo.GetBitValue(a.flags,25) =0
    ELSE
        INSERT  INTO #tmpPtype
                SELECT  a.rec prec ,
                        a.typeid ptypeid ,
                        recprice
                FROM    #Ptype a
                WHERE   a.typeId LIKE @ptypeid + '%'
                        AND a.sonnum = 0
                        AND a.deleted = 0
                        AND a.Status <> 1
                        AND typeId <> '00000'
                        AND type LIKE '%' + @ptype + '%'
                        AND dbo.GetBitValue(a.flags,25) =0
--	end
	 
	
    DECLARE @now DATETIME
    DECLARE @buybegin DATETIME
    DECLARE @salebegin DATETIME 
	SET @now =CONVERT(VARCHAR(10),GETDATE(),121)
    SET @buybegin = DATEADD(DAY, -@buydays, @now)
    SET @Salebegin = DATEADD(DAY, -@SaleDays, @now)
    SELECT  prec ,
            SUM(ISNULL(g.Qty, 0)) kcqty ,
            SUM(ISNULL(CASE WHEN g.StopUse = 0 THEN g.Qty
                            ELSE 0
                       END, 0)) kxqty                
    INTO    #goodsstocks
    FROM    GoodsStocks g INNER JOIN #Ptype p ON g.PRec=p.Rec
            INNER JOIN #stock k ON g.KRec = k.Rec
    WHERE   ( @Krec = 0
              OR KRec = @Krec
            )
            AND ( @BPower = 0
                  OR ProviderId IN ( SELECT rec
                                     FROM   #btype )
                )
            AND ( PRec IN ( SELECT  PRec
                            FROM    #tmpPtype ) )
    GROUP BY PRec
    SELECT  prec ,
            SUM(ISNULL(Qty, 0)) qty
    INTO    #DraftBillTable
    FROM    DraftBillTable e INNER JOIN #Ptype p ON e.PRec=p.Rec
    WHERE   ( @KPower = 0
              OR KRec IN ( SELECT   rec
                           FROM     #stock )
            )
            AND ( @Krec = 0
                  OR KRec = @Krec
                )
            AND ( @BPower = 0
                  OR ProviderId IN ( SELECT rec
                                     FROM   #btype )
                )
            AND StopUse = 0
            AND ( PRec IN ( SELECT  PRec
                            FROM    #tmpPtype ) )
    GROUP BY PRec 	 
    
    SELECT  prec ,
            SUM(ISNULL(Qty, 0)) qty
    INTO    #retailDraftBill
    FROM    retailDraftBill e INNER JOIN #Ptype p ON e.PRec=p.Rec
    WHERE   ( @KPower = 0
              OR KRec IN ( SELECT   rec
                           FROM     #stock )
            )
            AND ( @Krec = 0
                  OR KRec = @Krec
                )
            AND ( @BPower = 0
                  OR ProviderId IN ( SELECT rec
                                     FROM   #btype )
                )
            AND StopUse = 0
            AND ( PRec IN ( SELECT  PRec
                            FROM    #tmpPtype ) )
    GROUP BY PRec 
	
    SELECT  prec ,
            SUM(ISNULL(Qty, 0)) qty
    INTO    #RealTimeDraft
    FROM    RealTimeDraft e INNER JOIN #Ptype p ON e.PRec=p.Rec
    WHERE   ( @KPower = 0
              OR KRec IN ( SELECT   rec
                           FROM     #stock )
            )
            AND ( @Krec = 0
                  OR KRec = @Krec
                )
            AND ( @BPower = 0
                  OR ProviderId IN ( SELECT rec
                                     FROM   #btype )
                )
            AND StopUse = 0
            AND ( PRec IN ( SELECT  PRec
                            FROM    #tmpPtype ) )
    GROUP BY PRec 	
	
    DECLARE @Ktypeid cttypeid
    SELECT  @Ktypeid = typeid
    FROM    Stock
    WHERE   rec = @Krec
	
    DECLARE @tmpktypeid cttypeid
    IF @Krec = 0
        SET @tmpktypeid = 'A'
    ELSE
        SET @tmpktypeid = @Ktypeid
	
    SELECT  PRec ,
            ISNULL(max(UpperLimit), 0) upperlimit ,
            ISNULL(min(LowLimit), 0) lowlimit
    INTO    #UpperLowLimit
    FROM    UpperLowLimit e INNER JOIN #Ptype p ON e.PRec=p.Rec
    WHERE   ktypeid = @tmpktypeid
            AND ( PRec IN ( SELECT  PRec
                            FROM    #tmpPtype ) )
    GROUP BY PRec
	
	
    DECLARE @Allbilltypelist VARCHAR(2000)
    SET @Allbilltypelist = @Buybilltypelist + ',' + @Salebilltypelist
	
    DECLARE @allbilltype TABLE ( billtype INT )
    INSERT  INTO @Allbilltype
            SELECT  objectId billtype
            FROM    GetBillTypeTable(@Allbilltypelist)
	
    DECLARE @buybilltype TABLE ( billtype INT )
    INSERT  INTO @buybilltype
            SELECT  objectId billtype
            FROM    GetBillTypeTable(@buybilltypelist)
	
    DECLARE @Salebilltype TABLE ( billtype INT )
    INSERT  INTO @Salebilltype
            SELECT  objectId billtype
            FROM    GetBillTypeTable(@Salebilltypelist)
	
    DECLARE @minbegindate DATETIME
    IF @buybegin > @salebegin
        SET @minbegindate = @salebegin
    ELSE
        SET @minbegindate = @buybegin
	
    SELECT  prec ,
            SUM(CASE WHEN BillType IN ( 34, 6, 204, 205,511,512 )
                          AND BillDate >= @buybegin THEN ISNULL(Qty, 0)
                     ELSE 0
                END) buyqty ,
            SUM(CASE WHEN BillType IN ( 211, 11, 45, 201, 202, 151, 152,501,502 )
                          AND BillDate >= @salebegin THEN ISNULL(-Qty, 0)
                     ELSE 0
                END) saleqty ,
            SUM(CASE WHEN BillDate >= CONVERT(VARCHAR(10), DATEADD(dd, -7,
                                                              GETDATE()), 121)
                          AND BillType IN ( 211, 11, 45, 201, 202, 151, 152 ,501,502)
                     THEN -Qty
                     ELSE 0
                END) WQty ,
            SUM(CASE WHEN BillDate >= CONVERT(VARCHAR(10), DATEADD(dd, -30,
                                                              GETDATE()), 121)
                          AND BillType IN ( 211, 11, 45, 201, 202, 151, 152,501,502)
                     THEN -Qty
                     ELSE 0
                END) MQty ,
            SUM(CASE WHEN BillDate >= CONVERT(VARCHAR(10), DATEADD(dd, -90,
                                                              GETDATE()), 121)
                          AND BillType IN ( 211, 11, 45, 201, 202, 151, 152 ,501,502)
                     THEN -Qty
                     ELSE 0
                END) QQty ,
            SUM(CASE WHEN BillDate >= CONVERT(VARCHAR(10), DATEADD(dd, -365,
                                                              GETDATE()), 121)
                          AND BillType IN ( 211, 11, 45, 201, 202, 151, 152 ,501,502)
                     THEN -Qty
                     ELSE 0
                END) YQty
    INTO    #InOutstocktable1
    FROM    InOutstocktable e INNER JOIN #Ptype p ON e.PRec=p.Rec
    WHERE   billtype IN ( SELECT    *
                          FROM      @allbilltype )
            AND  KRec IN ( SELECT   rec
                               FROM     #stock )
            AND ( @Krec = 0
                  OR KRec = @Krec
                )
            AND ( @BPower = 0
                  OR brec IN ( SELECT   rec
                               FROM     #btype )
                )
            AND ( BillDate >= @minbegindate
                  OR BillDate >= CONVERT(VARCHAR(10), DATEADD(dd, -365,
                                                              GETDATE()), 121)
                )
            AND BillDate <= @now
            AND ( PRec IN ( SELECT  PRec
                            FROM    #tmpPtype ) )
    GROUP BY PRec
	    
    SELECT PRec,MAX(BillID) BillID
    INTO  #tmpMax
		FROM  dbo.InOutstocktable e  
		WHERE Audited =1 AND BillType in (34,204,511)
		  AND prec IN (SELECT prec FROM #tmpPtype )
		GROUP BY  PRec 
		
		 
		 
	SELECT i.PRec,i.BRec,i.BillDate,i.BillID,SUM(i.Qty) qty
	INTO #LastProviderId
	FROM #tmpMax
	a INNER JOIN  InOutstocktable i
	ON  i.BillID = a.BillID AND i.PRec = a.PRec
	WHERE 	 EXISTS (SELECT 1 FROM  Stock WHERE Rec = i.KRec AND LEFT(typeId,1) NOT IN ('T','R') )	
	GROUP BY  i.PRec,i.BRec,i.BillDate,i.BillID
	
	 
		DROP  TABLE #tmpMax
	select prec ,SUM(ISNULL(a.Qty, 0)) Centerqty--配送中心库存
		into #CCC
		FROM  GoodsStocks  a INNER JOIN  Stock k ON  a.KRec = k.Rec 
		WHERE k.Flag = 0 AND k.deleted = 0 AND k.typeId<>'99999' AND a.StopUse = 0
		AND a.PRec IN ( SELECT  PRec  FROM    #tmpPtype )
		AND @poscontype = 0 AND @PosIDrec>0
		GROUP BY  PRec
	UNION ALL 
	SELECT PRec,SUM(Qty) Centerqty
		FROM  CenterStock e  
		WHERE @poscontype = 1 AND  @PosIDrec>0
		GROUP BY  PRec
	   
--added by zhanxinyun@2015-03-18
--消除表中重复行，可能的表: #LastProviderId 和 #CCC 
	select IDENTITY(INT,1,1) iOrd,*
		into #CCC2
		from #CCC
	Delete from #CCC2 Where iOrd Not In (Select max(iOrd) From #CCC2 Group by PRec) --,Centerqty
	 
    SELECT  p.prec ,
            p.ptypeid ,
            ISNULL(g.kcqty, 0) kcqty ,
            ISNULL(c.Centerqty, 0) Centerqty ,
            ( ISNULL(g.kxqty, 0) + ISNULL(db.qty, 0) + ISNULL(rd.qty, 0)
              + ISNULL(rt.qty, 0) ) canqty ,
            ISNULL(lim.upperlimit, 0) upperlimit ,
            ISNULL(lim.lowlimit, 0) lowlimit ,
            ISNULL(i.buyqty, 0) buyqty ,
            ISNULL(i.saleqty, 0) saleqty ,
            ISNULL(saleqty, 0) / @SaleDays daysale ,
            p.recprice ,
            CAST(0 AS NUMERIC(18, 4)) acneedqty ,
            ISNULL(b.typeId,'') btypeid ,
            l.BillDate LastBuyDate,
            ISNULL(l.Qty,0) LastBuyQty,            
            ISNULL(ep.FullName, '') AS GoodsUser ,--采购员 added by zxy@2014-03-28
            i.WQty,i.MQty,i.QQty,i.YQty
    FROM    #tmpPtype p
            LEFT JOIN #goodsstocks g ON g.prec = p.prec
            LEFT JOIN #DraftBillTable db ON db.prec = p.prec
            LEFT JOIN #retailDraftBill rd ON rd.prec = p.prec
            LEFT JOIN #RealTimeDraft rt ON rt.prec = p.prec
            LEFT JOIN #UpperLowLimit lim ON lim.prec = p.prec
            LEFT JOIN #InOutstocktable1 i ON i.prec = p.prec
            LEFT JOIN #LastProviderId l ON l.prec = p.prec
            LEFT JOIN btype b ON l.brec = b.rec
            LEFT JOIN GoodsUserList gu ON gu.PRec = p.prec  --added by zxy@2014-03-28
            LEFT JOIN employee ep ON ep.Rec = gu.ERec
            LEFT JOIN #CCC2 c ON p.prec = c.Prec
