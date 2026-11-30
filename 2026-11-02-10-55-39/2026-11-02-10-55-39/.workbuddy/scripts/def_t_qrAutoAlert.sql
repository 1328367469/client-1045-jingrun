 CREATE     procedure t_qrAutoAlert  
( @szAlertType varchar(20),  
  @szKtypeid varchar(25) = '',  --库存上下限的仓库ID或近效期仓库、失效期仓库  
  @dPtypeNearDate datetime, --近效期的天数  
  @dYsDate        datetime, --应收帐款的天数  
  @dYfDate        datetime,--应付帐款的天数   
  @dDay           int,--滞销管理天数   
  @dyyzz          int,--营业执照   
  @dxkz           int,--许可证  
  @dfrwts         int=0,--法人委托书  
  @dzlbzxys       int=0,--质量保证协议书    
  @nAlertCount integer output,  
  @MEDVerSion int=0,  
  @nofficeid int = 0,
  @Day int=0,
  @Day1 int=0,
  @TranTime INT = 0,
  @Loginuser int = 0,
  @nOrderBuy int = 0,
  @nOrderSale int = 0,
  @nLoanOverDay int=0
  )   
as  
declare @szKtypeid_a varchar(25)  
declare @SZSQL varchar(8000),   
  @Krec int  
declare @begin datetime   --会员卡报警开始时间
declare @end datetime     --会员卡报警结束时间
select @begin=getdate()  
select @end=dateadd(day,@day,@begin)
select @Krec = 0  
select @Krec = isnull(dbo.fn_TypeIDToRec('K',@szKtypeid),0)   
if @szAlertType = 'STOCKUPPER'  --库存上限  
  begin  
       if @szKtypeid=''   
          set @szKtypeid_a='A'  
       else set @szKtypeid_a=@szKtypeid  
   
      select @nAlertCount = count(*)  
 from   
          (select a.pRec,a.ktypeid,a.upperlimit,a.lowlimit,sum(isnull(c.qty,0)) qty   
             from upperlowLimit a
             INNER JOIN dbo.fn_PTypeRight(@Loginuser) p ON a.PRec=p.Rec
             left join (select a.*,b.typeid KTypeid from goodsstocks a,stock b where a.krec=b.rec) c on a.pRec=c.pRec  
             and c.ktypeid like @szktypeid+'%'  
             and c.ktypeid not like '[DTCJR]%'  
       and c.ktypeid not in (select typeid from stock where stockuse=1)  
   ,ptype d  
           where   
             --and a.ktypeid like @szKtypeId_a+'%'  
   a.ktypeid = @szKtypeId_a  
             and a.pRec=d.rec  
             and d.deleted=0  
           group by a.pRec,a.ktypeid,a.upperlimit,a.lowlimit  
           having (a.upperlimit <> 0) and a.upperlimit<sum(isnull(c.qty,0))) S   
 end  
if @szAlertType = 'STOCKLOW'    --库存下限  
  begin  
    if @szKtypeid='' set @szKtypeid_a='A' else set @szKtypeid_a=@szKtypeid  
     select @nAlertCount = count(*)  
       from  
 (select a.pRec,a.ktypeid,a.upperlimit,a.lowlimit,sum(isnull(c.qty,0)) qty   
             from upperlowLimit a 
             INNER JOIN dbo.fn_PTypeRight(@Loginuser) p ON a.PRec=p.Rec
             left join (select a.*,b.typeid KTypeid from goodsstocks a,stock b where a.krec=b.rec) c on a.pRec=c.pRec  
			 AND c.ktypeid like @szktypeid+'%'  
             and c.ktypeid not like '[DTCJR]%'  
       and c.ktypeid not in (select typeid from stock where stockuse=1)  
    ,ptype d  
           where   
             --and a.ktypeid like @szKtypeId_a+'%'  
       a.ktypeid = @szKtypeId_a  
             and a.pRec=d.rec  
             and d.deleted=0  
	     and d.sonnum=0
           group by a.pRec,a.ktypeid,a.upperlimit,a.lowlimit  
           having (a.lowlimit <> 0) and a.lowlimit>sum(isnull(c.qty,0))  
          ) S  
  end  
if @szAlertType = 'YS'          --应收帐款  
  begin  
