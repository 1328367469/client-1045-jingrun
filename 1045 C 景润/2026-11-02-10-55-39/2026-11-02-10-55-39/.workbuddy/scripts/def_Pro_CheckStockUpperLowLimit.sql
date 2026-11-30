create procedure [dbo].[Pro_CheckStockUpperLowLimit] 
(
	@prec int,
	@ktypeid varchar(50)
)
as
	if @ktypeid='' set @ktypeid='A'
	if exists (select Top 1 1 from UpperLowLimit where ktypeid<>@ktypeid and (@ktypeid='A' or Ktypeid like @ktypeid + '%') and Prec=@prec) begin
		return 1
	end else begin
		return 0
	end
