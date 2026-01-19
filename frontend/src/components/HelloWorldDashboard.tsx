'use client';

import { useState } from 'react';
import { useQuery, useMutation } from '@apollo/client';
import Link from 'next/link';
import { GET_LATEST_MESSAGES, CREATE_MESSAGE, DELETE_MESSAGE } from '~/graphql/queries';
import type { 
  GetLatestMessagesQuery, 
  CreateMessageMutation,
  DeleteMessageMutation
} from '~/generated/graphql';

export default function HelloWorldDashboard() {
  const [isCreating, setIsCreating] = useState(false);
  const [authorNames, setAuthorNames] = useState('');
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const { data: messagesData, loading: messagesLoading, refetch: refetchMessages } = useQuery<GetLatestMessagesQuery>(GET_LATEST_MESSAGES, {
    variables: { limit: 10 }
  });

  const [createMessage] = useMutation<CreateMessageMutation>(CREATE_MESSAGE);
  const [deleteMessage] = useMutation<DeleteMessageMutation>(DELETE_MESSAGE);

  const handleCreateMessage = async () => {
    setIsCreating(true);
    setMessage(null);

    try {
      const authorsArray = authorNames
        .split(',')
        .map(name => name.trim())
        .filter(name => name.length > 0);
      const result = await createMessage({
        variables: { authors: authorsArray.length > 0 ? authorsArray : undefined }
      });
      if (result.data?.createMessage) {
        setMessage({ 
          type: 'success', 
          text: 'Message created successfully!' 
        });
        refetchMessages();
      }
    } catch (error) {
      setMessage({ 
        type: 'error', 
        text: error instanceof Error ? error.message : 'Failed to create message' 
      });
    } finally {
      setIsCreating(false);
    }
  };

  const handleDeleteMessage = async (id: string) => {
    try {
      await deleteMessage({ variables: { id } });
      setMessage({ type: 'success', text: 'Message deleted successfully!' });
      refetchMessages();
    } catch (error) {
      setMessage({
        type: 'error',
        text: error instanceof Error ? error.message : 'Failed to delete message'
      });
    }
  };

  if (messagesLoading) {
    return <div className="flex justify-center items-center min-h-screen">Loading...</div>;
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Brex Interview Playground</h1>
          <p className="text-gray-600">Let's start hacking!</p>
        </div>

        {/* Create Message Card */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Create Message</h2>
          <div className="flex gap-3">
            <input
              type="text"
              value={authorNames}
              onChange={(e) => setAuthorNames(e.target.value)}
              placeholder="Author names (comma-separated, optional)"
              className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <button
              onClick={handleCreateMessage}
              disabled={isCreating}
              className="bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              {isCreating ? 'Creating...' : 'Create Message'}
            </button>
          </div>
        </div>

        {/* Message Display */}
        {message && (
          <div className={`mb-6 p-4 rounded-md ${
            message.type === 'success' 
              ? 'bg-green-100 border border-green-400 text-green-700' 
              : 'bg-red-100 border border-red-400 text-red-700'
          }`}>
            {message.text}
          </div>
        )}

        {/* Messages List */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Recent Messages</h3>
            <Link
              href="/messages"
              className="text-blue-600 hover:text-blue-800 hover:underline text-sm"
            >
              View all messages
            </Link>
          </div>
          
          {!messagesData?.latestMessages?.length ? (
            <p className="text-gray-500 text-center py-8">No messages yet</p>
          ) : (
            <div className="space-y-3">
              {messagesData.latestMessages.map((msg) => msg && (
                <div key={msg.id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{msg.content}</p>
                    <p className="text-sm text-gray-600">
                      by{' '}
                      {msg.authors.map((author, index) => (
                        <span key={author.id}>
                          {index > 0 && ', '}
                          <Link
                            href={`/messages?author=${encodeURIComponent(author.name)}`}
                            className="text-blue-600 hover:text-blue-800 hover:underline"
                          >
                            {author.name}
                          </Link>
                          {author.age !== null && author.age !== undefined && (
                            <span className="text-gray-400 ml-1">({author.age})</span>
                          )}
                        </span>
                      ))}
                    </p>
                    <p className="text-sm text-gray-500">
                      {msg.createdAt && new Date(msg.createdAt).toLocaleDateString()}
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