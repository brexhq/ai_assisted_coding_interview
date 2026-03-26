"use client";

import { useState } from "react";
import { useAuth } from "~/contexts/AuthContext";
import {
  useGetExchangeRateQuery,
  useGetUsersQuery,
  useSendMoneyMutation,
} from "~/generated/graphql";

interface SendMoneyFormProps {
  onSuccess: () => void;
}

export default function SendMoneyForm({ onSuccess }: SendMoneyFormProps) {
  const { user } = useAuth();
  const [receiverId, setReceiverId] = useState("");
  const [amount, setAmount] = useState("");
  const [feedback, setFeedback] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);

  const { data: usersData } = useGetUsersQuery();
  const [sendMoney, { loading: sending }] = useSendMoneyMutation();

  const otherUsers =
    usersData?.users.filter((u) => String(u.id) !== user?.id) ?? [];

  const selectedRecipient = otherUsers.find(
    (u) => String(u.id) === receiverId,
  );
  const isCrossCurrency =
    selectedRecipient && user && selectedRecipient.currency !== user.currency;
  const currencySymbol = user?.currency === "CNY" ? "¥" : "$";

  const { data: rateData } = useGetExchangeRateQuery({
    variables: {
      fromCurrency: user?.currency ?? "",
      toCurrency: selectedRecipient?.currency ?? "",
    },
    skip: !isCrossCurrency,
  });
  const exchangeRate = rateData?.exchangeRate.rate;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setFeedback(null);

    if (!user || !receiverId || !amount) return;

    const numAmount = parseFloat(amount);
    if (isNaN(numAmount) || numAmount <= 0) {
      setFeedback({ type: "error", text: "Please enter a valid amount" });
      return;
    }

    try {
      const result = await sendMoney({
        variables: {
          senderId: user.id,
          receiverId,
          amount: numAmount,
        },
      });

      const response = result.data?.sendMoney;
      if (response?.success) {
        setFeedback({ type: "success", text: response.message });
        setAmount("");
        setReceiverId("");
        onSuccess();
      } else {
        setFeedback({
          type: "error",
          text: response?.message ?? "Transfer failed",
        });
      }
    } catch (error) {
      setFeedback({
        type: "error",
        text: error instanceof Error ? error.message : "Transfer failed",
      });
    }
  };

  return (
    <div className="rounded-lg bg-white p-6 shadow-lg">
      <h2 className="mb-4 text-xl font-semibold text-gray-900">Send Money</h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label
            htmlFor="recipient"
            className="mb-1 block text-sm font-medium text-gray-700"
          >
            Recipient
          </label>
          <select
            id="recipient"
            value={receiverId}
            onChange={(e) => setReceiverId(e.target.value)}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="">Select recipient</option>
            {otherUsers.map((u) => (
              <option key={String(u.id)} value={String(u.id)}>
                {u.name} ({u.currency})
              </option>
            ))}
          </select>
        </div>

        <div>
          <label
            htmlFor="amount"
            className="mb-1 block text-sm font-medium text-gray-700"
          >
            Amount ({currencySymbol} {user?.currency})
          </label>
          <input
            id="amount"
            type="number"
            step="0.01"
            min="0.01"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            placeholder="0.00"
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </div>

        {isCrossCurrency && amount && parseFloat(amount) > 0 && exchangeRate && (
          <p className="text-sm text-gray-600">
            {currencySymbol}
            {parseFloat(amount).toFixed(2)} {user?.currency} ={" "}
            {selectedRecipient.currency === "CNY" ? "¥" : "$"}
            {(parseFloat(amount) * exchangeRate).toFixed(2)}{" "}
            {selectedRecipient.currency}
          </p>
        )}

        <button
          type="submit"
          disabled={sending || !receiverId || !amount}
          className="w-full rounded-md bg-blue-600 py-2 text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-gray-400"
        >
          {sending ? "Sending..." : "Send Money"}
        </button>
      </form>

      {feedback && (
        <div
          className={`mt-4 rounded-md border p-3 ${
            feedback.type === "success"
              ? "border-green-400 bg-green-100 text-green-700"
              : "border-red-400 bg-red-100 text-red-700"
          }`}
        >
          {feedback.text}
        </div>
      )}
    </div>
  );
}
