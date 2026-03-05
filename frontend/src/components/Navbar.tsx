"use client";

import Link from "next/link";
import { useEffect } from "react";
import { useAuth } from "@/hooks/useAuth";
import { Gamepad2 } from "lucide-react";

export default function Navbar() {
  const { user, loading, loadUser, logout } = useAuth();

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  return (
    <nav className="border-b border-dark-500 bg-dark-800">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <Link href="/" className="flex items-center gap-2 text-xl font-bold text-white">
          <Gamepad2 className="h-6 w-6 text-brand-400" />
          GameSensei
        </Link>

        <div className="flex items-center gap-6">
          <Link href="/pricing" className="text-dark-100 transition hover:text-white">
            Pricing
          </Link>

          {!loading && (
            <>
              {user ? (
                <>
                  <Link href="/dashboard" className="text-dark-100 transition hover:text-white">
                    Dashboard
                  </Link>
                  <Link href="/upload" className="text-dark-100 transition hover:text-white">
                    Upload
                  </Link>
                  <button
                    onClick={logout}
                    className="text-dark-200 transition hover:text-white"
                  >
                    Logout
                  </button>
                  <span className="rounded-full bg-dark-600 px-3 py-1 text-sm text-dark-100">
                    {user.username}
                    {user.is_pro && (
                      <span className="ml-1 text-brand-400">PRO</span>
                    )}
                  </span>
                </>
              ) : (
                <>
                  <Link href="/login" className="text-dark-100 transition hover:text-white">
                    Log In
                  </Link>
                  <Link
                    href="/register"
                    className="rounded-lg bg-brand-600 px-4 py-2 font-semibold text-white transition hover:bg-brand-700"
                  >
                    Sign Up
                  </Link>
                </>
              )}
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
