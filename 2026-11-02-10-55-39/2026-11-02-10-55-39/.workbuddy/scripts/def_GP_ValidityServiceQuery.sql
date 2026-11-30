CREATE PROC GP_ValidityServiceQuery
(
	@ID	ctInt = 0,
	@BillCode  VARCHAR(50)='',
	@BillDateBegin  VARCHAR(10)='',
	@BillDateEnd  VARCHAR(10)='',
	@JobCode   VARCHAR(100)='',
	@Buyer     VARCHAR(100)='',
	@BuyDateBegin VARCHAR(10)='',
	@BuyDateEnd VARCHAR(10)='',	
	@Tel    VARCHAR(50)='',
	@Service  VARCHAR(256)='',
	@ETypeID   VARCHAR(50)='',
	@CsTypeName VARCHAR(100)='',
	@PtypeID  VARCHAR(50)='',
	@LoginUserRec ctInt=0
)
AS
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
 IF @Id = 0 
	SELECT p.typeId AS PTypeID,V.*,e.FullName AS EName 
	FROM GSP_ValidityService v INNER JOIN dbo.fn_PTypeRight(@LoginUserRec) p ON v.PRec = p.Rec AND p.deleted = 0
		LEFT JOIN cstype c ON p.Area=c.Rec
		LEFT JOIN dbo.employee e ON v.BillE = e.typeId 
	WHERE  BillCode  LIKE  '%'+@BillCode+'%'
	     AND  P.typeID  LIKE @PtypeID+'%'
	     AND  c.FullName  LIKE  '%'+@CsTypeName+'%'
	     AND  v.Tel LIKE  '%'+@Tel+'%'
	     AND  v.Buyer LIKE  '%'+@Buyer+'%'
	     AND  v.Service LIKE  '%'+@Service+'%'
	     AND  v.JobCode LIKE  '%'+@JobCode+'%'
	     AND  v.BillDate  BETWEEN @BillDateBegin AND @BillDateEnd
	     AND  v.BuyDate  BETWEEN @BuyDateBegin AND @BuyDateEnd
	     AND  isnull(e.typeID,cast('' as varchar(2)))  LIKE @ETypeID+'%'
 ELSE
	SELECT p.typeId AS PTypeID,V.*,e.FullName AS EName FROM GSP_ValidityService v INNER JOIN dbo.ptype p ON v.PRec = p.Rec AND p.deleted = 0
		LEFT JOIN dbo.employee e ON v.BillE = e.typeId
	WHERE ID = @ID 
