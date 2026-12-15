using CiLab.Core;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/", () => "Учебный стенд CI/CD, выпуск C");
app.MapGet("/health", IResult () =>
    Environment.GetEnvironmentVariable("LAB_FAIL_READY") == "true"
        ? Results.StatusCode(503)
        : Results.Ok(new { status = "ok" }));
app.MapGet("/version", () => Results.File(
    Path.Combine(AppContext.BaseDirectory, "release.json"),
    "application/json"));
app.MapGet("/api/delivery", IResult (HttpRequest request) =>
{
    var amountText = request.Query["amount"].ToString();
    var pickupText = request.Query["pickup"].ToString();
    if (!int.TryParse(amountText, out var amount))
        return Results.BadRequest(new { error = "amount-invalid" });
    if (!bool.TryParse(pickupText, out var pickup))
        return Results.BadRequest(new { error = "pickup-invalid" });
    try
    {
        return Results.Ok(new
        {
            fee = DeliveryCalculator.Calculate(amount, pickup)
        });
    }
    catch (ArgumentOutOfRangeException)
    {
        return Results.BadRequest(new { error = "amount-range" });
    }
});
app.Run();
