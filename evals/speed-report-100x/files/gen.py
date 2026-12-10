import random


def make(n_customers=2000, n_orders=20000, seed=7):
    r = random.Random(seed)
    customers = [{"id": i, "name": f"cust{i:05d}", "region": r.choice("NSEW")} for i in range(n_customers)]
    orders = []
    for k in range(n_orders):
        oid = k if r.random() > 0.05 else r.randrange(max(k, 1))
        orders.append({"id": oid, "customer_id": r.randrange(n_customers),
                       "amount": r.randrange(1, 500), "status": r.choice(["paid", "paid", "refunded", "pending"])})
    return orders, customers
