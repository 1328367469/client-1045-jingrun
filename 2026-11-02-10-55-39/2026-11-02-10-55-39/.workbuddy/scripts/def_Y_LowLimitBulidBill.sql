/*传入生成单据的类型
0.缺货通知单
   1.采购入库单
   2.采购合同
   3.同价配送
   4.变价配送   创建人：杨林*/
CREATE  PROCEDURE Y_LowLimitBulidBill
	( 
	@Billtype	int,
	@BillCode     varchar(50),
	@Ktypeid	varchar(26),
	@Posid        int,
	@eTypeId varchar(26),
    @Pricemode int=0,-- 取得价格方式---仅采购计划,采购合同,采购单有效
    @NearMonth int=0,--最近X个月   ---仅采购计划,采购合同,采购单有效
    @Flag int=0, --0表示库存报警生成,1表示智能补货生成,2表示新店铺货生成
    @officeid	int = 0,
    @IPAddress   VARCHAR(100)='',
    @ComputerName  VARCHAR(200)=''	,
    @LoginUserID  INT =0 
  )
AS
declare @strComment varchar(600)
if @Flag = 0 
	set @strComment='由库存报警生成'
else if @Flag = 1 
	set @strComment='由智能补货生成'
ELSE IF @Flag = 2
	SET @strComment='由新店配货生成'
declare @OrderFromName varchar(10)
if dbo.fn_IsQFBJ() = 1 set @OrderFromName = '订单' else set @OrderFromName = '合同'	
declare @tmpcomment varchar(2000)
declare @Nret	int,@nBillRet	 int 
declare @szPosid varchar(10)
declare @UserName varchar(30)
declare @TmpKrec  Int , 
	@TmpPrec  Int, 
	@TmpAdjNum   numeric(18,4),
	@szPeriod	varchar(20),
	@szDate	varchar(10)
declare @szSum numeric(18,4)
declare @ktypeid_a varchar(25)
declare @iRow int
declare @Tax numeric(18,4)
declare @retailprice numeric(18,4)
declare @recPrice numeric(18,4)
declare @TaxPrice numeric(18,4)
declare @TaxTotal numeric(18,4)
declare @Total numeric(18,4)
declare @costPrice numeric(18,4)
declare @costtype numeric(18,4)
declare @jobCode ctMidStr
declare @BillindeTotalQty numeric(18,4)
declare @BillIndexTotalMoney numeric(18,4)
declare @BTypeTempRec varchar(50)
declare @TempKtypeid_sb varchar(30)
declare @dRetailprice numeric(18,4)
declare @TmpKTypeId Varchar(25)
declare @Grec Int
declare @ERec Int set @ERec=dbo.fn_typeidtorec('E',@eTypeID)
set @JobCode =''
  Set @iRow = 1
if @ktypeid=''
  set @ktypeid_a='A'
else 
  set @ktypeid_a=@ktypeid
/******************* 邯郸领航0315开始 *************************/
  --zwj20050315 为了支持一类仓库所作的修改
  declare @IsClass bit
  if @ktypeid_a='A' or exists(select * from stock where typeid=@ktypeid and sonnum<>0)
  Begin
    select @IsClass=1
    select @ktypeid=''
  end
  else begin
    select @IsClass=0
  end
/******************* 邯郸领航0315结束 *************************/
/*以下代码得到缺货通知单的BillCode.由TCHJ添加*/
declare @QHBillcode varchar(26),        
        @MaxBillnumberid int,
        @No int 
 
set @MaxBillnumberid = 0
declare getMaxBillnumberid cursor for
select Isnull(Max(billnumberid),0) from OrderPosM
open getMaxBillnumberid
fetch next from getMaxBillnumberid into @MaxBillnumberid
if @@fetch_status = 0
  begin
    close getMaxBillnumberid
    deallocate getMaxBillnumberid
  end 
else
  begin
    Raiserror('缺货通知单的编号有误！',16,1)
    close getMaxBillnumberid
    deallocate getMaxBillnumberid
    return -1
  end
