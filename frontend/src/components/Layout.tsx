import { Outlet } from "react-router-dom";
import { ChatWidget } from "./ChatWidget";
import { Header } from "./Header";

export function Layout() {
  return (
    <>
      <Header />
      <main>
        <Outlet />
      </main>
      <footer className="footer">
        <div className="container">
          <span>&copy; Askzo &middot; Don't search. Just ask.</span>
          <span className="muted">Payments run in sandbox mode</span>
        </div>
      </footer>
      <ChatWidget />
    </>
  );
}
