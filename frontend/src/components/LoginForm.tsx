"use client";

import { useAuth } from "~/contexts/AuthContext";
import { useGetUsersQuery } from "~/generated/graphql";

export default function LoginForm() {
  const { login } = useAuth();
  const { data, loading } = useGetUsersQuery();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        Loading...
      </div>
    );
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50 p-6">
      <div className="w-full max-w-md">
        <h1 className="mb-2 text-center text-3xl font-bold text-gray-900">
          PayPeer
        </h1>
        <p className="mb-8 text-center text-gray-600">
          Select a user to log in
        </p>

        <div className="space-y-3">
          {data?.users.map((user) => (
            <button
              key={String(user.id)}
              onClick={() =>
                login({
                  id: String(user.id),
                  name: user.name,
                  email: user.email,
                  currency: user.currency,
                })
              }
              className="w-full rounded-lg border border-gray-200 bg-white p-4 text-left shadow-sm transition-all hover:border-blue-400 hover:shadow-md"
            >
              <p className="font-semibold text-gray-900">{user.name}</p>
              <p className="text-sm text-gray-500">{user.email}</p>
              <p className="mt-1 text-sm font-medium text-green-600">
                Balance: {user.currency === "CNY" ? "¥" : "$"}
                {user.balance.toFixed(2)} {user.currency}
              </p>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