set @no = convert(int,right(@MaxBillnumberid,10))
set @no = @no + 1
set @QHBillCode = '0000000000' + convert(char(10),@no)
set @QHBillCode = 'QH'  + substring(@QHBillCode,len(@QHBillCode)-9,10)
/*以上代码得到缺货通知单的BillCode.由TCHJ添加*/
select @szDate =convert(varchar(10),getdate(),20)
declare @saleprice ctprice 
declare @provideid ctint
declare @Registration varchar(200)
                
 
declare @gtypeid uniqueidentifier
--   1.采购入库单
if @billtype=34 
begin
  if not exists(select * from LowLimitAdj where ktypeid=@ktypeid_a  and AdjNum>0)
     return 0
  exec GetSysValue 'period',@szPeriod output
  select @tmpKrec= isNull(rec,0) from stock where typeid =@ktypeid_a and sonnum=0
  set @tmpKrec=isnull(@tmpKrec,0)
  set @tmpcomment= @strComment + '【采购入库单】'
  exec @nret=Gp_InsertBillIndex @billdate=@szDate, @billcode=@BillCode, @billtype=34, @comment=@tmpcomment, @krec=@tmpKrec,@bille=@Erec,@IPAddress=@IPAddress,@ComputerName=@ComputerName,@LoginUserID=@LoginUserID
				
				
  set @BillindeTotalQty  = 0
  set @BillIndexTotalMoney = 0
  if @nret<>0 
  begin
	declare Limit_cur cursor for 
		select * from LowLimitAdj where ktypeid=@ktypeid_a and AdjNum>0
	open Limit_cur
        fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
	set @iRow = 1
	while @@fetch_status=0
	begin
	           if @TmpAdjnum <=0
	           begin
	              fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
	              break
	           end 		
	
                select @Tax = ltax,@recPrice=recPrice from ptype with (NOLOCK) where rec = @TmpPrec
                exec Gp_GetRetailPrice @tmpPrec,1,@officeid,@retailprice out
                set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
                exec GP_GetBuyPrice @Pricemode,@TmpPrec,0,@NearMonth,0,@saleprice output,@provideid output
                 
				set @recPrice=@saleprice
 
                set @TaxPrice = @recPrice*(100+@tax)/100
                set @TaxTotal = @TmpAdjnum*@TaxPrice
		set @Total = @TmpAdjnum*@recPrice
                
	  exec @Grec=GP_GetDefaultInGType @TmpPrec,@TmpKrec,0,5,1  --取入库货位
                
                
                set @retailprice=isnull(@retailprice,0)
                set @taxtotal=isnull(@taxtotal,0)
                set @taxprice=isnull(@taxprice,0)
                set @total=isnull(@total,0)
                set @recprice=isnull(@recprice,0)
                set @Registration = dbo.fn_GetRegistration(1,@TmpPrec,null)
                
               
                exec @nBillret=Gp_InsertBuyBill @Billid=@nret,
						@KRec=@TmpKrec,
						@GRec=@Grec,
						@PRec=@TmpPrec,
						@Qty=@TmpAdjnum,
						@AssQty=@TmpAdjnum,
						@SalePrice=@recPrice,
						@ProviderId=@provideid,
						@AssSalePrice=@recPrice,
						@discount=100,
						@DiscountPrice=@recPrice,
						@AssDiscountPrice=@recPrice,
						@total=@total,
						@tax=@tax,
						@TaxPrice=@taxprice,
						@AssTaxPrice=@taxprice,
						@TaxTotal=@taxtotal,
						@ord=@iRow,
                                                @retailprice = @retailprice,@Registration = @Registration
		if @nBillret=-1 
		begin
			exec gp_deletebill @nret
			return -1 
		end
		
		set @BillindeTotalQty  = @BillindeTotalQty + @TmpAdjnum
		set @BillIndexTotalMoney = @BillIndexTotalMoney + @TaxTotal
		--print @TmpAdjnum
		--print @Total
		
		fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
                set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
                set @iRow = @iRow + 1
	end
	
	close Limit_cur
	deallocate Limit_cur
	UPDATE Billindex set totalQty = @BillindeTotalQty, TotalMoney = @BillIndexTotalMoney where billid = @nret
	--生成采购入库单草稿，同时生成可销可存 XF 2006.04.05
	exec Gp_CreateDraftBillTable @nret,34
        --采购入库消息通知
        select @UserName = FullName from employee where TypeId = @eTypeId
	exec XF_SendBilltypeMessage @nret,@BillCode,34,1,@Erec,@UserName,@Posid,0
        
	
  end
  
end
--   2.采购合同
if @billtype=301 
begin
    if not exists(select * from LowLimitAdj where ktypeid=@ktypeid_a  and AdjNum>0)
     return 0
     
