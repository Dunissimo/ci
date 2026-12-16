using NUnit.Framework;
using CiLab.Core;

namespace CiLab.Tests;

[TestFixture]
public class DeliveryTests
{
    [TestCase(0, false, 300)]
    [TestCase(9999, false, 300)]
    [TestCase(10000, false, 0)]
    [TestCase(10001, false, 0)]
    [TestCase(100000, false, 0)]
    [TestCase(0, true, 0)]
    [TestCase(10000, true, 0)]
    [Property("Requirement", "REQ-APP-02,REQ-APP-03")]
    public void ValidOrder_ReturnsExpectedFee(
        int amount, bool pickup, int expected)
    {
        Assert.That(DeliveryCalculator.Calculate(amount, pickup),
            Is.EqualTo(expected));
    }

    [TestCase(-1, false)]
    [TestCase(100001, false)]
    [TestCase(-1, true)]
    [Property("Requirement", "REQ-APP-01")]
    public void InvalidAmount_Throws(int amount, bool pickup)
    {
        Assert.Throws<ArgumentOutOfRangeException>(() =>
            DeliveryCalculator.Calculate(amount, pickup));
    }
}
