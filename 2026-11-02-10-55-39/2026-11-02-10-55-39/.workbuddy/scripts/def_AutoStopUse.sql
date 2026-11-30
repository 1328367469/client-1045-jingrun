Create  procedure   AutoStopUse
(
  @connecttype int
)
AS
       declare @GoodsId int ,
               @number  varchar(30),
               @OverValidityStop varchar(10),
 					 @PRec ctId,
					 @KRec ctId,
					@GRec ctId,
           @ptypeid ctTypeId ,
           @KtypeId ctTypeId,
           @price ctprice,
           @providerid ctId,
           @PtypeSource tinyint,	     	     
           @jobnumber ctShortStr,
           @GermJobNumber ctShortStr,
			@CheckReportNo ctShortStr,
			@jobcode ctMidStr,
           @GTypeId uniqueidentifier,
           @StockUniqueid uniqueidentifier,
           @Registration VARCHAR(200),@LotCustom1 ctshortstr,@LotCustom2 ctshortstr,@LotCustom3 ctqty,@LotCustom4 ctqty,
            @LotCustom5 ctdate
		declare @qty ctqty,@orderno int
       exec gp_getsubvalue 'OverValidityStop',@OverValidityStop output 
       if @OverValidityStop <>'1' return 0
   begin tran 
