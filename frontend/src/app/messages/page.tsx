'use client';

import { useState, useEffect } from 'react';
import { useQuery, useMutation } from '@apollo/client';
import { useSearchParams } from 'next/navigation';
import { GET_MESSAGES, DELETE_MESSAGE } from '~/graphql/queries';
import Link from 'next/link';
import type { GetMessagesQuery, DeleteMessageMutation } from '~/generated/graphql';

export default function MessagesPage() {
  const searchParams = useSearchParams();
  const authorParam = searchParams.get('author');
  
  const [authorFilter, setAuthorFilter] = useState(authorParam || '');
  const [appliedFilter, setAppliedFilter] = useState<string | undefined>(authorParam || undefined);
  
  // Update filter when URL param changes
  useEffect(() => {
    if (authorParam) {
      setAuthorFilter(authorParam);
      setAppliedFilter(authorParam);
    }
  }, [authorParam]);
  const [notification, setNotification] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const { data, loading, refetch } = useQuery<GetMessagesQuery>(GET_MESSAGES, {
    variables: { author: appliedFilter || undefined }
  });

  const [deleteMessage] = useMutation<DeleteMessageMutation>(DELETE_MESSAGE);

  const handleFilter = () => {
    setAppliedFilter(authorFilter.trim() || undefined);
  };

  const handleClearFilter = () => {
    setAuthorFilter('');
    setAppliedFilter(undefined);
  };

  const handleDeleteMessage = async (id: string) => {
    try {
      await deleteMessage({ variables: { id } });
      setNotification({ type: 'success', text: 'Message deleted successfully!' });
      refetch();
    } catch (error) {
      setNotification({
        type: 'error',
        text: error instanceof Error ? error.message : 'Failed to delete message'
      });
    }
  };

  if (loading) {
    return <div className="flex justify-center items-center min-h-screen">Loading...</div>;
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">All Messages</h1>
            <p className="text-gray-600">Browse and filter messages by author</p>
          </div>
          <Link
            href="/"
            className="text-blue-600 hover:text-blue-800 hover:underline"
          >
            Back to Dashboard
          </Link>
        </div>

        {/* Filter Card */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Filter by Author</h2>
          <div className="flex gap-3">
            <input
              type="text"
              value={authorFilter}
              onChange={(e) => setAuthorFilter(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleFilter()}
              placeholder="Enter author name..."
              className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <button
              onClick={handleFilter}
              className="bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition-colors"
            >
              Filter
            </button>
            {appliedFilter && (
              <button
                onClick={handleClearFilter}
                className="bg-gray-200 text-gray-700 py-2 px-4 rounded-md hover:bg-gray-300 transition-colors"
              >
                Clear
              </button>
            )}
          </div>
          {appliedFilter && (
            <p className="mt-3 text-sm text-gray-600">
              Showing messages by: <span className="font-semibold">{appliedFilter}</span>
            </p>
          )}
        </div>

        {/* Notification */}
        {notification && (
          <div className={`mb-6 p-4 rounded-md ${
            notification.type === 'success'
              ? 'bg-green-100 border border-green-400 text-green-700'
              : 'bg-red-100 border border-red-400 text-red-700'
          }`}>
            {notification.text}
          </div>
        )}

        {/* Messages List */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">
              Messages {data?.messages?.length ? `(${data.messages.length})` : ''}
            </h3>
          </div>

          {!data?.messages?.length ? (
            <p className="text-gray-500 text-center py-8">
              {appliedFilter ? `No messages found by "${appliedFilter}"` : 'No messages yet'}
            </p>
          ) : (
            <div className="space-y-3">
              {data.messages.map((msg) => msg && (
                <div key={msg.id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{msg.content}</p>
                    <p className="text-sm text-gray-600">by {msg.author}</p>
                    <p className="text-sm text-gray-500">
                      {msg.createdAt && new Date(msg.createdAt).toLocaleString()}
                    </p>
                  </div>
                  <button
                    onClick={() => handleDeleteMessage(msg.id)}
                    className="ml-4 text-red-600 hover:text-red-800 hover:bg-red-50 p-2 rounded-md transition-colors"
                    title="Delete message"
                  >
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                      <path fillRule="evenodd" d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z" clipRule="evenodd" />
                    </svg>
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