--select distinct billID,status into #statusA from inoutstocktable   
--select @nAlertCount=count(*) from   
--(  
  --select b.typeid,b.fullname,ls.BillCode,ls.billID,ls.Moneydate,ls.jsyetotal,ls.totalmoney,ls.bille,ls.billtype,e.fullname jsr  
/*  select @nAlertCount=count(*)   
  from btype b,  
      (select a.bRec,a.Billcode,a.billID,a.uniquebillid,a.moneydate,  
             JsyeTotal=case when c.billtype=207 then a.JsyeTotal+isnull(c.JsyeTotal,0)   
                            when c.billtype=210 then a.JsyeTotal+isnull(-c.JsyeTotal,0)  
                        else  a.JsyeTotal+isnull(c.JsyeTotal,0)   
                       end ,  
             totalmoney=case when c.billtype=207 then a.totalmoney+isnull(c.totalmoney,0)  
                             when c.billtype=210 then a.totalmoney+isnull(-c.totalmoney,0)  
                         else a.totalmoney+isnull(c.totalmoney,0)  
                        end ,a.bille,a.billtype,a.eRec from  
       ( select bRec,Billcode,a.billID,a.uniquebillid,moneydate,JsyeTotal=case  when BillType in(11,203) then JsyeTotal  
                                                                        when billtype=45 then -JsyeTotal  
                                                                  end,  
         totalmoney=case  when BillType in(11,203) then totalmoney  
                          when billtype=45 then -totalmoney  
                    end,bille,billtype,nextbillid,eRec  
         from billindex a,(select distinct billID,status from inoutstocktable) b  
         where a.billID=b.billID and a.moneydate < cast(@dYsDate as varchar(30)) and a.JsyeTotal <> 0 and b.status=0  
               and (a.draft=0) and (a.redword=0) and ( a.BillType in(11,203,45))  
         union all  
         select m.bRec,m.Billcode,m.billID,m.uniquebillid,m.billdate+p.creditdays moneydate,JsyeTotal=case  when m.BillType=704 then JsyeTotal  
                                                                        when m.billtype=707 then -JsyeTotal  
                                                                  end,  
         totalmoney=case  when m.BillType=704 then totalmoney  
                          when m.billtype=707 then -totalmoney  
                    end,bille,billtype,nextbillid,eRec  
         from billindex m,btype p,posinfo c  
         where m.bRec=p.typeid and m.posid=c.posid and c.postype=2 and m.billdate < cast(cast(@dYsDate as varchar(30)) as datetime)- p.creditdays and m.JsyeTotal <> 0   
              and (m.draft=0) and (m.redword=0) and ( m.BillType in(704,707))  
       ) a,  
       (select nextbillid,billtype,sum(totalmoney) totalmoney ,sum(JsyeTotal) JsyeTotal from billindex  
          where  billdate< cast(@dYsDate as varchar(30))  and redword=0 and draft=0  and billtype in (207,210)   
           group by nextbillid,billtype) as c  
      where               
         a.uniquebillid*=c.nextbillid                    
         ) ls,employee e  
          
  where b.typeid = ls.bRec  
    and b.deleted = 0 and b.typeid <> '00000'  
    and ls.eRec=e.typeid  
*/  
--只是统计数量不用那么复杂   
if @MEDVerSion=2 begin --门店版报警特殊处理  
 select @nAlertCount=count(*)   
   from btype b,  
     ( select bRec  
    from billindex a  
    where   
         a.moneydate < cast(@dYsDate as varchar(30)) and a.JsyeTotal <> 0   
       and (a.draft=0) and (a.redword=0) and ( a.BillType in(11,203,45,503,215,515)) and OfficeId = @nofficeid  
    union all  
    select m.bRec  
    from billindex m,btype p,posinfo c  
    where m.bRec=p.rec and m.posid=c.posid   
    and c.postype=2 and isnull(moneydate,dbo.[GP_GetCreditDate](p.creditdays ,billdate)) < cast(cast(@dYsDate as varchar(30)) as datetime)  
      and m.JsyeTotal <> 0   
      and c.PosId = @nofficeid  
      and (m.draft=0) and (m.redword=0) and ( m.BillType in(704,707))  
     ) ls  
           
   where b.rec = ls.bRec and b.StopSale = 0   
  and b.deleted = 0 and b.typeid <> '00000'  
 end else begin  
  select @nAlertCount=count(*)   
   from btype b,  
     ( select bRec  
    from billindex a  
    where a.moneydate < cast(@dYsDate as varchar(30)) and a.JsyeTotal <> 0   
       and (a.draft=0) and (a.redword=0) and ( a.BillType in(11,203,45,503,215,515))  
       and a.posid not in (select posid from posinfo where postype = 2)  
    union all  
    select m.bRec  
    from billindex m,btype p,posinfo c  
    where m.bRec=p.rec and m.posid=c.posid   
    and c.postype=2 and isnull(moneydate,dbo.[GP_GetCreditDate](p.creditdays ,billdate)) < cast(cast(@dYsDate as varchar(30)) as datetime)  
      and m.JsyeTotal <> 0   
      and (m.draft=0) and (m.redword=0) and ( m.BillType in(704,707))  
     ) ls  
           
   where b.rec = ls.bRec  and b.StopSale =0  
  and b.deleted = 0 and b.typeid <> '00000'  
   
 end  
   
   
--  order by b.typeid  
    
--) as a   
    
  --print (@SZSQL)  
  --set @SZSQL = 'select * into #YSTEMPP from ('+ @SZSQL + ') as a'  
  --exec (@SZSQL)   
    
    
  --select @nAlertCount=count(*) from #YSTEMPP  
    
