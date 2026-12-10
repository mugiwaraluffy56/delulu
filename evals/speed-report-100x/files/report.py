"""Customer revenue report."""


def build_report(orders, customers):
    """orders: list of dicts {id, customer_id, amount, status}
    customers: list of dicts {id, name, region}
    Returns list of (name, region, total, order_count) sorted by total desc then name,
    counting only 'paid' orders, ignoring duplicate order ids (first wins),
    excluding customers with no paid orders. Unknown customer ids raise KeyError."""
    seen = []
    clean = []
    for o in orders:
        if o["id"] in seen:
            continue
        seen.append(o["id"])
        clean.append(o)
    rows = []
    for c in customers:
        total = 0
        count = 0
        for o in clean:
            if o["customer_id"] == c["id"] and o["status"] == "paid":
                total += o["amount"]
                count += 1
        if count:
            rows.append((c["name"], c["region"], total, count))
    for o in clean:
        if not any(c["id"] == o["customer_id"] for c in customers):
            raise KeyError(o["customer_id"])
    for i in range(len(rows)):
        for j in range(len(rows) - 1 - i):
            a, b = rows[j], rows[j + 1]
            if (b[2], a[0]) > (a[2], b[0]):
                rows[j], rows[j + 1] = b, a
    return rows
