"""Experimental console board: live CeX used prices, one chart.

Public search only. Soft-fails to an empty series if CeX blocks the request.
"""
from __future__ import annotations

from django.shortcuts import render

from apps.games.clients.cex import search_cex_products

# Short public sample so the page stays fast. Swap titles without touching the chart.
SAMPLE = (
    ("God of War", "ps4"),
    ("God of War Ragnarök", "ps5"),
    ("Forza Horizon 5", "xbox"),
    ("Mario Kart 8 Deluxe", "switch"),
)


def console_lab(request):
    rows = []
    for title, platform in SAMPLE:
        try:
            payload = search_cex_products(title, platform=platform, limit=5)
        except Exception:
            payload = {"results": [], "blocked": True, "search_url": "https://uk.webuy.com/"}
        offers = payload.get("results") or []
        prices = [float(o["price"]) for o in offers if o.get("price") is not None]
        cheapest = min(prices) if prices else None
        rows.append(
            {
                "title": title,
                "platform": platform,
                "cheapest": cheapest,
                "count": len(offers),
                "blocked": bool(payload.get("blocked")),
                "search_url": payload.get("search_url") or "",
                "offers": offers[:5],
            }
        )
    labels = [f"{r['title']} ({r['platform'].upper()})" for r in rows]
    series = [r["cheapest"] if r["cheapest"] is not None else None for r in rows]
    return render(
        request,
        "games/console_lab.html",
        {
            "rows": rows,
            "chart_labels": labels,
            "chart_prices": series,
            "wide_layout": True,
        },
    )