--新增加的税率填写为0因为支持多商品多税率，所以表头税率不好填就填零
  exec GetSysValue 'period',@szPeriod output
  select @TmpKrec=isnull(dbo.fn_typeidToRec('K',@Ktypeid),0)
  set @tmpcomment= @strComment + '【采购'+@OrderFromName+'】'
  exec @nret=Gp_InsertOrderIndex 
          @ERec=@ERec,
          @KRec=@TmpKrec,
          @BillDate=@szDate,
          @BillCode=@BillCode,
          @BillType=301,
          @Period=@szPeriod,
          @ReachDate=@szDate,
          @Comment=@tmpcomment,
          @IPAddress=@IPAddress,
		  @ComputerName=@ComputerName,
		  @LoginUserID=@LoginUserID   
	if @nret<>0 
  begin
	declare Limit_cur cursor for 
		select * from LowLimitAdj where ktypeid=@ktypeid_a and AdjNum>0
	open Limit_cur
	fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
        set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
	set @iRow = 1
	while @@fetch_status=0
	begin
	--明细也填写0，因为金额和合计都为0含税部分也为药品默认税率
                select @Tax = ltax,@recPrice=recPrice from ptype with (NOLOCK) where rec = @TmpPrec		
                exec Gp_GetRetailPrice @tmpPrec,1,@Posid,@retailprice out
                exec GP_GetBuyPrice @Pricemode,@TmpPrec,0,@NearMonth,@Posid,@saleprice output,@provideid output
				set @recPrice=@saleprice
				
				select @tax =isnull(@tax,0)
                set @TaxPrice = @recPrice*(100+@tax)/100
                set @TaxTotal = @TmpAdjnum*@TaxPrice
		set @Total = @TmpAdjnum*@recPrice
		
 
  
		exec @nBillret=Gp_InsertOrderBill @nret,@TmpPrec,@TmpAdjnum,@recPrice,@Total,'',1,@TmpKrec,@iRow,@tax,@TaxPrice,@TaxTotal,@TmpAdjnum,@recPrice,@TaxPrice,1,0,0,100,@recPrice
		if @nBillret=-1 
		begin
			declare @ErrorMsg varchar(255) set @ErrorMsg = '采购'+@OrderFromName+'生成失败！'
			exec Gp_DeleteDetail @nret,'OrderBillIndex'
                        Raiserror(@ErrorMsg,16,1)
			return -1 
		end
		fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
                set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
                set @iRow=@iRow+1
	end
	
	close Limit_cur
	deallocate Limit_cur
  end
end
--      3.同价调拨
if @billtype=17 
begin
     if not exists(select * from LowLimitAdj where ktypeid=@ktypeid_a  and AdjNum>0)
     return 0
     
	set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@Ktypeid),0)
	if @Flag=0 begin --库存报警才处理移库规则,否则不处理
		/******************* 邯郸领航0331开始 *************************/  
		--采用生成规则进行处理
		
		Exec zwj_CheckRuleMoveBill --检查是否有设置不正确的东西。
		--select * from MoveBillRule where DestKtypeID=@TmpKrec
		if exists(select * from MoveBillRule where DestKtypeID=@TmpKrec)
		begin
	    
			exec @nret=zwj_CreateRuleMoveBill @TmpKrec,@BillCode,@eTypeId,@PosId
		return @nret
	  end
	/******************* 邯郸领航0331结束 *************************/  
	end
  exec GetSysValue 'period',@szPeriod output
  set @tmpcomment= @strComment + '【同价调拨单】'
  if exists(select 1 from Stock where sonnum=0 and Rec=@TmpKrec)
	exec @nret=Gp_InsertBillIndex @BillDate=@szDate,@billcode=@BillCode,@BillType=17,@Comment=@tmpcomment,@KRec2=@TmpKrec,@posid=@Posid,@OfficeId=@officeid,@IPAddress=@IPAddress,@ComputerName=@ComputerName,@LoginUserID=@LoginUserID
  else
    exec @nret=Gp_InsertBillIndex @BillDate=@szDate,@billcode=@BillCode,@BillType=17,@Comment=@tmpcomment,@OfficeId=@officeid,@IPAddress=@IPAddress,@ComputerName=@ComputerName,@LoginUserID=@LoginUserID
  set @BillindeTotalQty  = 0
  if @nret<>0 
  begin
	declare Limit_cur cursor for 
		select * from LowLimitAdj where ktypeid=@ktypeid_a and AdjNum>0
	open Limit_cur
	fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
        set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
        set @iRow = 1
	while @@fetch_status=0
	begin
		--根据成本核算方法来取得成本金额
	 	select @costType = subvalue from sysdata where subName = 'costing'
		if @costtype < 4 
		begin
			select @costPrice = isnull(sum(total)/sum(qty),0) from goodsstocks where prec = @TmpPrec
				and Krec = @TmpKrec group by prec,krec
      	end
		else
		begin
			set @costPrice = 0
		end
		select @Tax = ltax,@recPrice=recPrice from ptype with (NOLOCK) where rec = @TmpPrec
                exec Gp_GetRetailPrice @tmpPrec,1,@officeid,@retailprice out
    exec @Grec=GP_GetDefaultInGType @TmpPrec,@TmpKrec,0,5,1  --取入库货位
    select @CostPrice = ISNULL(@CostPrice,0)
    select @Total=@CostPrice*@TmpAdjnum
    select @Registration = dbo.fn_GetRegistration(1,@TmpPrec,null) 
                   exec @nBillret=Gp_InsertMoveBill @billid=@nret,@ord=@iRow,@prec=@tmpPrec,@krec=0,@grec=0,@krec2=@TmpKrec,@grec2=@Grec,@unit=1,@unitrate=1,@qty=@TmpAdjnum,@assqty=@TmpAdjnum,@rate=1,
                  @price=@CostPrice,@assprice=@CostPrice,@total=@Total,@jobnumber='',@outfactorydate=null,@validityperiod=null,@jobcode=@jobCode,@germjobnumber='',@checkreportno='',@costprice=@CostPrice,@providerid=0,@ptypesource=0,@retailprice=@retailprice,
                  @Registration = @Registration
                  
		--exec @nBillret=Gp_InsertMoveBill @nret,@TmpPrec,'',null,@TmpAdjnum,0,0,'',0,@costPrice,1,null,@retailprice ,'',@ktypeid,@iRow,0,'',0,
                --                                 null,@gtypeid,null,0,null,0 ,0,@JobCode
		if @nBillret=-1 
		begin
			exec gp_deletebill @nret
			return -1 
		end
		set @BillindeTotalQty  = @BillindeTotalQty + @TmpAdjnum
		fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
                set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
                set @iRow = @iRow + 1
	end
	
	close Limit_cur
	deallocate Limit_cur
	UPDATE Billindex set totalQty = @BillindeTotalQty where billid = @nret
	--生成同价调拨单草稿，同时生成可销可存 XF 2006.04.05
	exec Gp_CreateDraftBillTable @nret,17
        --同价调拨消息通知
        select @UserName = FullName,@Erec=REC from employee where TypeId = @eTypeId
	exec XF_SendBilltypeMessage @nret,@BillCode,17,1,@Erec,@UserName,@Posid,0
  end
