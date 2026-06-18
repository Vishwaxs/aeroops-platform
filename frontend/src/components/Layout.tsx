import type { ReactNode } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login", { replace: true });
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">✈ AeroOps</div>
        <nav className="nav">
          <NavLink to="/" end>
            Dashboard
          </NavLink>
          <NavLink to="/flights">Flights</NavLink>
        </nav>
        <div className="user-area">
          {user ? (
            <>
              <span className="user-chip">
                {user.full_name} · <strong>{user.role}</strong>
              </span>
              <button className="btn btn--ghost" onClick={handleLogout}>
                Sign out
              </button>
            </>
          ) : null}
        </div>
      </header>
      <main className="content">{children}</main>
    </div>
  );
}
