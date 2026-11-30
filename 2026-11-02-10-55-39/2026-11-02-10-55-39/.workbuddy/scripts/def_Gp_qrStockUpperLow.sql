CREATE PROCEDURE Gp_qrStockUpperLow
(	
	@Parid 		varchar(25),
	@szKtypeId 	varchar(25),
	@UserCode 	varchar(25),
	@FullName 	varchar(60),
        @szpym          varchar(25),
	@loginuserid  varchar(25),  --增加操作员用于仓库权限控制
        @szFlag Char(1)
        --@list char(1)
)
AS
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
--set nocount on
  If @szFlag='A' set @Parid='%' --全部列表
  declare @tmpKtypeId varchar(26)
  create table #Temp1
    (typeid varchar(25),
     qty numeric(18,4),
     upperlimit numeric(18,4),
     lowLimit  numeric(18,4) 
    )
  create table #Temp2
    (typeid varchar(25),
     qty numeric(18,4),
     upperlimit numeric(18,4),
     lowLimit  numeric(18,4) 
    )
 declare @ERec int
   
 select @ERec=dbo.fn_TypeIDToRec('E',@loginuserid);
 
 
 
  declare @szKtypeid1 varchar(25)
   if ((@szKtypeid='') or (@szKtypeid='%'))
      set @szKtypeid1='A'
   else set @szKtypeid1=@szKtypeid
   set @tmpKtypeId=@szKtypeid+'%'
   
   CREATE TABLE #TABLEKK
	(
		REC INT,
		OBJECTID VARCHAR(50)
	)
	
	insert into #tableKK select Rec,typeid objectId from dbo.fn_KTypeRight(@ERec)
	where typeid not like '[DTCJR]%' and StockUse<>1
	if @szKtypeid1<>'A' begin
		delete from #tablekk where objectId not like @tmpKtypeId
	end
	insert into #tableKK select 0,'A'
   
   SELECT * INTO #ptype  FROM dbo.fn_PTypeRight(@ERec) where deleted=0