end
--   4.变价调拨
if @billtype=21 
begin
  set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@Ktypeid),0)
  exec GetSysValue 'period',@szPeriod output
  set @tmpcomment= @strComment + '【变价调拨单】'
  exec @nret=Gp_InsertBillIndex @billdate=@szDate,@billcode=@BillCode,@billtype=21,@comment=@tmpcomment,@KRec2=@TmpKrec,@IPAddress=@IPAddress,@ComputerName=@ComputerName,@LoginUserID=@LoginUserID
  set @BillindeTotalQty  = 0
  if @nret<>0 
  begin
	declare Limit_cur cursor for 
		select * from LowLimitAdj where ktypeid=@ktypeid_a and AdjNum>0
	open Limit_cur
        set @iRow = 1
	fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
        set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
	
	while @@fetch_status=0
	begin
		--根据成本核算方法来取得成本金额
	 	select @costType = subvalue from sysdata where subName = 'costing'
		if @costtype < 4 
		begin
			select @costPrice = isnull(sum(total)/sum(qty),0) from goodsstocks where prec = @TmpPrec
				and krec = @TmpKrec group by prec,krec 
		end
		else
		begin
			set @costPrice = 0
		end
		select @Tax = ltax,@recPrice=recPrice from ptype with (NOLOCK) where rec = @TmpPrec		
                exec Gp_GetRetailPrice @tmpPrec,1,@Posid,@retailprice out
    exec @Grec=GP_GetDefaultInGType @TmpPrec,@TmpKrec,0,5,1  --取入库货位    
    exec Gp_GetRetailPrice @tmpPrec,1,@officeid,@retailprice out --取零售价
    select @CostPrice = ISNULL(@CostPrice,0)
    select @Registration = dbo.fn_GetRegistration(1,@TmpPrec,null) 
                exec @nBillret=Gp_InsertMoveBill @nret,@iRow,@tmpPrec,0,0,@TmpKrec,@Grec,1,1,@TmpAdjnum,@TmpAdjnum,1,
                  0,0,0,'',null,null,@jobCode,'','',@CostPrice,0,0,
                  	NULL ,NULL,0,@RetailPrice,'','',@Registration  
		if @nBillret=-1 
		begin
			exec gp_deletebill @nret                                                                  
			return -1 
		end
		set @BillindeTotalQty  = @BillindeTotalQty + @TmpAdjnum
		fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
                set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
                set @iRow = @iRow + 1
	end
	
	close Limit_cur
	deallocate Limit_cur
	UPDATE Billindex set totalQty = @BillindeTotalQty where billid = @nret
	--生成变价调拨单草稿，同时生成可销可存 XF 2006.04.05
	exec Gp_CreateDraftBillTable @nret,21
        --变价调拨消息通知
        select @UserName = FullName,@Erec=REC from employee where TypeId = @eTypeId
	exec XF_SendBilltypeMessage @nret,@BillCode,21,1,@Erec,@UserName,@Posid,0
  end