----   select *from goodsstocks
--select * from vposinfo
       declare crGoodsId  cursor 
       for
       select g.GoodsId,g.PRec,g.KRec,g.Grec,p.TypeId ptypeid,k.typeid ktypeid,g.price,g.providerid,g.ptypesource,g.jobnumber,
       g.GermJobNumber,g.CheckReportNo,g.jobcode,kg.UID as GTypeID,g.StockUniqueid
       ,Registration,LotCustom1,LotCustom2,LotCustom3,LotCustom4,LotCustom5
	from GoodsStocks g inner join ptype p on g.PRec = p.Rec inner join stock k on g.Krec = k.Rec 
       left join klocation kg on g.Grec = kg.Rec
       left join vposinfo vp on ((g.Krec = vp.KRec) or (k.typeid = 'C'+vp.ktypeid)) and vp.deleted =0
       where  dateadd(day,-p.beforestopdays,g.ValidityPeriod) < getdate() and g.stopuse = 0 and g.type not in('T','D','J','R') and (@connecttype=1 or isnull(vp.connecttype,0) =0) AND StockUse=0
       open   crGoodsId 
       fetch next from crGoodsId into @GoodsId,@PRec,@KRec,@GRec,@ptypeid,@KtypeId,@price,@providerid,@PtypeSource,
       @jobnumber,@GermJobNumber,@CheckReportNo,@jobcode,@GTypeID,@StockUniqueid,
       @Registration,@LotCustom1,@LotCustom2,@LotCustom3,@LotCustom4,@LotCustom5
       while @@FETCH_STATUS = 0  
       begin          
               --药品暂停销售
             if dbo.fn_IsFood()=1
				 UPDATE GOODSSTOCKS SET STOPUSE = 1 
				 WHERE Prec=@pRec and KRec=@KRec and price=@price and providerid=@providerid and ptypesource=@PtypeSource and jobnumber=@jobnumber 
				 and GRec=@GRec and StockUniqueid=@StockUniqueid and  GermJobNumber = @GermJobNumber and CheckReportNo=@CheckReportNo
				 and jobcode=@jobcode  and 	Registration = @Registration  and LotCustom1 = @LotCustom1  and LotCustom2 = @LotCustom2
	             and LotCustom3 = @LotCustom3  and LotCustom4 = @LotCustom4 
	             and ((LotCustom5 is null or @LotCustom5 is null ) or (LotCustom5 = @LotCustom5))
			 else
				UPDATE GOODSSTOCKS SET STOPUSE = 2 
				 WHERE Prec=@pRec and KRec=@KRec and price=@price and providerid=@providerid and ptypesource=@PtypeSource and jobnumber=@jobnumber 
				 and GRec=@GRec and StockUniqueid=@StockUniqueid and  GermJobNumber = @GermJobNumber and CheckReportNo=@CheckReportNo
				 and jobcode=@jobcode			and 	Registration = @Registration  and LotCustom1 = @LotCustom1  and LotCustom2 = @LotCustom2
	             and LotCustom3 = @LotCustom3  and LotCustom4 = @LotCustom4 
	             and ((LotCustom5 is null or @LotCustom5 is null ) or (LotCustom5 = @LotCustom5))
              --1、生成停售通知单，停售该批次药品 
              --产生单据编号
             select @Number = ''
             exec GSP_GetNumberValue '6',@Number output
             select @Number = 'XT' + @Number 
             exec GSP_G_SetNumberValue '6' , 1
             Insert gspz_pstopsale 
                  (  number ,
                     ptypeid ,
                     pfullname,
                     standard   ,
                     produce   ,
                     unit   ,
                     qty ,
                     jobnumber   ,
					GermJobNumber,
					CheckReportNo,
					jobcode,
                     checkresult   ,
                     deal   ,
	             notifyno   ,
                     notifydate  ,
	             dateno   ,
	             address  ,
	             departmente  ,
	             efullname   ,
                     date  ,
                     KTypeId   ,
	             KFullName  ,
	             price      ,
                     GoodsId    ,
                     Billtype  ,
                     producedate,
                     validate,
                     StopType,
                     ProviderId,
                     PtypeSource,
                     GTypeID,
                     StockUniqueid,
                     OperCostPrice,
                     Stopuse,
                     ifcheck  ,Registration,LotCustom1,LotCustom2,LotCustom3,LotCustom4,LotCustom5)
             select @Number,p.typeid,p.Fullname,p.Standard,cs.FullName,p.Unit1,g.Qty,
                 g.Jobnumber,g.GermJobNumber,g.CheckReportNo,g.jobcode,'到效期停售','','',convert(varchar(10),getdate(),121),'',
                 k.FullName,'','',convert(varchar(10),getdate(),121),
                 k.typeid,k.Fullname,g.Price,g.GoodsId,6,OutFactoryDate,isnull(convert(varchar(10),ValidityPeriod,121),''),1,g.ProviderId,g.PtypeSource,
                     kg.Uid GTypeID,
                     g.StockUniqueid,
                     0,
                     g.Stopuse,
                     dbo.fn_IsFood(), @Registration,@LotCustom1,@LotCustom2,@LotCustom3,@LotCustom4,@LotCustom5
             from   GoodsStocks g inner join ptype p on g.PRec = p.Rec inner join stock k on g.Krec = k.Rec 
       inner join klocation kg on g.Grec = kg.Rec  inner join cstype cs on cs.Rec = p.Area
             where  g.GoodsId=@GoodsId AND g.prec=p.rec AND g.krec=@krec AND g.grec=@grec AND 
					g.price=@price and g.providerid=@providerid and g.ptypesource=@PtypeSource and g.jobnumber=@jobnumber 
                     and g.StockUniqueid=@StockUniqueid 
					and g.GermJobNumber = @GermJobNumber and g.CheckReportNo = @CheckReportNo and g.jobcode=@jobcode
					AND k.StockUse=0  and Registration = @Registration  and LotCustom1 = @LotCustom1 
					and LotCustom2 = @LotCustom2  and LotCustom3 = @LotCustom3  and LotCustom4 = @LotCustom4 
	                 and ((LotCustom5 is null or @LotCustom5 is null ) or (LotCustom5 = @LotCustom5))
		
		
					
					
		if dbo.fn_IsFood()=1 begin
			select @qty=qty,@orderno=orderno from gspz_pstopsale where number=@number
				exec GSP_CY_CreateStopSaledbd @BillType =17,
					@BillNumberIdPool=@orderno,
					@ptypeid=@ptypeid ,
					@KtypeId=@KtypeId,
					@bhgKtypeId='',	     	     
					@Price=@price,    
					@ProviderId=@providerid,	     	     
					@PtypeSource=@PtypeSource,
					@jobnumber=@jobnumber,
					@qty=@qty,
					@zrbhgckbz=0, --0 不转入不合格药品仓库 1 转入不合格药品仓库
					@zdr='00000',
					@stopuse=1,   --停售标志
					@jobcode=@jobcode,
					@GermJobnumber=@GermJobNumber,
					@CheckReportNo=@CheckReportNo,
					@AddFlag= 0,
					@Registration = @Registration, 
					@LotCustom1 = @LotCustom1, 
					@LotCustom2 = @LotCustom2,  
					@LotCustom3 = @LotCustom3, 
					@LotCustom4 = @LotCustom4,
					@LotCustom5 = @LotCustom5
		end
	
             fetch next from crGoodsId into @GoodsId,@PRec,@KRec,@GRec,@ptypeid,@KtypeId,@price,@providerid,@PtypeSource,
             @jobnumber,@GermJobNumber,@CheckReportNo,@jobcode,@GTypeID,@StockUniqueid,
             @Registration,@LotCustom1,@LotCustom2,@LotCustom3,@LotCustom4,@LotCustom5 
       end 
    Close crGoodsId
    deallocate crGoodsId
    
 if @@error = 0
    commit tran 
  else
    rollback tran 
SET QUOTED_IDENTIFIER OFF
