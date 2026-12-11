import { useState, type FormEvent } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router-dom";
import { ApiError } from "../api/client";
import { adsApi, paymentsApi } from "../api/endpoints";
import type { PaymentMethod, PaymentRequest } from "../api/types";
import { Alert } from "../components/Alert";
import { useAuth } from "../context/AuthContext";
import { useAsync } from "../hooks/useAsync";
import { adImageUrl } from "../utils/adImage";
import { formatCardNumber, formatExpiry, formatPrice } from "../utils/format";

const EMPTY_FORM = { card_holder: "", card_number: "", expiry: "", cvv: "", upi_id: "" };

export function CheckoutPage() {
  const { id = "" } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const { data: ad, error: loadError, loading } = useAsync(() => adsApi.get(id), [id]);
  const [method, setMethod] = useState<PaymentMethod>("CARD");
  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (loading) return <p className="empty container">Loading…</p>;
  if (loadError || !ad) return <div className="container page"><Alert type="error">{loadError ?? "Ad not found"}</Alert></div>;

  const blocked =
    ad.seller_username === user?.username ? "You cannot buy your own ad." : ad.status !== "ACTIVE" ? "Sorry, this item has already been sold." : null;
  if (blocked) return <Navigate to={`/ads/${ad.id}`} replace state={{ flash: { type: "error", text: blocked } }} />;

  const set = (field: keyof typeof EMPTY_FORM, format: (v: string) => string = (v) => v) =>
    (e: React.ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, [field]: format(e.target.value) }));

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    const payload: PaymentRequest =
      method === "CARD" ? { method, ...form, upi_id: undefined } : { method, upi_id: form.upi_id };
    try {
      const payment = await paymentsApi.purchase(id, payload);
      navigate(`/payments/${payment.transaction_id}`, { replace: true });
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) {
        navigate(`/ads/${id}`, { replace: true, state: { flash: { type: "error", text: e.message } } });
        return;
      }
      setError(e instanceof ApiError ? e.message : "Payment failed. Please try again.");
    } finally {
      // Never keep card data in memory longer than needed.
      setForm((f) => ({ ...f, card_number: "", cvv: "" }));
      setSubmitting(false);
    }
  }

  return (
    <div className="container page">
      <div className="checkout-grid">
        <section className="card">
          <h1>Checkout</h1>
          {error && <Alert type="error">{error}</Alert>}
          <form className="form" onSubmit={onSubmit} autoComplete="off">
            <fieldset className="method-choice">
              <legend>Payment method</legend>
              <label className="radio">
                <input type="radio" name="method" checked={method === "CARD"} onChange={() => setMethod("CARD")} /> Credit / Debit card
              </label>
              <label className="radio">
                <input type="radio" name="method" checked={method === "UPI"} onChange={() => setMethod("UPI")} /> UPI
              </label>
            </fieldset>

            {method === "CARD" ? (
              <div className="pay-section">
                <label>
                  Name on card
                  <input value={form.card_holder} onChange={set("card_holder")} maxLength={60} autoComplete="cc-name" />
                </label>
                <label>
                  Card number
                  <input
                    value={form.card_number}
                    onChange={set("card_number", formatCardNumber)}
                    inputMode="numeric"
                    placeholder="4111 1111 1111 1111"
                    autoComplete="cc-number"
                  />
                </label>
                <div className="row">
                  <label>
                    Expiry (MM/YY)
                    <input value={form.expiry} onChange={set("expiry", formatExpiry)} placeholder="12/30" autoComplete="cc-exp" />
                  </label>
                  <label>
                    CVV
                    <input
                      type="password"
                      value={form.cvv}
                      onChange={set("cvv", (v) => v.replace(/\D/g, "").slice(0, 4))}
                      inputMode="numeric"
                      autoComplete="cc-csc"
                    />
                  </label>
                </div>
              </div>
            ) : (
              <div className="pay-section">
                <label>
                  UPI ID
                  <input value={form.upi_id} onChange={set("upi_id")} maxLength={100} placeholder="name@okbank" />
                </label>
              </div>
            )}

            <button type="submit" className="btn btn-primary btn-block" disabled={submitting}>
              {submitting ? "Processing…" : `Pay ${formatPrice(ad.price)}`}
            </button>
            <p className="muted small">
              Sandbox gateway &ndash; no real money moves. Card <strong>4111 1111 1111 1111</strong> (any future expiry, any CVV) succeeds,{" "}
              <strong>4000 0000 0000 0002</strong> is declined. Any valid UPI ID succeeds, <strong>fail@upi</strong> is declined.
            </p>
          </form>
        </section>

        <aside className="card order-summary">
          <h3>Order summary</h3>
          <div className="summary-item">
            <img src={adImageUrl(ad)} alt={ad.title} />
            <div>
              <Link to={`/ads/${ad.id}`}>{ad.title}</Link>
              <div className="muted small">
                Seller: {ad.seller_name}, {ad.city}
              </div>
            </div>
          </div>
          <div className="summary-total">
            <span>Total</span>
            <strong>{formatPrice(ad.price)}</strong>
          </div>
          <p className="muted small">Your card number and CVV are never stored.</p>
        </aside>
      </div>
    </div>
  );
}