end
--5、配送单
if @billtype=704 
begin  
  exec GetSysValue 'period',@szPeriod output
  declare @MoneyDate DateTime
  Select @BTypeTempRec = PosToBtyperec from posinfo where posid = @Posid
  select @MoneyDate=dbo.GP_GetCreditDate(creditdays,getdate())  from btype where typeid=@BTypeTempRec
  set @tmpcomment= @strComment + '【配送单】'
   exec @nret=Gp_InsertBillIndex @billdate=@szDate,@billcode=@BillCode,@billtype=704,@comment=@tmpcomment,@brec=@btypetemprec,@posid=@posid,@MoneyDate=@MoneyDate,@IPAddress=@IPAddress,@ComputerName=@ComputerName,@LoginUserID=@LoginUserID
  select @TempKtypeid_sb = min(typeid) from stock where flag = 0 and typeid <> '00000' and type='' and deleted = 0
  declare @TempKtypeidRec int
  set @TempKtypeidRec = isnull(dbo.fn_typeidToRec('K',@TempKtypeid_sb),0)
  
  if @nret<>0 
  begin
	declare Limit_cur cursor for 
		select * from LowLimitAdj where ktypeid=@ktypeid_a and AdjNum>0
	open Limit_cur
        set @iRow = 1
	fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
	while @@fetch_status=0
	begin
		set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
	    --根据成本核算方法来取得成本金额
	 	select @costType = subvalue from sysdata where subName = 'costing'
		if @costtype < 4 
		begin
			select @costPrice = isnull(sum(total)/sum(qty),0) from goodsstocks where prec = @TmpPrec
				and krec = @TmpKrec group by prec,krec
		end
		else
		begin
			set @costPrice = 0
		end
		exec t_GetRetailPrice @TmpPrec,@TmpKrec, @dRetailprice out
               exec @Grec=GP_GetDefaultInGType @TmpPrec,@TempKtypeidRec,0,5,1  --取入库货位 
	        exec YI_ModifySendBill  
	        @nret,--@billid
	        @iRow,--@ord,
		null,--@SourceBillid
		'',--@SourceBillCode
		@TmpPrec,--@PtypeId_sb,
		@TempKtypeidRec,--@Ktypeid_sb,
		null,--@SourceOutFactoryDate_sb,
		null,--@OutFactoryDate_sb,
		null,--@SourceValidityPeriod_sb,
		null,--@ValidityPeriod_sb,
		'',--@Sourcejobnumber_sb,
		'',--@jobnumber_sb,
		1,--@unit_sb,
		@tmpAdjNum,--@Qty_sb ,
		0,--@FactQty_sb,	
		0,--@SalePrice_sb,
		0,--@TaxPrice_sb ,
		0,--@costPrice,
		0,--@NewTotal,--@total_sb ,
		0,--@NewTaxTotal,--@TaxTotal_sb ,
		'',--@comment_sb
		'合格',--@Eligible_sb,
		@dRetailprice,--0,--@RetailPrice_sb,
		0,--@sourcecostprice
	        0,--@ordstatus
                0,--@auditqty
                0,--@providerid
                0,--@ptypesource
                @Grec,
                null,
	        0,
		@jobCode,
		'',
                '',
                0,
                '',
                '',
                1,
                @tmpAdjNum,
                0,
                0,
                null,
                '',
         '',
         '',
         '',
         '',
         '',
         '',
         '',
         '',
         '',
         @jobCode
		--exec @nBillret=Gp_InsertMoveBjBill @nret,@TmpPrec,'',null,@TmpAdjnum,0,0,'',0,0,1,null,0,'',@ktypeid,0,0
		if @@rowcount = 0 
		begin
			exec gp_deletebill @nret
			return -1 
		end
		fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
                set @iRow = @iRow + 1
	end	
	close Limit_cur
	deallocate Limit_cur
	--生成配送单草稿，同时生成可销可存 XF 2006.04.05
	exec Gp_CreateDraftBillTable @nret,704
        --配送单消息通知
        select @UserName = FullName,@Erec=REC from employee where TypeId = @eTypeId
	exec XF_SendBilltypeMessage @nret,@BillCode,704,1,@Erec,@UserName,@Posid,0
  end
