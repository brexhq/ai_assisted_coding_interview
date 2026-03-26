"use client";

import { useCallback, useState } from "react";
import { useAuth } from "~/contexts/AuthContext";
import BalanceCard from "./BalanceCard";
import SendMoneyForm from "./SendMoneyForm";
import TransactionList from "./TransactionList";

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [refreshKey, setRefreshKey] = useState(0);

  const handleTransactionSuccess = useCallback(() => {
    setRefreshKey((k) => k + 1);
  }, []);

  if (!user) return null;

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="mx-auto max-w-4xl">
        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">PayPeer</h1>
            <p className="text-gray-600">Welcome, {user.name}</p>
          </div>
          <button
            onClick={logout}
            className="rounded-md border border-gray-300 bg-white px-4 py-2 text-gray-700 transition-colors hover:bg-gray-50"
          >
            Log out
          </button>
        </div>

        <div className="mb-6" key={`balance-${refreshKey}`}>
          <BalanceCard userId={user.id} />
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          <SendMoneyForm onSuccess={handleTransactionSuccess} />
          <div key={`txns-${refreshKey}`}>
            <TransactionList userId={user.id} />
          </div>
        </div>
      </div>
    </div>
  );
}
