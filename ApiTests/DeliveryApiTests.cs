using System.Text.Json;
using NUnit.Framework;

namespace CiLab.ApiTests;

[TestFixture]
public class DeliveryApiTests
{
    private HttpClient _client = null!;
    private string _base = null!;

    [OneTimeSetUp]
    public void Start()
    {
        var port = Environment.GetEnvironmentVariable("STAGE_PORT");
        Assert.That(port, Is.Not.Null.And.Not.Empty, "STAGE_PORT не задан");
        _base = $"http://127.0.0.1:{port}";
        _client = new HttpClient { Timeout = TimeSpan.FromSeconds(5) };
    }

    [OneTimeTearDown]
    public void Stop() => _client.Dispose();

    [Test]
    [Property("Requirement", "REQ-API-01")]
    public async Task Health_ReturnsOkStatusAndBody()
    {
        var (status, body) = await GetAsync("/health");
        Assert.That(status, Is.EqualTo(200));
        using var doc = JsonDocument.Parse(body);
        Assert.That(doc.RootElement.GetProperty("status").GetString(), Is.EqualTo("ok"));
    }

    [Test]
    [Property("Requirement", "REQ-API-02")]
    public async Task Version_ReturnsCommitOfThisBuild()
    {
        var expected = Environment.GetEnvironmentVariable("REVISION");
        Assert.That(expected, Is.Not.Null.And.Not.Empty, "REVISION не задан");
        var (status, body) = await GetAsync("/version");
        Assert.That(status, Is.EqualTo(200));
        using var doc = JsonDocument.Parse(body);
        Assert.That(doc.RootElement.GetProperty("commit").GetString(), Is.EqualTo(expected));
    }

    [Test]
    [Property("Requirement", "REQ-API-02")]
    public async Task Delivery_AtThreshold_ReturnsZeroFee()
    {
        var (status, body) = await GetAsync("/api/delivery?amount=10000&pickup=false");
        Assert.That(status, Is.EqualTo(200));
        using var doc = JsonDocument.Parse(body);
        Assert.That(doc.RootElement.GetProperty("fee").GetInt32(), Is.EqualTo(0));
    }

    [Test]
    [Property("Requirement", "REQ-API-02")]
    public async Task Delivery_BelowThreshold_ReturnsFee300()
    {
        var (status, body) = await GetAsync("/api/delivery?amount=9999&pickup=false");
        Assert.That(status, Is.EqualTo(200));
        using var doc = JsonDocument.Parse(body);
        Assert.That(doc.RootElement.GetProperty("fee").GetInt32(), Is.EqualTo(300));
    }

    [Test]
    [Property("Requirement", "REQ-API-02")]
    public async Task Delivery_NegativeAmount_Returns400AndErrorCode()
    {
        var (status, body) = await GetAsync("/api/delivery?amount=-1&pickup=false");
        Assert.That(status, Is.EqualTo(400));
        using var doc = JsonDocument.Parse(body);
        Assert.That(doc.RootElement.GetProperty("error").GetString(), Is.EqualTo("amount-range"));
    }

    [Test]
    [Property("Requirement", "REQ-API-03")]
    public async Task Delivery_MissingAmount_Returns400()
    {
        var (status, body) = await GetAsync("/api/delivery?pickup=false");
        Assert.That(status, Is.EqualTo(400));
        Assert.That(body, Does.Contain("amount").IgnoreCase);
    }

    [Test]
    [Property("Requirement", "REQ-API-03")]
    public async Task Delivery_NonNumericAmount_Returns400()
    {
        var (status, body) = await GetAsync("/api/delivery?amount=abc&pickup=false");
        Assert.That(status, Is.EqualTo(400));
        Assert.That(body, Does.Contain("amount").IgnoreCase);
    }

    private async Task<(int Status, string Body)> GetAsync(string path)
    {
        using var response = await _client.GetAsync(_base + path);
        var body = await response.Content.ReadAsStringAsync();
        return ((int)response.StatusCode, body);
    }
}
