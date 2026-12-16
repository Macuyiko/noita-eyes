using System;

public static class Windows
{
    private const int Q = 83;
    private static readonly UInt128 All = ((UInt128)1 << Q) - 1;

    private static UInt128 Rotate(UInt128 set, int by)
    {
        return ((set << by) | (set >> (Q - by))) & All;
    }

    private static bool CanMatch(UInt128[] domains)
    {
        Span<int> owner = stackalloc int[Q];
        owner.Fill(-1);
        for (int label = 0; label < domains.Length; label++)
        {
            UInt128 seen = 0;
            if (!Augment(domains, owner, label, ref seen))
                return false;
        }
        return true;
    }

    private static bool Augment(UInt128[] domains, Span<int> owner, int label, ref UInt128 seen)
    {
        for (int x = 0; x < Q; x++)
        {
            UInt128 bit = (UInt128)1 << x;
            if ((domains[label] & bit) == 0 || (seen & bit) != 0)
                continue;
            seen |= bit;
            if (owner[x] < 0 || Augment(domains, owner, owner[x], ref seen))
            {
                owner[x] = label;
                return true;
            }
        }
        return false;
    }

    public static bool Compatible(int[] word, int stepA, int stepB, int width)
    {
        int alphabet = 0;
        foreach (int c in word)
            alphabet = Math.Max(alphabet, c + 1);
        UInt128[] domains = new UInt128[alphabet];
        Array.Fill(domains, All);
        UInt128[] arcs = new UInt128[Q];
        UInt128 mask = ((UInt128)1 << width) - 1;
        for (int start = 0; start < Q; start++)
            arcs[start] = Rotate(mask, start);
        return Visit(word, domains, arcs, 0, 0, stepA, stepB);
    }

    private static bool Visit(int[] word, UInt128[] domains, UInt128[] arcs,
                              int position, int anchor, int stepA, int stepB)
    {
        int label = word[position];
        UInt128 previous = domains[label];
        UInt128 refined = previous & arcs[anchor];
        if (refined == 0)
            return false;
        domains[label] = refined;
        bool supported = position + 1 == word.Length
            ? CanMatch(domains)
            : Visit(word, domains, arcs, position + 1, (anchor + stepA) % Q, stepA, stepB)
              || Visit(word, domains, arcs, position + 1, (anchor + stepB) % Q, stepA, stepB);
        domains[label] = previous;
        return supported;
    }
}
