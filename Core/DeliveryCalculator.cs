namespace CiLab.Core;

public static class DeliveryCalculator
{
    public static int Calculate(int amount, bool pickup)
    {
        if (amount < 0 || amount > 100_000)
            throw new ArgumentOutOfRangeException(nameof(amount));
        if (pickup || amount >= 10_000)
            return 0;
        return 300;
    }
}