/*  select @nAlertCount=count(*)  
  from btype b  
       join  
       ( select bRec,Billcode,billID,moneydate,JsyeTotal,totalmoney,bille,billtype  
         from billindex   
         where moneydate < @dYsDate and JsyeTotal <> 0 and (draft=0) and (redword=0) and ( BillType = 11 or BillType = 203 )  
       ) a  
       on b.typeid = a.bRec  
  where b.deleted = 0 and b.typeid <> '00000'  
*/   
/*  
select @nAlertCount=count(*)   
from btype a   
inner join (select bRec from billindex where moneydate < @dYsDate and jsFlag not in (8,9) and draft = 0  and redword = 0 and billtype in (11,203)) as b   
on a.typeid = b.bRec  
where a.deleted = 0 and a.typeid <> '00000'  
*/  
  end     
if @szAlertType = 'YF'          --应付帐款  
  begin  
  --select distinct billID,status into #statusB from inoutstocktable  
    
/*    
select @nAlertCount=count(*) from   
(  
  select b.typeid,b.fullname,ls.BillCode,ls.billID,ls.Moneydate,ls.jsyetotal,ls.totalmoney,ls.bille,ls.billtype,e.fullname jsr  
 from btype b,  
     (select a.bRec,a.Billcode,a.billID,a.uniquebillid,a.moneydate,  
          JsyeTotal=case when c.billtype=209 then a.JsyeTotal+isnull(c.JsyeTotal,0)   
                         when c.billtype=208 then a.JsyeTotal+isnull(-c.JsyeTotal,0)  
                     else a.JsyeTotal+isnull(c.JsyeTotal,0)   
                    end,  
          totalmoney=case when c.billtype=209 then a.totalmoney+isnull(c.totalmoney,0)   
                         when c.billtype=208 then a.totalmoney+isnull(-c.totalmoney,0)  
                     else a.totalmoney+isnull(c.totalmoney,0)   
                    end,a.bille,a.billtype,a.eRec  
       from  
       ( select bRec,Billcode,a.billID,a.uniquebillid,moneydate,  
         JsyeTotal=case when billtype in (34,206) then JsyeTotal  
                        when billtype=6 then -JsyeTotal  
                   end,  
         totalmoney=case when billtype in (34,206) then totalmoney  
                        when billtype=6 then -totalmoney  
                   end,bille,billtype,nextbillid,eRec  
         from billindex a,(select distinct billID,status from inoutstocktable) b  
         where a.billID=b.billID and a.moneydate < @dYfDate and JsyeTotal <> 0   
           and (draft=0) and (redword=0) and ( BillType in(34,206,6))  
       ) a,  
        (select nextbillid,billtype,sum(totalmoney) totalmoney ,sum(JsyeTotal) JsyeTotal from billindex  
          where  billdate< @dYfDate  and redword=0 and draft=0  and billtype in (209,208)   
           group by nextbillid,billtype) c  
       where a.uniquebillid*=c.nextbillid            
         ) ls ,employee e  
         
  where b.typeid = ls.bRec  
    and ls.eRec=e.typeid   
    and b.deleted = 0 and b.typeid <> '00000'  
 -- order by b.typeid  
) a   
    
*/  
--只是统计数量不用那么复杂   
select @nAlertCount=count(*) from   
(  
  select b.typeid,b.fullname,ls.BillCode,ls.billID,ls.Moneydate,ls.bille,ls.billtype  
 from btype b,  
     ( select bRec,Billcode,a.billID,a.uniquebillid,moneydate,  
         bille,billtype,nextbillid,eRec  
         from billindex a  
         where  a.moneydate <  @dYfDate and JsyeTotal <> 0   
           and (draft=0) and (redword=0) and ( BillType in(34,206,6,513,216,516))  
       ) ls   
         
  where b.rec = ls.bRec and b.StopSale = 0  
    and b.deleted = 0 and b.typeid <> '00000'  
)a  
    
  /*  
  select @nAlertCount=count(*)  
  from btype b  
       join  
       ( select bRec,Billcode,billID,moneydate,JsyeTotal,totalmoney,bille,billtype  
         from billindex   
         where moneydate < @dYfDate and JsyeTotal <> 0 and (draft=0) and (redword=0) and ( BillType = 34 or BillType = 206 )  
       ) a  
       on b.typeid = a.bRec  
  where b.deleted = 0 and b.typeid <> '00000'  
  */  
  end     
