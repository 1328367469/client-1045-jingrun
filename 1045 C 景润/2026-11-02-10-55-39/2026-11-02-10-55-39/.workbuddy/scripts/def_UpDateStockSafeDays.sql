Create Proc [dbo].[UpDateStockSafeDays]
(
  @PTypeID varchar(30),
  @SafeStockDays int
)
AS
	declare @sonnum int
	set @sonnum = 0
	declare @ParID varchar(50)
	set @ParID = '00000' 
	declare @TG int
	exec Gp_XW_BaseUpdateTag 'P',@TG out
	Update ptype set SafeStockDays =@SafeStockDays,Updatetag =@TG where  typeId like @PTypeID+'%' and deleted =0 
	
	 