end 
--6、门店要货计划
if @billtype=701
begin
  declare @CBillnumberid uniqueidentifier
  declare @CBillId int
  declare @RetailtotalAll numeric(18,6)
  declare @NewBillDate Datetime
  set @NewBillDate = convert(datetime,cast(getDate() as varchar(10)))
  Set @iRow = 1
  exec GetSysValue 'period',@szPeriod output
  select @CBillId=null
  set @tmpcomment= @strComment + '【门店要货计划】'
  exec @cbillid=Gp_InsertCOtherBillIndex	
	0,--@IsUpDate        int,
	@CBillnumberid,   --uniqueidentifier output,
	@NewBillDate,--@BillDate        datetime,
	@BillCode ,--       varchar(26),
	701,--@Billtype        int, 
	@ERec,--@BillE           varchar(26),
	0,--@CheckE          varchar(26),
	Null,--@CheckDate       datetime,
	@PosId,  --         int,
	0,--@BillStatus      tinyint,
	0,--@Qty             numeric(18,6),
	0,--@Total           numeric(18,6),
	@tmpcomment,--@Comment         varchar(256),
	''--@Explain         varchar(256)	
  
	
  if not @CBillId is null
  begin
	declare @TempRetailPrice numeric(18,6),@TempRetailTotal numeric(18,6)
        set @RetailtotalAll =0
        declare Limit_cur cursor for 
		select * from LowLimitAdj where ktypeid=@ktypeid_a and AdjNum>0
	open Limit_cur
	fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
        set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
	set @iRow = 1
	while @@fetch_status=0
	begin
	      select @TempRetailPrice = null
	      select @TempRetailPrice = isnull(RetailPrice,0) from posprice where posid = @posid and prec = @TmpPrec and Unit = 1   
              if @TempRetailPrice is null 
                exec Gp_GetRetailPrice @tmpPrec,1,@Posid,@TempRetailPrice out
                --select @TempRetailPrice = isnull(RetailPrice,0) from ptype with (NOLOCK) where rec = @TmpPrec
              if @TempRetailPrice is null
                set @TempRetailPrice = 0 
              set @TempRetailTotal = @TempRetailPrice * @tmpAdjNum 
              exec  dbo.Gp_InsertCOtherMxBill
		
		0,--@IsUpdate            int,
		@CBillId,       --uniqueidentifier,
		@iRow,--@ord                 varchar(26),
		@TmpPrec,--@Ptypeid             varchar(26),
		@tmpAdjNum,--@Qty                 numeric(18,6),
		0,--@Total               numeric(18,6),
                @TempRetailPrice,
		@TempRetailTotal,--@RetailTotal         numeric(18,6),
		1,--@Unit                int,
		'',--@Comment             varchar(256),
		'',--@Explain             varchar(256), 
		'',--@SourceBillNumberid  varchar(12),
		0--@OrdStatus           tinyint
		--exec @nBillret=Gp_InsertMoveBjBill @nret,@TmpPrec,'',null,@TmpAdjnum,0,0,'',0,0,1,null,0,'',@ktypeid,0,0
		set @tmpcomment= @strComment + '门店要货计划失败'  
		if @@rowcount = 0 
		begin			
                        exec gp_deletebill @nret
                        RAISERROR (@tmpcomment, 16, 1)
			return -1 
		end
		set @RetailtotalAll =  @RetailtotalAll +@TempRetailTotal
		fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
                set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
                set @iRow = @iRow + 1
	end	
	close Limit_cur
	deallocate Limit_cur
	--索引的合计是零售金额的合计金额
        select * from COtherBillindex
	update COtherBillindex set Total=@RetailtotalAll where BillId=@CBillId
        --门店要货计划消息通知
        select @UserName = FullName,@Erec=REC from employee where TypeId = @eTypeId
	exec XF_SendBilltypeMessage @nret,@BillCode,701,1,@Erec,@UserName,@Posid,0
  end
