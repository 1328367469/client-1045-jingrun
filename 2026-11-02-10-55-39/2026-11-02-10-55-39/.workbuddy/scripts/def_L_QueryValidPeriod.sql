CREATE       PROCEDURE  L_QueryValidPeriod
(        
       @szFlag           varchar(10),
       @AlarmDays        int,
       @KRec          int,
       @AlarmDate        varchar(20),
	   @userid					 varchar(25)
)
AS
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
declare @ValidityPeriod varchar(20)
declare @SQL            varchar(2000)
declare @SqlTemp        varchar(200)
declare @Days           int
declare @KTypeID Varchar(50) set @KTypeID=dbo.fn_RecToTypeID('K',@Krec)
--@szFlag='near'时为药品近效期查询 add by th3.1
--print @szFlag
set nocount  on
declare @LogRec int set @LogRec = dbo.fn_TypeIDToRec('E',@userid)
	--增加仓库的权限
 select * into #tableKK from dbo.fn_KTypeRight(@LogRec)
 select * into #ptype from dbo.fn_PTypeRight(@LogRec)
 declare @Strretrun varchar(500)
if lower(@szFlag)='dd' 
	begin
	  select @ValidityPeriod=convert(varchar(10),dateadd(day,@AlarmDays,getdate()),20) 
	  set @Days = @AlarmDays 
	 	set @Strretrun = 'b.typeid ptypeID,a.Qty,a.price,a.total,a.OutFactoryDate,a.JobNumber,a.GermjobNumber,a.CheckReportNo,a.ValidityPeriod,b.UseFulLifeMonth,a.jobCode,k.typeid ktypeid,m.typeid as btypeid,a.intime
	 	 ,Registration,LotCustom1,LotCustom2,LotCustom3,LotCustom4,LotCustom5 '
	end
	else if lower(@szFlag)='mm'
	begin
     if dateadd(month,@AlarmDays,getdate()) >='2079-06-06' 
		select @ValidityPeriod = '2079-06-06'
	  else
		select @ValidityPeriod=convert(varchar(10),dateadd(month,@AlarmDays,getdate()),20)  
	 set @Days = @AlarmDays * 30
	 set @Strretrun = 'b.typeid ptypeID,a.Qty,a.price,a.total,a.OutFactoryDate,a.JobNumber,a.GermjobNumber,a.CheckReportNo,a.ValidityPeriod,b.UseFulLifeMonth,a.jobCode,k.typeid ktypeid,m.typeid as btypeid,a.intime 
	  ,Registration,LotCustom1,LotCustom2,LotCustom3,LotCustom4,LotCustom5'
	end
	else 
  begin
    select @ValidityPeriod = @AlarmDate
    set @Strretrun = ' b.typeid ptypeID,a.qty,b.Unit1,b.tinyUnit,a.price,a.total,a.OutFactoryDate,a.JobNumber,a.GermjobNumber,a.CheckReportNo,a.ValidityPeriod,a.intime,b.UsefulLifeDay as UsefulLifeMonth,k.typeid ktypeid,m.typeid as btypeid,a.jobCode,a.Krec
     ,Registration,LotCustom1,LotCustom2,LotCustom3,LotCustom4,LotCustom5 '
  end
--print @ValidityPeriod
/*
if @KRec = 'IN'  
--按药品入库时间生成养护检查记录
begin
   select @SQL='select a.*,b.FullName,b.type,b.UserCode,b.Area,b.UsefulLifeMonth,b.Standard,b.Unit1,k.Fullname as KFullName
                from GoodsStocks a inner join PType b on  a.PtypeId=b.TypeId  join (select * from stock s,#tableKK t where s.typeid = t.Typeid) k On a.KTypeId = k.typeid 
                where GetDate() >= (a.LastMaintainTime +' + cast(@Days as varchar(10)) + ') and  b.Deleted<>1 
                order by a.ktypeId desc ,a.ptypeid asc'
end
if @KRec ='VALID'  
--按药品有效期生成养护检查记录
begin
   select @SQL='select a.*,b.type,b.FullName,b.UserCode,b.Area,b.UsefulLifeMonth,b.Standard,b.Unit1,k.Fullname as KFullName
                from GoodsStocks a inner join PType b on  a.PtypeId=b.TypeId  join (select * from stock s,#tableKK t where s.typeid = t.Typeid) k On a.KTypeId = k.typeid
                where a.ValidityPeriod <= '+char(39)+ @ValidityPeriod +char(39)+'and  b.Deleted<>1 
                order by a.ktypeId desc ,a.ptypeid asc'
end
*/
 if @KRec>0 
