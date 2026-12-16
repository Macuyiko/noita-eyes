using System;
using System.Collections.Generic;
using System.Numerics;

public sealed class RankedSearch
{
    private struct Frontier
    {
        public int Panel, Tick, Pivot;
        public ulong Positions;
    }

    public sealed class Outcome
    {
        public string Status { get; set; }
        public long Nodes { get; set; }
        public int[] Chart { get; set; }
    }

    private readonly int[][] panels;
    private readonly int[] left, right;
    private readonly int[,] allowed = new int[83, 14];
    private readonly long limit;
    private long nodes;
    private int[] chart;

    private RankedSearch(int[][] panels, string mode, long limit)
    {
        this.panels = panels;
        this.limit = limit;
        var ranks = new List<(int, int)>();
        for (int i = 0; i < 14; i++)
            for (int j = i + 1; j < 14; j++)
                ranks.Add((i, j));
        if (mode == "colex")
            ranks.Sort((x, y) => x.Item2 == y.Item2 ? x.Item1.CompareTo(y.Item1) : x.Item2.CompareTo(y.Item2));
        left = new int[91];
        right = new int[91];
        for (int rank = 0; rank < ranks.Count; rank++)
            (left[rank], right[rank]) = ranks[rank];
        for (int label = 0; label < 83; label++)
            for (int card = 0; card < 14; card++)
                for (int offset = 0; offset <= 8; offset++)
                    if (card != left[label + offset] && card != right[label + offset])
                        allowed[label, card] |= 1 << offset;
    }

    public static Outcome Search(int[][] panels, int[] deck, string mode, long limit)
    {
        var work = new RankedSearch(panels, mode, limit);
        Span<Frontier> incoming = stackalloc Frontier[panels.Length];
        ulong positions = 0;
        for (int p = 0; p < deck.Length; p++)
            positions |= (ulong)p << (deck[p] * 4);
        for (int i = 0; i < panels.Length; i++)
            incoming[i] = new Frontier { Panel = i, Tick = 0, Positions = positions, Pivot = deck[0] };
        Span<byte> lower = stackalloc byte[83];
        lower.Clear();
        Span<byte> upper = stackalloc byte[83];
        upper.Fill(8);
        return new Outcome {
            Status = work.Visit(incoming, lower, upper),
            Nodes = work.nodes,
            Chart = work.chart,
        };
    }

    private string Visit(ReadOnlySpan<Frontier> incoming, ReadOnlySpan<byte> lower, ReadOnlySpan<byte> upper)
    {
        if (nodes == limit)
            return "capped";
        nodes++;
        Span<Frontier> frontier = stackalloc Frontier[incoming.Length];
        int alive = 0;
        Span<int> labels = stackalloc int[incoming.Length];
        Span<int> masks = stackalloc int[incoming.Length];
        int pending = 0;
        foreach (Frontier start in incoming)
        {
            Frontier cursor = start;
            var row = panels[start.Panel];
            for (; cursor.Tick < row.Length; cursor.Tick++)
            {
                int label = row[cursor.Tick];
                int lo = lower[label], hi = upper[label];
                int possible = allowed[label, cursor.Pivot] & (((1 << (hi - lo + 1)) - 1) << lo);
                if (possible == 0)
                    return "excluded";
                if (lo != hi)
                {
                    int i = 0;
                    while (i < pending && labels[i] != label)
                        i++;
                    if (i == pending)
                    {
                        labels[pending] = label;
                        masks[pending++] = possible;
                    }
                    else if ((masks[i] &= possible) == 0)
                        return "excluded";
                    break;
                }
                int a = left[label + lo] * 4, b = right[label + lo] * 4;
                int pa = (int)((cursor.Positions >> a) & 15), pb = (int)((cursor.Positions >> b) & 15);
                if (pa > pb)
                {
                    (pa, pb) = (pb, pa);
                    (a, b) = (b, a);
                }
                int pivot = cursor.Pivot * 4;
                ulong mask = (15UL << a) | (15UL << b) | (15UL << pivot);
                cursor.Positions = (cursor.Positions & ~mask) | ((ulong)pa << b) | ((ulong)pb << pivot);
                cursor.Pivot = a / 4;
            }
            if (cursor.Tick < row.Length)
                frontier[alive++] = cursor;
        }
        if (pending == 0)
        {
            chart = new int[83];
            for (int i = 0; i < 83; i++)
                chart[i] = i + lower[i];
            return "fit";
        }

        int best = 0;
        for (int i = 1; i < pending; i++)
            if (BitOperations.PopCount((uint)masks[i]) < BitOperations.PopCount((uint)masks[best]))
                best = i;
        int chosen = labels[best];
        Span<byte> lowChild = stackalloc byte[83];
        Span<byte> highChild = stackalloc byte[83];
        for (int offset = 8; offset >= 0; offset--)
        {
            if ((masks[best] & (1 << offset)) == 0)
                continue;
            lower.CopyTo(lowChild);
            upper.CopyTo(highChild);
            for (int j = chosen; j < 83 && lowChild[j] < offset; j++)
                lowChild[j] = (byte)offset;
            for (int j = chosen; j >= 0 && highChild[j] > offset; j--)
                highChild[j] = (byte)offset;
            string test = Visit(frontier[..alive], lowChild, highChild);
            if (test != "excluded")
                return test;
        }
        return "excluded";
    }
}