create table #tempGoodsstocks
(
qty numeric(18,4),
ktypeid varchar(50),
Ptypeid Varchar(50)
)
If @szKtypeid1='A' begin
	insert into #tempGoodsstocks
	select SUM(a.Qty) QTY,'A' Ktypeid,c.typeid Ptypeid  
	from goodsstocks a,stock b,#ptype c where a.Krec=b.rec and a.prec=c.rec
	and KRec in (select Rec from #tablekk)
	group by c.typeid
end else begin
	insert into #tempGoodsstocks
	select SUM(a.Qty) QTY,b.typeId Ktypeid,c.typeid Ptypeid 
	from goodsstocks a,stock b,#ptype c where a.Krec=b.rec and a.prec=c.rec
	and KRec in (select Rec from #tablekk)
	group by c.typeid,b.typeId
end
if (@usercode='') and (@fullname='') and (@szpym='')
begin
insert into #Temp1
select a.typeid,sum(b.qty) qty,cast(0 as numeric(18,4)) as upperlimit,cast(0 as numeric(18,4)) as lowLimit --into #Temp1
   from #ptype a,#tempGoodsstocks b
where (a.parid=@parid) and (a.deleted=0) and (a.status<>1) --and a.sonnum<>0
  
  and left(b.ptypeid,len(a.typeid))=a.typeid 
  and b.Ktypeid like @tmpKtypeId
group by typeid
insert into #Temp1(typeid,qty,upperlimit,lowLimit)
  select a.typeid,0,0,0 from #ptype a
    where (a.parid = @parid) and (a.deleted=0) and (a.status<>1) and a.sonnum=0
insert into #Temp1(typeid,qty,upperlimit,lowLimit)
select a.typeid,0,sum(upperlimit) upperlimit,sum(lowLimit) lowLimit
   from #ptype a,upperlowLimit c,ptype tmp
where (a.parid = @parid) and (a.deleted=0) and (a.status<>1)  and a.sonnum<>0 and c.PRec=tmp.rec
  
  and left(tmp.typeId,len(a.typeid))=a.typeid  
	and c.ktypeid in (select ObjectId from #tableKK)
  and c.ktypeid = @szktypeid1 
group by a.typeid
insert into #Temp1(typeid,qty,upperlimit,lowLimit)
  select a.typeid,0,0,0 from #ptype a
    where (a.parid = @parid) and (a.deleted=0) and (a.status<>1) and a.sonnum<>0
insert into #Temp1(typeid,qty,upperlimit,lowLimit)
select a.typeid,0,sum(upperlimit) upperlimit,sum(lowLimit) lowLimit
   from #ptype a,upperlowLimit c
where (a.parid =@parid) and (a.deleted=0) and (a.status<>1)  and a.sonnum=0
  
	and c.ktypeid in (select ObjectId from #tableKK)
  and c.ktypeid = @szktypeid1 
  and a.rec=c.PRec
group by typeid
select p.typeid ptypeid,isnull(ls.qty,0) qty, isnull(ls.upperlimit,0) upperlimit,isnull(ls.lowLimit,0) lowLimit from 
  (select typeid,isnull(sum(qty),0) qty,isnull(sum(upperlimit),0) upperlimit,isnull(sum(lowLimit),0) lowLimit
     from #Temp1
     group by typeid) ls,dbo.fn_Ptypeall('') p INNER JOIN #ptype n ON p.rec=n.rec
   where p.typeid=ls.typeid and p.parid=@parid and dbo.GetBitValue(p.flags,25)=0
   order by p.RowOrd
drop table #Temp1
     
end else
begin 
insert into #Temp2
select a.typeid,sum(b.qty) qty,cast(0 as numeric(18,4)) as upperlimit,cast(0 as numeric(18,4)) as lowLimit -- into #Temp2
   from #ptype a,#tempGoodsstocks b
where (a.usercode like @usercode+'%') --
  and a.parid like (@parid+'%')
  and (a.deleted=0) and (a.status<>1)
  
  and a.typeid=b.ptypeid
  and b.Ktypeid like @tmpKtypeId
  and (a.fullname like @fullname)
  and (a.PYZJM like @szpym+'%') 
  and (a.sonnum=0)
group by typeid
insert into #Temp2(typeid,qty,upperlimit,lowLimit)
  select a.typeid,0,0,0 from #ptype a
    where (a.fullname like @fullname)
        and (a.sonnum=0)
        and (a.usercode like @usercode+'%') --
        and a.parid like (@parid+'%')
        and (a.PYZJM like @szpym+'%') 
  and (a.deleted=0) and (a.status<>1) 
 
insert into #Temp2(typeid,qty,upperlimit,lowLimit)
select a.typeid,0,sum(upperlimit) upperlimit,sum(lowLimit) lowLimit
   from #ptype a,upperlowLimit c
where (a.usercode like @usercode+'%') --
  and a.parid like (@parid+'%') 
  and (a.deleted=0) and (a.status<>1) 
	and c.ktypeid in (select ObjectId from #tableKK)
  and c.ktypeid = @szktypeid1 
  and a.rec=c.PRec
  and (a.fullname like @fullname)
  and (a.PYZJM like @szpym+'%') 
group by typeid
select p.typeid ptypeid,isnull(ls.qty,0) qty, isnull(ls.upperlimit,0) upperlimit,isnull(ls.lowLimit,0) lowLimit from 
  (select typeid,sum(qty) qty,sum(upperlimit) upperlimit,sum(lowLimit) lowLimit
     from #Temp2
     group by typeid) ls,dbo.fn_Ptypeall('') p INNER JOIN #ptype n ON p.rec=n.rec
   where p.typeid=ls.typeid and dbo.GetBitValue(p.flags,25)=0
   order by p.RowOrd
drop table #Temp2      
    
end
drop table #tempGoodsstocks