if @szAlertType = 'PTYPENEAR'   --近效期药品查询  
  begin  
  select @nAlertCount=count(1) from goodsstocks a,stock b,dbo.fn_PTypeRight(@Loginuser) p  
  where a.prec=p.rec and a.Krec=b.rec and ValidityPeriod >= convert(varchar(10),getdate(),20) and ValidityPeriod <= dateadd(day,p.ValidityDays,@dPtypeNearDate) and left(b.typeid,1) not in ('T','D','C','J','R')  
        and left(b.typeid,len(@szKtypeid)) = @szktypeid AND p.deleted=0
  end   
if @szAlertType = 'PTYPEOVER'   --失效期药品查询  
  begin  
  select @nAlertCount=count(*) from goodsstocks a,stock b,dbo.fn_PTypeRight(@Loginuser) p 
  where a.Krec=b.rec and a.PRec=p.Rec AND ValidityPeriod <= convert(varchar(10),getdate(),20) and left(b.typeid,1) not in ('T','D','J','R')  
        and left(b.typeid,len(@szKtypeid)) = @szktypeid   AND p.deleted=0
  end   
if @szAlertType = 'CREDIT'   --信用额度查询  
  begin  
  select @nAlertCount=count(*) from btype  
  where creditcount>0 and ArTotal>creditcount and deleted = 0  
  end  
if @szAlertType = 'SALESTOP'  --停售药品  
  begin  
  select @nAlertCount=count(*) from goodsstocks a,stock b,dbo.fn_PTypeRight(@Loginuser) p  
  where a.Krec=b.rec  AND a.prec=p.Rec
  and (@Krec = 0 or a.KRec = @Krec)  
  and StopUse in (1,2)   
  and b.type not in('J','C')
  end  
if @szAlertType = 'OUTDATA'  --滞销药品  
  begin  
declare @StockIncludeTD int  
  exec gp_getsubvalue 'StockIncludeTD',@StockIncludeTD output--hwr add 20030922 是否包含代销药品,为1,包含代销药品  
/*  select @nAlertCount=count(*) from   
    (select a.pRec,a.ktypeid,a.jobnumber,a.intime,a.price,b.*,c.fullname sname,a.qty   
      from goodsstocks a,ptype b,stock c  
     where a.pRec=b.typeid  
       and a.ktypeid=c.typeid  
       and a.ktypeid not like '[C]%'  
       and datediff(day,a.intime,getdate())+1>=@dDay) ls  
*/  
select @nAlertCount=count(*) from (    
select a.pRec,a.krec,a.jobnumber,a.intime,a.price,b.*,c.fullname sname,a.qty,d.fullname bname ,a.ptypesource  
  from goodsstocks a 
  INNER JOIN dbo.fn_PTypeRight(@Loginuser) p ON a.PRec=p.Rec
  left join btype d on a.providerid=d.rec,ptype b,stock c  
  where a.pRec=b.rec  
    and a.krec=c.rec  
    and b.deleted=0  
    and (@Krec = 0 or a.KRec = @Krec)  
    and (c.typeid not like '[TDCJR]%') --and  (a.ktypeid not like 'D%'))  
    and datediff(day,a.intime,getdate())+1>=@dDay  
