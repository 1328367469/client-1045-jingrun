CREATE  PROCEDURE GSP_AutoStopUse ( @BillID INT )
AS
    DECLARE @GoodsId INT ,
        @number VARCHAR(30) ,
        @Checker VARCHAR(30) ,
        @PRec ctId ,
        @Ord INT ,
        @KRec ctId ,
        @GRec ctId ,
        @ptypeid ctTypeId ,
        @KtypeId ctTypeId ,
        @price ctprice ,
        @providerid ctId ,
        @PtypeSource TINYINT ,
        @jobnumber ctShortStr ,
        @GermJobNumber ctShortStr ,
        @CheckReportNo ctShortStr ,
        @jobcode ctMidStr ,
        @GTypeId UNIQUEIDENTIFIER ,
        @StockUniqueid UNIQUEIDENTIFIER,
        @Qty  ctQTy,
        @nret INT,
        	@Registration VARCHAR(200),
@LotCustom1 ctshortstr,
@LotCustom2 ctshortstr,
@LotCustom3 ctqty,
@LotCustom4 ctqty,
@LotCustom5 ctdate
    DECLARE  @orderno INT
    BEGIN TRAN  StopUse
    DECLARE crGoodsId CURSOR
    FOR
        SELECT  
                g.PRec ,
                g.KRec ,
                g.Grec ,
                p.TypeId ptypeid ,
                k.typeid ktypeid ,
                g.costprice ,
                g.providerid ,
                g.ptypesource ,
                g.jobnumber ,
                g.GermJobNumber ,
                g.CheckReportNo ,
                g.jobcode ,
                kg.UID AS GTypeID ,
                g.StockUniqueid,
                o.Checker,
                o.UnqualifiedQty,
                g.ord
                  ,g.Registration,g.LotCustom1,g.LotCustom2,g.LotCustom3,g.LotCustom4,g.LotCustom5
        FROM    dbo.vBillIndex1 g 
                INNER JOIN GSP_OutBill o  ON  g.ord = o.Ord AND UnqualifiedQty > 0 AND g.GspId = o.GspId
                INNER JOIN ptype p ON g.PRec = p.Rec
                INNER JOIN stock k ON g.Krec = k.Rec
                LEFT JOIN klocation kg ON g.Grec = kg.Rec
        WHERE   g.BillID = @BillID
    OPEN   crGoodsId 
    FETCH NEXT FROM crGoodsId INTO  @PRec, @KRec, @GRec, @ptypeid,
        @KtypeId, @price, @providerid, @PtypeSource, @jobnumber,
        @GermJobNumber, @CheckReportNo, @jobcode, @GTypeID, @StockUniqueid,@Checker,@qty,@Ord,
        @Registration,@LotCustom1,@LotCustom2,@LotCustom3,@LotCustom4,@LotCustom5
    WHILE @@FETCH_STATUS = 0
        BEGIN          	
              --1、生成停售通知单，停售该批次药品 
              --产生单据编号
            SELECT  @Number = ''
            EXEC GSP_GetNumberValue '6', @Number OUTPUT
            SELECT  @Number = 'XT' + @Number 
            EXEC GSP_G_SetNumberValue '6', 1
            INSERT  gspz_pstopsale
                    ( number ,
                      ptypeid ,
                      pfullname ,
                      standard ,
                      produce ,
                      unit ,
                      qty ,
                      jobnumber ,
                      GermJobNumber ,
                      CheckReportNo ,
                      jobcode ,
                      checkresult ,
                      deal ,
                      notifyno ,
                      notifydate ,
                      dateno ,
                      address ,
                      departmente ,
                      efullname ,
                      date ,
                      KTypeId ,
                      KFullName ,
                      price ,
                      GoodsId ,
                      Billtype ,
                      producedate ,
                      validate ,
                      StopType ,
                      ProviderId ,
                      PtypeSource ,
                      GTypeID ,
                      StockUniqueid ,
                      OperCostPrice ,
                      Stopuse ,
                      ifcheck
                      ,Registration,LotCustom1,LotCustom2,LotCustom3,LotCustom4,LotCustom5
                    )
                    SELECT  @Number ,
                            p.typeid ,
                            p.Fullname ,
                            p.Standard ,
                            cs.FullName ,
                            p.Unit1 ,
                            @Qty ,
                            g.Jobnumber ,
                            g.GermJobNumber ,
                            g.CheckReportNo ,
                            g.jobcode ,
                            '出库复核发现疑似不合格，暂停销售' ,
                            '' ,
                            '' ,
                            CONVERT(VARCHAR(10), GETDATE(), 121) ,
                            '' ,
                            k.FullName ,
                            '' ,
                            @Checker ,
                            CONVERT(VARCHAR(10), GETDATE(), 121) ,
                            k.typeid ,
                            k.Fullname ,
                            @price ,
                            0 ,
                            6 ,
                            OutFactoryDate ,
                            ISNULL(CONVERT(VARCHAR(10), g.UsefulLifeMonth, 121),
                                   '') ,
                            1 ,
                            g.ProviderId ,
                            g.PtypeSource ,
                            kg.Uid GTypeID ,
                            g.StockUniqueid ,
                            0 ,
                            0 ,
                            1
                            ,Registration,LotCustom1,LotCustom2,LotCustom3,LotCustom4,LotCustom5
                    FROM    vBillIndex1 g
                            INNER JOIN ptype p ON g.PRec = p.Rec
                            INNER JOIN stock k ON g.Krec = k.Rec
                            INNER JOIN klocation kg ON g.Grec = kg.Rec
                            INNER JOIN cstype cs ON cs.Rec = p.Area
                    WHERE   g.BillID = @BillId AND g.Ord = @ord
                  
                    SELECT  @orderno = orderno
                    FROM    gspz_pstopsale
                    WHERE   number = @number
                    EXEC @nret = GSP_BJ_CreateStopSaledbd @BillType = 17,
                        @BillNumberIdPool = @orderno, @ptypeid = @ptypeid,
                        @KtypeId = @KtypeId, @bhgKtypeId = '', @Price = @price,
                        @ProviderId = @providerid, @PtypeSource = @PtypeSource,
                        @jobnumber = @jobnumber, @qty = @qty, @zrbhgckbz = 0, --0 不转入不合格药品仓库 1 转入不合格药品仓库
                        @zdr = '00000', @stopuse = 1,   --停售标志
                        @jobcode = @jobcode, @GermJobnumber = @GermJobNumber,
                        @CheckReportNo = @CheckReportNo,@AddFlag=1,
                                   	@Registration = @Registration,
	@LotCustom1 = @LotCustom1,
	@LotCustom2 = @LotCustom2,
	@LotCustom3 = @LotCustom3,
	@LotCustom4 = @LotCustom4,
	@LotCustom5 = @LotCustom5
	
	               IF @nret < 0
	               BEGIN
  					  CLOSE crGoodsId
				  	  DEALLOCATE crGoodsId	                 
					  ROLLBACK TRAN StopUse
					  RETURN -1	                 
	               END 
            FETCH NEXT FROM crGoodsId INTO  @PRec, @KRec, @GRec,
                @ptypeid, @KtypeId, @price, @providerid, @PtypeSource,
                @jobnumber, @GermJobNumber, @CheckReportNo, @jobcode, @GTypeID,
                @StockUniqueid,@Checker,@Qty,@Ord, @Registration,@LotCustom1,@LotCustom2,@LotCustom3,@LotCustom4,@LotCustom5
        END 
    CLOSE crGoodsId
    DEALLOCATE crGoodsId
    
    IF @@error = 0
    BEGIN
       COMMIT TRAN StopUse
       RETURN 0    	
    END
    ELSE
    BEGIN
      ROLLBACK TRAN StopUse
      RETURN -1
    END
    SET QUOTED_IDENTIFIER OFF
