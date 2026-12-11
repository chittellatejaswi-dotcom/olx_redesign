import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { RequireAuth } from "./components/RequireAuth";
import { AuthProvider } from "./context/AuthContext";
import { AdDetailPage } from "./pages/AdDetailPage";
import { CheckoutPage } from "./pages/CheckoutPage";
import { HomePage } from "./pages/HomePage";
import { LoginPage } from "./pages/LoginPage";
import { MyAdsPage } from "./pages/MyAdsPage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { OrdersPage } from "./pages/OrdersPage";
import { PostAdPage } from "./pages/PostAdPage";
import { ReceiptPage } from "./pages/ReceiptPage";

export function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<HomePage />} />
            <Route path="login" element={<LoginPage />} />
            <Route path="ads/:id" element={<AdDetailPage />} />
            <Route element={<RequireAuth />}>
              <Route path="ads/new" element={<PostAdPage />} />
              <Route path="my/ads" element={<MyAdsPage />} />
              <Route path="my/orders" element={<OrdersPage />} />
              <Route path="checkout/:id" element={<CheckoutPage />} />
              <Route path="payments/:transactionId" element={<ReceiptPage />} />
            </Route>
            <Route path="*" element={<NotFoundPage />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
