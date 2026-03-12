import React, { createContext, useContext, useState } from "react";
import { Link, NavLink, Outlet, useLocation } from "react-router-dom";

const DarkModeContext = createContext({ dark: false, toggle: () => {} });

export function useDarkMode() {
  return useContext(DarkModeContext);
}

const navItems = [
  { to: "/", label: "Overview" },
  { to: "/workflows", label: "Workflows" },
  { to: "/reports", label: "Reports" },
  { to: "/tax-rules", label: "Tax Rules" },
  { to: "/automation-logs", label: "Automation Logs" },
];

export function Layout() {
  const [dark, setDark] = useState(() => {
    if (typeof window !== "undefined") {
      return document.documentElement.classList.contains("dark");
    }
    return false;
  });

  const toggleDark = () => {
    setDark((d) => {
      const next = !d;
      document.documentElement.classList.toggle("dark", next);
      return next;
    });
  };

  return (
    <DarkModeContext.Provider value={{ dark, toggle: toggleDark }}>
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 transition-colors">
        {/* Top bar */}
        <header className="sticky top-0 z-40 border-b border-gray-200 dark:border-gray-800 bg-white/80 dark:bg-gray-900/80 backdrop-blur-sm">
          <div className="flex h-14 items-center justify-between px-4 lg:px-6">
            <Link to="/" className="flex items-center gap-2 font-semibold text-lg">
              <span className="rounded-lg bg-indigo-600 px-2 py-0.5 text-white text-sm">TaxFlow</span>
              <span className="hidden sm:inline">Operations</span>
            </Link>
            <nav className="flex items-center gap-2 lg:hidden">
              {navItems.map(({ to, label }) => (
                <Link
                  key={to}
                  to={to}
                  className="rounded-lg px-2 py-1 text-sm text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800"
                >
                  {label}
                </Link>
              ))}
            </nav>
          <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={toggleDark}
                className="rounded-lg p-2 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800 dark:text-gray-400 dark:hover:text-gray-200"
                aria-label="Toggle dark mode"
              >
                {dark ? "☀️" : "🌙"}
              </button>
            </div>
          </div>
        </header>

        <div className="flex">
          {/* Sidebar */}
          <aside className="hidden w-56 shrink-0 border-r border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 lg:block">
            <nav className="flex flex-col gap-0.5 p-3">
              {navItems.map(({ to, label }) => (
                <NavLink
                  key={to}
                  to={to}
                  className={({ isActive }) =>
                    `rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                      isActive
                        ? "bg-indigo-50 dark:bg-indigo-900/30 text-indigo-700 dark:text-indigo-300"
                        : "text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-gray-100"
                    }`
                  }
                >
                  {label}
                </NavLink>
              ))}
            </nav>
          </aside>

          {/* Main */}
          <main className="flex-1 overflow-auto p-4 lg:p-6">
            <Outlet />
          </main>
        </div>
      </div>
    </DarkModeContext.Provider>
  );
}