--    and a.ptypesource in (0,3,@StockIncludeTD)  
union all  
select a.pRec,a.krec,a.jobnumber,a.intime,a.price,b.*,c.fullname sname,a.qty,d.fullname bname ,a.ptypesource  
  from goodsstocks a 
  INNER JOIN dbo.fn_PTypeRight(@Loginuser) p ON a.PRec=p.Rec
  left join btype d on a.providerid=d.rec,ptype b,stock c  
  where a.pRec=b.rec  
    and a.krec=c.rec  
    and b.deleted=0  
    and (@Krec = 0 or a.KRec = @Krec)  
    and ((c.typeid not like '[TDJR]%') and  (c.typeid like 'C%'))  
    and datediff(day,a.intime,getdate())+1>=@dDay   
--    and a.ptypesource in (0,3,@StockIncludeTD)  
) a  
  end  
if @szAlertType='yyzz'   
  begin  
    select @nAlertCount=count(a.bRec) from vBusinessLicence a,btype b  
       where datediff(day,cast(a.dealrange as datetime),getdate())>=-@dyyzz  
         and a.BasicID=b.rec and b.StopSale = 0 and b.sonnum=0  
         and b.deleted=0  
      
  end  
if @szAlertType = '' --负库存报警  
begin  
 select @nAlertCount = COUNT(1)  
 from dbo.fn_Ptypeall('') P  
 INNER JOIN dbo.fn_PTypeRight(@Loginuser) n ON p.Rec=n.Rec
  left join (Select PRec,SUM(Qty) as Qty from GoodsStocks i where (@Krec = 0 or exists(Select 1 from Stock k where i.kRec = k.rec and k.Rec = @Krec)) group by PRec) KC on P.Rec = KC.PRec  
 where p.sonnum  = 0  
 and Qty < 0  
end  
if @szAlertType='xkz'   
  begin  
    select @nAlertCount=count(a.bRec) from vAdmitLicence a,btype b  
       where datediff(day,a.validityperiod,getdate())>=-@dxkz and b.StopSale = 0  
         and a.BasicID=b.rec and b.sonnum=0  
         and b.deleted=0   
         and BasicType = 3  
      
  end  
if @szAlertType='frwts'  
  begin  
	select @nAlertCount=count(b.Rec) from BasicCert t inner join BTYPEAttorney y on t.CertID=y.ID inner join btype b on t.BasicID=b.Rec 
	where CertType=9509 and b.deleted=0 and b.StopSale=0 and  datediff(day,y.enddate,getdate())>=-@dfrwts 
  end  
if @szAlertType='zlbzxys'  
  begin  
      select @nAlertCount=count(a.bTypeID) from GSP_G_QualityAgreement a,btype b  
        where datediff(day,a.canceldate,getdate())+1>-@dzlbzxys and b.StopSale = 0  
            and a.btypeid=b.typeid  
            and b.deleted=0  
      and cancelsign=0  
  end  
