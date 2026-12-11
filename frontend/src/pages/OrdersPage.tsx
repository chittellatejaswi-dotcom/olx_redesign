import { Link } from "react-router-dom";
import { paymentsApi } from "../api/endpoints";
import type { Payment } from "../api/types";
import { Alert } from "../components/Alert";
import { useAsync } from "../hooks/useAsync";
import { formatDateTime, formatPrice } from "../utils/format";

function OrderTable({ title, orders, counterparty }: { title: string; orders: Payment[]; counterparty: "buyer" | "seller" }) {
  return (
    <section className="card">
      <h3>{title}</h3>
      {orders.length === 0 ? (
        <p className="empty">Nothing here yet.</p>
      ) : (
        <table className="table">
          <thead>
            <tr>
              <th>Item</th>
              <th>{counterparty === "buyer" ? "Buyer" : "Seller"}</th>
              <th>Amount</th>
              <th>Date</th>
              <th>Receipt</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.transaction_id}>
                <td><Link to={`/ads/${o.ad_id}`}>{o.ad_title}</Link></td>
                <td>{counterparty === "buyer" ? o.buyer_username : o.seller_username}</td>
                <td>{formatPrice(o.amount)}</td>
                <td>{formatDateTime(o.created_at)}</td>
                <td><Link to={`/payments/${o.transaction_id}`}>{o.transaction_id}</Link></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}

export function OrdersPage() {
  const { data, error, loading } = useAsync(paymentsApi.orders, []);
  return (
    <div className="container page">
      <h1>My Orders</h1>
      {error && <Alert type="error">{error}</Alert>}
      {loading && <p className="empty">Loading…</p>}
      {data && (
        <div className="stack">
          <OrderTable title="Purchases" orders={data.purchases} counterparty="seller" />
          <OrderTable title="Sales" orders={data.sales} counterparty="buyer" />
        </div>
      )}
    </div>
  );
}