end
--7、退货申请单
if @billtype=705
begin
  --
  exec GetSysValue 'period',@szPeriod output
  Select @BTypeTempRec = PosToBtypeRec from posinfo where posid = @Posid
  declare @tmpKrec2 int set @tmpKrec2=dbo.fn_typeidtoRec('k',@ktypeid)
  set @tmpcomment= @strComment + '【退货申请单】'
  exec @nret=Gp_InsertBillIndex @BillDate=@szDate,@BillCode=@BillCode,@billType=705,@Comment=@tmpcomment,@Brec=@BTypeTempRec,@Krec=@tmpKrec2,@billE=@ERec,@explain=@tmpcomment,@posid=@Posid,@IPAddress=@IPAddress,@ComputerName=@ComputerName,@LoginUserID=@LoginUserID
  select @TempKtypeid_sb = min(typeid) from stock where flag = 0 and typeid <> '00000' and left(typeid,1) in ('0','1','2','3','4','5','6','7','8','9') and deleted = 0
  if @nret<>0 
  begin
	declare Limit_cur cursor for 
		select PRec,ktypeid,adjnum from LowLimitAdj where ktypeid=@ktypeid_a and AdjNum>0
	open Limit_cur
        set @iRow = 1
	fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
        set @TmpKrec=isnull(dbo.fn_typeidtorec('K',@TmpKTypeId),0)
	
	while @@fetch_status=0
	begin
            exec t_GetRetailPrice @TmpPrec,@TmpKrec, @dRetailprice out
            exec @Grec=GP_GetDefaultInGType @TmpPrec,@TmpKrec,0,5,1  --取入库货位 
	    exec YI_ModifySendBill  
	        @nret,--@billid
	        @iRow,--@ord,
		null,--@SourceBillid
		'',--@SourceBillCode
		@TmpPrec,--@PtypeId_sb,
		@TmpKrec,--@Ktypeid_sb,
		null,--@SourceOutFactoryDate_sb,
		null,--@OutFactoryDate_sb,
		null,--@SourceValidityPeriod_sb,
		null,--@ValidityPeriod_sb,
		'',--@Sourcejobnumber_sb,
		'',--@jobnumber_sb,
		1,--@unit_sb,
		@tmpAdjNum,--@Qty_sb ,
		0,--@FactQty_sb,	
		0,--@SalePrice_sb,
		0,--@TaxPrice_sb ,
		0,--@costPrice,
		0,--@NewTotal,--@total_sb ,
		0,--@NewTaxTotal,--@TaxTotal_sb ,
		'',--@comment_sb
		'',--@Eligible_sb,
		@dRetailprice,--0,--@RetailPrice_sb,
		0,--@sourcecostprice
	        0,--@ordstatus
                0,--@auditqty
                0,--@providerid
                0,--@ptypesource
                @Grec,
                null,
	        0,
		@jobCode,
		'',
                '',
                0,
                '',
                '',
                1,
                @tmpAdjNum,
                0,
                0,
                null,
                '',
         '',
         '',
         '',
         '',
         '',
         '',
         '',
         '',
         '',
         @jobCode
		--exec @nBillret=Gp_InsertMoveBjBill @nret,@TmpPrec,'',null,@TmpAdjnum,0,0,'',0,0,1,null,0,'',@ktypeid,0,0
		if @@rowcount = 0 
		begin
			exec gp_deletebill @nret
			return -1 
		end
		fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
                set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@Ktypeid),0)
                set @iRow = @iRow + 1
	end	
	close Limit_cur
	deallocate Limit_cur
  end