begin 
  select @SQL='select '+@Strretrun+  --a.*,b.*,k.FullName as KFullName,m.fullname as proname    
               ' from GoodsStocks a inner join #ptype b on  a.Prec=b.Rec and b.deleted=0 
                join #tableKK  k On a.KRec = k.Rec 
                left join btype m on a.providerid=m.Rec 
								where K.TypeId like '+char(39)+ @KTypeID+'%'+char(39)+' and
                     a.ValidityPeriod <= '+char(39)+@ValidityPeriod+char(39)+' and 
                      b.Deleted=0
                order by k.typeid ,a.jobnumber asc '
end  
--     set @SqlTemp = ''
--   if @szFlag = 'near' 
--     select @SqlTemp='and a.ValidityPeriod >='+char(39)+convert(varchar(10),getdate(),20)+char(39) + 'and left(ktypeid,len('+char(39)+@KRec+char(39)+')) = '+char(39)+@KRec+char(39)
   --end
   --else select @SqlTemp=''
   /*select @SQL='select a.*,b.*,k.FullName as KFullName   
                from GoodsStocks a inner join PType b on  a.PtypeId=b.TypeId  
                join stock k on k.typeid = a.ktypeid '
               -- 'where a.ValidityPeriod <= '+char(39)+ @ValidityPeriod +char(39)+'and  b.Deleted<>1
               --modi by th3.1 
                +'where a.ValidityPeriod < '+char(39)+ @ValidityPeriod +char(39)+@SqlTemp
                +'and  b.Deleted<>1 and left(a.ktypeid,1) not in ('+''''+'T'+''''+','+''''+'C'+''''+','+''''+'D'+''''+')'
                +'order by a.ktypeid  ,a.jobnumber asc'*/
--  print (@SqlTemp)
--  select @SQL='select a.*,b.*,k.FullName as KFullName,m.fullname as proname   
--                from GoodsStocks a inner join PType b on  a.PtypeId=b.TypeId  
--                join stock k on k.typeid = a.ktypeid 
--                left join btype m on a.providerid=m.typeid '
               -- 'where a.ValidityPeriod <= '+char(39)+ @ValidityPeriod +char(39)+'and  b.Deleted<>1
               --modi by th3.1 
--                +'where a.ValidityPeriod < '+char(39)+ @ValidityPeriod +char(39)+@SqlTemp
--                +'and  b.Deleted<>1 and left(a.ktypeid,1) not in ('+''''+'T'+''''+','+''''+'C'+''''+','+''''+'D'+''''+')'
--                +'order by a.ktypeid  ,a.jobnumber asc'
--b.FullName,b.UserCode,b.Area,b.UsefulLifeMonth,b.Standard,b.Unit1,
--   end 
if @szFlag = 'near' 
begin
    if @KRec <> 0
     select @SqlTemp='and a.ValidityPeriod >='+char(39)+convert(varchar(10),getdate(),20)+char(39) + 'and left(k.typeid,len('+char(39)+@KTypeID+char(39)+')) = '+char(39)+@KTypeID+char(39)
    if @KRec = 0
     select @SqlTemp='and a.ValidityPeriod >='+char(39)+convert(varchar(10),getdate(),20)+char(39) 
     select @SQL='select '+@Strretrun+ --a.*,b.*,k.FullName as KFullName,m.fullname as proname   
                ' from GoodsStocks a inner join #ptype b on  a.PRec=b.Rec and b.deleted=0
                join #tableKK  k On a.KRec = k.Rec
                left join btype m on a.providerid=m.Rec and m.deleted=0'
               -- 'where a.ValidityPeriod <= '+char(39)+ @ValidityPeriod +char(39)+'and  b.Deleted<>1
               --modi by th3.1 
                +'where a.ValidityPeriod <= CONVERT(varchar(10),dateadd(day,b.ValidityDays,'+char(39)+ @ValidityPeriod +char(39)+'),20)'+@SqlTemp
--需要统计拆零库，需求确认+''''+'C'+''''+','
                +'and  b.Deleted=0 and left(k.typeid,1) not in ('+''''+'T'+''''+','+''''+'J'+''''+','+''''+'D'+''''+','+''''+'R'+''''+','+''''+'C'+''''+')'
                +'order by k.typeid  ,a.jobnumber asc'
end
if @szFlag <> 'near' and @KRec=0 
begin
-- select  @ValidityPeriod as tt
     select @SQL='select '+@Strretrun+ --a.*,b.*,k.FullName as KFullName,m.fullname as proname   
                ' from GoodsStocks a inner join #ptype b on  a.PRec=b.Rec and b.deleted=0 
                join #tableKK k On a.KRec = k.Rec
                left join btype m on a.providerid=m.Rec and m.deleted=0'
                +'where a.ValidityPeriod <= '+char(39)+ @ValidityPeriod +char(39)
--需要统计拆零库，需求确认+''''+'C'+''''+','
                +'and  b.Deleted=0 and left(k.typeid,1) not in ('+''''+'T'+''''+','+''''+'J'+''''+','+''''+'D'+''''+','+''''+'R'+''''+')'
                +'order by k.typeid,a.jobnumber asc'
end
print(@SQL)
exec (@SQL)
