"use client";

import { useAuth } from "~/contexts/AuthContext";
import Dashboard from "~/components/Dashboard";
import LoginForm from "~/components/LoginForm";

export default function HomePage() {
  const { user } = useAuth();
  return user ? <Dashboard /> : <LoginForm />;
}