if @szAlertType='yhyps'  
  begin  
    /* delete gspz_pmaintain_sgyhjl from  gspz_pmaintain_sgyhjl   
     where xh not in(select xh from gspz_pmaintain_sgyhjl    
      where (pRec in(select pRec from goodsstocks)   
     and jobnumber in(select jobnumber from goodsstocks)  
     and ktypeid in(select ktypeid from goodsstocks)  
     and price in(select price from goodsstocks)  
     and providerid in(select providerid from goodsstocks)  
     and ptypesource in(select ptypesource from goodsstocks)  
     and gtypeid in(select gtypeid from goodsstocks)  
     and stockUniqueid in(select stockUniqueid from goodsstocks)  
     and opercostprice in(select opercostprice from goodsstocks)))
    
   delete gspz_pmaintain_sgyhjl from  gspz_pmaintain_sgyhjl   
     where xh not in(select a.xh from gspz_pmaintain_sgyhjl a,goodsstocks b,ptype p,stock s,klocation k   
      where (a.ptypeid=p.typeid   
     and b.krec=s.rec  
     and b.pRec=p.rec    
     and b.grec=k.rec  
     and a.jobnumber=b.jobnumber  
     and a.ktypeid=s.typeid   
     and a.price =b.price   
     and a.providerid=b.providerid  
     and a.ptypesource=b.ptypesource  
     and a.gtypeid =k.Uid  
     and a.stockUniqueid=b.stockUniqueid))  */  
     
     declare @ycs int,@currdate datetime,@ksxh int,@xh int,@zdyhpzs int,@cgyhpzs int,@jgs int,@counttmp int ,@yhid int  
--getdate()  
     select @currdate=convert(datetime,convert(varchar(10),getdate(),120))  
   select @counttmp =count(*) from gspz_pmaintain_zdyhtimeset where ifyh = 0   
   if @counttmp = 0  
   set @counttmp = 1  
     select @jgs=90/@counttmp  
     
   
     
   create table #temp(id int)
   if @nofficeid = 0
      insert into #temp 
	    select  id from gspz_pmaintain_zdyhtimeset s,gspz_pmaintain_StockList k ,dbo.fn_KTypeRight(@Loginuser) Stock 
	  where s.id = k.YhID and ifyh=0 and yhsjd<=GETDATE()  and Stock.Rec = k.KRec and Stock.flag = 0
	  order by yhsjd desc   
   else
      insert into #temp 
	  select  id from gspz_pmaintain_zdyhtimeset s,gspz_pmaintain_StockList k ,dbo.fn_KTypeRight(@Loginuser) Stock
	  where s.id = k.YhID and ifyh=0 and yhsjd<=GETDATE()  and Stock.Rec = k.KRec and Stock.flag = 1
	  and Stock.typeId  in( select t.typeId from  PosInfo p, Stock t where p.KRec = t.Rec and t.deleted = 0 and posid=@nofficeid
	                        union all
	                        select 'C'+t.typeId from  PosInfo p, Stock t where p.KRec = t.Rec and t.deleted = 0 and posid=@nofficeid
	                        )
	  order by yhsjd desc
	  
