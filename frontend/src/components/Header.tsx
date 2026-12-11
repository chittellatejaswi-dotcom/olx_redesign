import { Link, NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Header() {
  const { user, logout } = useAuth();
  return (
    <header className="topbar">
      <div className="container topbar-inner">
        <Link to="/" className="brand">
          <span className="brand-name">
            Ask<span>zo</span>
          </span>
          <em className="brand-tagline">Don't search. Just ask.</em>
        </Link>
        <nav className="nav" aria-label="Main">
          {user ? (
            <>
              <NavLink to="/my/ads">My Ads</NavLink>
              <NavLink to="/my/orders">My Orders</NavLink>
              <span className="user-chip">{user.full_name}</span>
              <button type="button" className="link-btn" onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <NavLink to="/login">Login</NavLink>
          )}
          <Link to="/ads/new" className="btn-sell">
            + SELL
          </Link>
        </nav>
      </div>
    </header>
  );
}
