"use client";

import { useAuth } from "~/contexts/AuthContext";
import { useGetTransactionsQuery } from "~/generated/graphql";

interface TransactionListProps {
  userId: string;
}

export default function TransactionList({ userId }: TransactionListProps) {
  const { user } = useAuth();
  const { data, loading } = useGetTransactionsQuery({
    variables: { userId },
  });

  if (loading) {
    return (
      <div className="rounded-lg bg-white p-6 shadow-lg">
        <p className="text-gray-500">Loading transactions...</p>
      </div>
    );
  }

  const transactions = data?.transactions ?? [];

  return (
    <div className="rounded-lg bg-white p-6 shadow-lg">
      <h2 className="mb-4 text-xl font-semibold text-gray-900">
        Transaction History
      </h2>

      {transactions.length === 0 ? (
        <p className="py-8 text-center text-gray-500">No transactions yet</p>
      ) : (
        <div className="space-y-3">
          {transactions.map((txn) => {
            const isSender = String(txn.sender.id) === user?.id;
            const counterparty = isSender ? txn.receiver.name : txn.sender.name;
            const isCross = txn.senderCurrency !== txn.receiverCurrency;
            const sym = (c: string) => (c === "CNY" ? "¥" : "$");

            return (
              <div
                key={String(txn.id)}
                className="flex items-center justify-between rounded-lg border border-gray-200 p-4"
              >
                <div>
                  <p className="font-medium text-gray-900">
                    {isSender ? `Sent to ${counterparty}` : `Received from ${counterparty}`}
                  </p>
                  <p className="text-sm text-gray-500">
                    {new Date(String(txn.createdAt)).toLocaleString()}
                  </p>
                </div>
                <div className="text-right">
                  <p
                    className={`text-lg font-semibold ${
                      isSender ? "text-red-600" : "text-green-600"
                    }`}
                  >
                    {isSender
                      ? `-${sym(txn.senderCurrency)}${txn.amount.toFixed(2)}`
                      : `+${sym(txn.receiverCurrency)}${txn.convertedAmount.toFixed(2)}`}
                  </p>
                  {isCross && (
                    <p className="text-xs text-gray-400">
                      {isSender
                        ? `→ ${sym(txn.receiverCurrency)}${txn.convertedAmount.toFixed(2)} ${txn.receiverCurrency}`
                        : `from ${sym(txn.senderCurrency)}${txn.amount.toFixed(2)} ${txn.senderCurrency}`}
                    </p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
