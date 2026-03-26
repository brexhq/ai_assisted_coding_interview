"use client";

import { useGetUserQuery } from "~/generated/graphql";

interface BalanceCardProps {
  userId: string;
}

export default function BalanceCard({ userId }: BalanceCardProps) {
  const { data, loading } = useGetUserQuery({
    variables: { id: userId },
  });

  if (loading) {
    return (
      <div className="rounded-lg bg-white p-6 shadow-lg">
        <p className="text-gray-500">Loading balance...</p>
      </div>
    );
  }

  const user = data?.user;
  if (!user) return null;

  return (
    <div className="rounded-lg bg-gradient-to-r from-blue-600 to-blue-700 p-6 text-white shadow-lg">
      <p className="text-sm font-medium text-blue-100">Available Balance</p>
      <p className="mt-1 text-3xl font-bold">
        {user.currency === "CNY" ? "¥" : "$"}
        {user.balance.toFixed(2)}{" "}
        <span className="text-lg font-normal text-blue-200">{user.currency}</span>
      </p>
      <p className="mt-2 text-sm text-blue-200">{user.email}</p>
    </div>
  );
}