--     if @yhid>0
--       begin  
--          select @ycs=cs from gspz_pmaintain_sgyhjl where cs is not null  and yhid =@yhid
--          select @xh=xh from gspz_pmaintain_zdyhtimeset where ifyh=0 and yhsjd<=@currdate and yhsjd>@currdate-@jgs  and id=@yhid
--          select @ksxh=xh from gspz_pmaintain_zdyhtimeset where ifyh=0 and id=@yhid order by xh desc  
--          if @xh<=@ycs --第一个月  
--             begin  
--               --常规养护药品  
--               select @cgyhpzs=count(*)/(@ycs-@ksxh+1)*(@xh-@ksxh+1) from gspz_pmaintain_sgyhjl a left join (select a.*,s.typeid kTypeId from posinfo a,stock s where a.krec=s.rec ) p on (a.ktypeid = p.ktypeid or a.ktypeid = 'C'+p.ktypeid ) where  fpbz=1 and zdcgbz='c' and isnull(p.ConnectType,0) = 0  and yhid =@yhid
--               --重点养护药品  
--               select @zdyhpzs=count(*)/(@ycs-@ksxh+1)*(@xh-@ksxh+1) from gspz_pmaintain_sgyhjl a left join (select a.*,s.typeid kTypeId from posinfo a,stock s where a.krec=s.rec ) p on (a.ktypeid = p.ktypeid or a.ktypeid = 'C'+p.ktypeid ) where datediff(
--day,convert(datetime,convert(varchar(10),ksyhdate)),getdate())<=30 AND datediff(day,convert(datetime,convert(varchar(10),ksyhdate)),getdate())>=0 and zdcgbz='z' and isnull(p.ConnectType,0) = 0  and yhid =@yhid
--             end  
--          else if @ycs<@xh and @xh<=@ycs*2 --第二个月  
--             begin  
--               --常规养护药品  
--               select @cgyhpzs=count(*)/(@ycs*2-@ksxh+1)*(@xh-@ksxh+1) from gspz_pmaintain_sgyhjl a left join (select a.*,s.typeid kTypeId from posinfo a,stock s where a.krec=s.rec ) p on (a.ktypeid = p.ktypeid or a.ktypeid = 'C'+p.ktypeid ) where  fpbz=2
-- and zdcgbz='c' and isnull(p.ConnectType,0) = 0  and yhid =@yhid
--               --重点养护药品  
--               select @zdyhpzs=count(*)/(@ycs*2-@ksxh+1)*(@xh-@ksxh+1) from gspz_pmaintain_sgyhjl a left join (select a.*,s.typeid kTypeId from posinfo a,stock s where a.krec=s.rec ) p on (a.ktypeid = p.ktypeid or a.ktypeid = 'C'+p.ktypeid ) where datediff(day,convert(datetime,convert(varchar(10),ksyhdate)),getdate())<=30 AND datediff(day,convert(datetime,convert(varchar(10),ksyhdate)),getdate())>=0 and zdcgbz='z' and isnull(p.ConnectType,0) = 0  
--             end  
--          else if @ycs*2<@xh and @xh<=@ycs*3   --第三个月  
--             begin  
--               --常规养护药品  
--               select @cgyhpzs=count(*)/(@ycs*3-@ksxh+1)*(@xh-@ksxh+1) from gspz_pmaintain_sgyhjl a left join (select a.*,s.typeid kTypeId from posinfo a,stock s where a.krec=s.rec ) p on (a.ktypeid = p.ktypeid or a.ktypeid = 'C'+p.ktypeid ) where  fpbz=3
-- and zdcgbz='c' and isnull(p.ConnectType,0) = 0  and yhid =@yhid 
--               --重点养护药品  
--               select @zdyhpzs=count(*)/(@ycs*3-@ksxh+1)*(@xh-@ksxh+1) from gspz_pmaintain_sgyhjl a left join (select a.*,s.typeid kTypeId from posinfo a,stock s where a.krec=s.rec ) p on (a.ktypeid = p.ktypeid or a.ktypeid = 'C'+p.ktypeid ) where datediff(day,convert(datetime,convert(varchar(10),ksyhdate)),getdate())<=30 AND datediff(day,convert(datetime,convert(varchar(10),ksyhdate)),getdate())>=0 and zdcgbz='z' and isnull(p.ConnectType,0) = 0  and yhid =@yhid
--           end  
--    end   
 select @nAlertCount=COUNT(*) from gspz_pmaintain_sgyhjl a left join klocation kg on a.gtypeId =kg.Uid inner join dbo.fn_KTypeRight(@Loginuser) k on a.KTypeId = k.TypeId,ptype p
 where a.ptypeID=p.typeId AND yhid in(select *from  #temp) and ifyh =0 AND p.deleted=0 AND p.Conserve<2 
AND EXISTS(SELECT * FROM GoodsStocks g WHERE g.PRec=p.Rec AND g.StopUse=0 and a.jobnumber=g.jobnumber 
and k.Rec=g.KRec and abs(g.price-a.price)<0.0001 
and a.providerid=g.providerid and  isnull(kg.Rec,0)=g.gRec
 and a.stockUniqueid=g.stockUniqueid and  a.Ptypesource=g.Ptypesource 
 and a.jobcode=g.jobcode and a.GermJobNumber=g.GermJobNumber
  and a.CheckReportNo=g.CheckReportNo)
  end   
  
if @szAlertType ='BtypeGMP'  
begin  
   select @nAlertCount=count(typeid) from Btype where datediff(day,GSPValidityPeriod,getdate())>=-@dDay and not (GSPValidityPeriod is null)  
   and deleted = 0 and sonnum = 0  and StopSale = 0  
end  
if @szAlertType ='PermitNoPeriod'  
begin  
   select @nAlertCount=count(typeid) from dbo.QXRegistration q INNER JOIN dbo.BasicCert b ON q.ID=b.CertID  AND b.CertType=9513 INNER JOIN dbo.fn_PTypeRight(@Loginuser) p ON b.BasicID=p.Rec
   AND p.PermitNo=q.usercode AND p.PermitNoPeriod=q.EndDate
    where datediff(day,PermitNoPeriod,getdate())>=-@dDay and not (PermitNoPeriod is null)  
   and deleted = 0 and sonnum = 0 and  StopSale = 0  
end  
if @szAlertType = 'MinusStockQuery'  
begin  
 exec GP_MinusStockQuery @Krec = @Krec  
 select @nAlertCount = @@ROWCOUNT  
end  
if @szAlertType = 'VIPCardBirth'
begin
 select @begin=dbo.gp_TruncDate(GETDATE()) --dateadd(day,-1,getdate())  
 select @end=dateadd(day,@day+1,@begin)
 DECLARE @nAlertCount10 INT
  select @nAlertCount=count(*) 
  from vipcard where lose = 0 and stopuse = 0 and deleted = 0 and islife=1 
  and ((dateadd(year,datediff(year,birthday,@begin),birthday) between @begin and @end) 
		or (dateadd(year,datediff(year,birthday,@begin)+1,birthday) between @begin and @end))
	  AND BirthType=0
 select @begin=dbo.fn_GetLunar(@begin) 
 select @end=dbo.fn_GetLunar(@end)	  
  select @nAlertCount10=count(*) from vipcard 
  where lose = 0 and stopuse = 0 and deleted = 0 and islife=1 
       and ((dateadd(year,datediff(year,birthdayCN,@begin),birthdayCN) between @begin and @end) or (dateadd(year,datediff(year,birthdayCN,@begin)+1,birthdayCN) between @begin and @end))  
                 AND BirthType=1
 SELECT @nAlertCount = @nAlertCount10 +@nAlertCount	  
end
  
if @szAlertType = 'VIPCardVali'
begin
 select @begin=dbo.gp_TruncDate(GETDATE()) --getdate()  
 select @end=dateadd(day,@day1,@begin)
  select @nAlertCount=count(*) from VIPcard where deleted = 0  and lose=0 and stopuse=0 and islife=1 and  ValidityDate < @end 
end
if @szAlertType = 'BackProfitPan'
begin
select @nAlertCount =COUNT(*) from (
   select BillID,case when plantype =1  then plandate else
	 dbo.fn_GetPlanDate(CAST(plandate AS int),GETDATE())  end plandate from ProfitPlanIndex 
	 where BillType = 720 and LastDate is null   and ifCheck =1
	 ) a where plandate<CONVERT(varchar(10),getdate(),120)
end
if @szAlertType = 'GetProfitPan'
begin
select @nAlertCount =COUNT(*) from (
   select BillID,case when plantype =1  then plandate else
	 dbo.fn_GetPlanDate(CAST(plandate AS int),GETDATE())  end plandate from ProfitPlanIndex 
	 where BillType = 722 and LastDate is null   and ifCheck =1
	 ) a where plandate<CONVERT(varchar(10),getdate(),120)
end  
if @szAlertType = 'GetTranTimeLimit'
BEGIN
	SELECT @nAlertCount = COUNT(1)
	FROM  GSP_WTTransitRecord G  
	WHERE g.ReDate IS NULL 
	AND g.TranTimeLimit > 0
	AND DATEADD(HOUR,g.TranTimeLimit - @TranTime,g.SendDate) < GETDATE()
	--AND DATEDIFF(HOUR,g.SendDate,GETDATE()) > g.TranTimeLimit - @TranTime
end  
if @szAlertType = 'OrderBuyBill'
begin
	select @nAlertCount = COUNT(1) from OrderIndex where GETDATE() >=DATEADD(DAY,-@nOrderBuy,ReachDate)  and billtype = 301 and BillOver = 0 and checked = 1
end
if @szAlertType = 'OrderSaleBill'
begin
	select @nAlertCount = COUNT(1) from OrderIndex where GETDATE() >=DATEADD(DAY,-@nOrderSale,ReachDate)  and billtype = 300 and BillOver = 0 and checked = 1
end
if @szAlertType = 'LoanOverDay'
begin
	select @nAlertCount = COUNT(1) from goodsstocks g INNER JOIN dbo.fn_PTypeRight(@Loginuser) p ON g.PRec=p.Rec where g.type='j' AND p.deleted=0 and datediff(day,convert(varchar(10),intime,20),convert(varchar(10),getdate(),20))>@nLoanOverDay
end
  