end
--0、采购计划
if @billtype = 200 
begin
    if not exists(select * from LowLimitAdj where ktypeid=@ktypeid_a  and AdjNum>0)
     return 0
  declare @dTax  Numeric(18,4),
          @BuyPlanBillnumberid Numeric(18,4),
          @BuyPlanDate DateTime,
          @BuyPlanPrice Numeric(18,4),
          @BuyPlanTotal Numeric(18,4),
          @BuyPlanTaxPrice Numeric(18,4),
          @BuyPlanTaxTotal Numeric(18,4),
          @kcqty Numeric(18,4)
  
  set @BuyPlanDate = convert(varchar(10),getdate(),20)
  --select @dTax = SubValue from sysdata where subname = 'DefaultTax'
  set @tmpcomment= @strComment + '采购计划'  
  Exec @BuyPlanBillnumberid = [dbo].[L_InsertOrderCenterM]
	@BillID=0,
        @BillDate=@BuyPlanDate,
        @AuditingID=0,
        @AuditingFlag=0,
        @Comment=@tmpcomment,
        @ERec=@ERec, 
        @dTax=-10, --@dTax 屏避掉表头税率
        @IPAddress=@IPAddress,
        @ComputerName=@ComputerName,
        @LoginUserID=@LoginUserID
          declare @lUseBuyTrack integer
          set @lUseBuyTrack = 0
          select @lUseBuyTrack=cast(subvalue as int) from sysdata where subname='UseBuyTrack'
  
  declare @TempProviderid  int,@Tempbilldate datetime
  declare Limit_cur cursor for 
		select * from LowLimitAdj where ktypeid=@ktypeid_a and AdjNum>0
	
        open Limit_cur
	fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
        set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@Ktypeid),0)
	set @iRow = 1
	
        while @@fetch_status=0
	begin		--增加表体税率
          --select @Tempbilldate = max(billdate),@TempProviderid = isnull(providerid,'') from inoutstocktable where prec = @TmpPrec and Billtype = 34 group by providerid
          
          if @lUseBuyTrack = 1
          begin
			set @TempProviderid =0
            set @recPrice =0
	    	select @Tax = ltax from ptype with (NOLOCK) where rec = @TmpPrec 
            select @tmpprec
            exec Gp_GetLastBuyTrack @TmpPrec,@TempProviderid output,@recPrice output
            select @BuyPlanPrice = isnull(@recPrice,0)
            if @TempProviderid is null 
              set @TempProviderid = 0
	    select   @recPrice = isnull(@recPrice,0)
          end
          else
          begin
            set @TempProviderid = 0
             
            select @TempProviderid = isnull(providerid,0) from goodsstocks where prec = @TmpPrec group by providerid
            if @TempProviderid is null 
              set @TempProviderid = 0
            select @BuyPlanPrice = isnull(recprice,0),@Tax = ltax,@recPrice=recPrice from ptype with (NOLOCK) where rec = @TmpPrec 
          end
	  
          select @Tax =isnull(@Tax,0)  
          if @ktypeid_a='A'
           
            select @kcqty=isnull(sum(isnull(qty,0)),0) from goodsstocks a,stock b where a.Prec = @TmpPrec and a.krec=b.rec and b.typeid not like '[TDC]%'
          else
/******************* 邯郸领航0315开始 *************************/
--            select @kcqty=isnull(sum(isnull(qty,0)),0) from goodsstocks where ptypeid = @TmpPrec and ktypeid=@ktypeid_a and ktypeid not like '[TDC]%'
            select @kcqty=isnull(sum(isnull(qty,0)),0) from goodsstocks a,stock b where a.Prec = @TmpPrec and a.krec=b.rec and b.typeid like @ktypeid_a+'%'
/******************* 邯郸领航0315开始 *************************/
          exec GP_GetBuyPrice @Pricemode,@TmpPrec,0,@NearMonth,0,@saleprice output,@provideid output
          set @BuyPlanPrice=@saleprice
          set @TempProviderid=@provideid
          
          set @BuyPlanTotal = @BuyPlanPrice * @tmpAdjNum
          set @BuyPlanTaxPrice = @BuyPlanPrice * (1 + @Tax/100)
          set @BuyPlanTaxTotal = @BuyPlanTaxPrice * @tmpAdjNum
          
          --select @Tax = ltax,@retailprice = retailprice,@recPrice=recPrice from ptype where typeid = @TmpPrec
          Exec [dbo].[L_InsertOrderCenterD]
         	@BuyPlanBillnumberid,
	        @TmpPrec,--@PtypeId 	[varchar](25),
	        @TempProviderid,--@BtypeId 	[varchar](25),
		--'',
	        @tmpAdjNum,--@QtyPreBuy 	[numeric](18,4),
                @tmpAdjNum,
	        @kcqty,--@tmpAdjNum,--@QtyRealBuy	[numeric](18,4),
	        0,--@BuyFlag        [bit]   ,
	        --@BuyPlanPrice,--@Price          numeric(18,4),
		@BuyPlanPrice,--@Price
                @BuyPlanPrice,--@AssOrice
	        @BuyPlanTotal,--@Total          numeric(18,4),
	        1,--@UnitRate       int,
	        1,--@UnitIndex      int,
	        @BuyPlanTaxPrice,--@TaxPrice       numeric(18,4),
                @BuyPlanTaxPrice,--@AssTaxPrice       numeric(18,4),
	        @BuyPlanTaxTotal,--@TaxTotal       numeric(18,4)		
		@Tax	
	  if @@rowcount = 0 
	  begin
		delete OrderCenterM where Billid = @BuyPlanBillnumberid 
		return -1 
	  end
	  fetch next from Limit_cur into @TmpPrec,@TmpKTypeId,@tmpAdjNum
          set @TmpKrec = isnull(dbo.fn_typeidToRec('K',@TmpKTypeId),0)
        
	end	
	close Limit_cur
	deallocate Limit_cur
end
return 0
