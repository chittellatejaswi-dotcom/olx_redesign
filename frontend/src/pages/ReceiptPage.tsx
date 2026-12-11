import { Link, useParams } from "react-router-dom";
import { paymentsApi } from "../api/endpoints";
import { Alert } from "../components/Alert";
import { useAsync } from "../hooks/useAsync";
import { formatDateTime, formatPrice } from "../utils/format";

export function ReceiptPage() {
  const { transactionId = "" } = useParams();
  const { data: payment, error, loading } = useAsync(() => paymentsApi.get(transactionId), [transactionId]);

  if (loading) return <p className="empty container">Loading…</p>;
  if (error || !payment) return <div className="container page"><Alert type="error">{error ?? "Payment not found"}</Alert></div>;

  const success = payment.status === "SUCCESS";
  return (
    <div className="container page narrow">
      <section className="card receipt">
        <div className={`receipt-icon ${success ? "ok" : "fail"}`}>{success ? "✓" : "✕"}</div>
        <h1>{success ? "Payment successful" : "Payment failed"}</h1>
        {!success && payment.failure_reason && <Alert type="error">{payment.failure_reason}</Alert>}
        <dl className="receipt-list">
          <dt>Item</dt>
          <dd><Link to={`/ads/${payment.ad_id}`}>{payment.ad_title}</Link></dd>
          <dt>Amount</dt>
          <dd>{formatPrice(payment.amount)}</dd>
          <dt>Paid with</dt>
          <dd>{payment.masked_instrument}</dd>
          <dt>Transaction ID</dt>
          <dd>{payment.transaction_id}</dd>
          <dt>Date</dt>
          <dd>{formatDateTime(payment.created_at)}</dd>
        </dl>
        <div className="receipt-actions">
          {success ? (
            <Link to="/my/orders" className="btn btn-primary">View my orders</Link>
          ) : (
            <Link to={`/checkout/${payment.ad_id}`} className="btn btn-primary">Try again</Link>
          )}
          <Link to="/" className="btn btn-secondary">Continue browsing</Link>
        </div>
      </section>
    </div>
  );
}
