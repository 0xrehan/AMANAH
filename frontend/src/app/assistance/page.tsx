'use client';

import { useCallback, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import AmanahNav from '@/components/amanah-nav';

const API_URL = process.env.NEXT_PUBLIC_API_URL;

type AssistanceRequest = {
  id: number;
  requester_username: string;
  title: string;
  description: string;
  category: string;
  location: string;
  status: string;
  created_at: string;
};

type HelpOffer = {
  id: number;
  volunteer_username: string;
  message: string;
  status: string;
};

const categories = [
  { value: 'education', label: 'Education' },
  { value: 'career', label: 'Career & Skills' },
  { value: 'community', label: 'Community Support' },
  { value: 'knowledge', label: 'Knowledge' },
  { value: 'other', label: 'Other' },
];

export default function AssistancePage() {
  const router = useRouter();

  const [requests, setRequests] = useState<AssistanceRequest[]>([]);
  const [username, setUsername] = useState('');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [showForm, setShowForm] = useState(false);
  const [activeOffer, setActiveOffer] = useState<number | null>(null);
  const [offerMessage, setOfferMessage] = useState('');
  const [offers, setOffers] = useState<Record<number, HelpOffer[]>>({});
  const [offerLoading, setOfferLoading] = useState<number | null>(null);

  const [form, setForm] = useState({
    title: '',
    description: '',
    category: 'community',
    location: '',
  });

  const token =
    typeof window !== 'undefined'
      ? sessionStorage.getItem('amanah_token')
      : null;

  const loadRequests = useCallback(async () => {
    try {
      const query =
        categoryFilter === 'all'
          ? ''
          : `?category=${encodeURIComponent(categoryFilter)}`;

      const response = await fetch(`${API_URL}/api/assistance/${query}`);
      if (!response.ok) throw new Error('Unable to load assistance requests.');

      const data = await response.json();
      setRequests(Array.isArray(data) ? data : data.results || []);
    } catch {
      setMessage('Unable to connect to the assistance community.');
    } finally {
      setLoading(false);
    }
  }, [categoryFilter]);

  useEffect(() => {
    void loadRequests();
  }, [loadRequests]);

  useEffect(() => {
    if (!token) return;

    fetch(`${API_URL}/api/accounts/me/`, {
      headers: { Authorization: `Token ${token}` },
    })
      .then((response) => (response.ok ? response.json() : null))
      .then((data) => {
        if (data?.username) setUsername(data.username);
      })
      .catch(() => {});
  }, [token]);

  async function createRequest(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!token) {
      router.push('/login');
      return;
    }

    setSubmitting(true);
    setMessage('');

    try {
      const response = await fetch(`${API_URL}/api/assistance/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Token ${token}`,
        },
        body: JSON.stringify(form),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            data.title?.[0] ||
            data.description?.[0] ||
            data.non_field_errors?.[0] ||
            'Could not create your request.'
        );
      }

      setForm({
        title: '',
        description: '',
        category: 'community',
        location: '',
      });
      setShowForm(false);
      setMessage('Your assistance request has been published.');
      await loadRequests();
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : 'Something went wrong.'
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function submitOffer(requestId: number) {
    if (!token) {
      router.push('/login');
      return;
    }

    if (!offerMessage.trim()) {
      setMessage('Please write a short message with your offer.');
      return;
    }

    setOfferLoading(requestId);
    setMessage('');

    try {
      const response = await fetch(
        `${API_URL}/api/assistance/${requestId}/offers/`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Token ${token}`,
          },
          body: JSON.stringify({ message: offerMessage.trim() }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            data.non_field_errors?.[0] ||
            data.message?.[0] ||
            'Could not submit your offer.'
        );
      }

      setOfferMessage('');
      setActiveOffer(null);
      setMessage('Your offer has been sent. JazakAllahu Khairan!');
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : 'Something went wrong.'
      );
    } finally {
      setOfferLoading(null);
    }
  }

  async function loadOffers(requestId: number) {
    if (!token) {
      router.push('/login');
      return;
    }

    setOfferLoading(requestId);

    try {
      const response = await fetch(
        `${API_URL}/api/assistance/${requestId}/offers/`,
        { headers: { Authorization: `Token ${token}` } }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to load offers.');
      }

      setOffers((current) => ({
        ...current,
        [requestId]: Array.isArray(data) ? data : data.results || [],
      }));
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : 'Unable to load offers.'
      );
    } finally {
      setOfferLoading(null);
    }
  }

  async function manageOffer(
    requestId: number,
    offerId: number,
    action: 'accept' | 'decline'
  ) {
    if (!token) return;

    setOfferLoading(requestId);

    try {
      const response = await fetch(
        `${API_URL}/api/assistance/${requestId}/offers/${offerId}/action/`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Token ${token}`,
          },
          body: JSON.stringify({ action }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to update this offer.');
      }

      await loadOffers(requestId);
      await loadRequests();
      setMessage(`Offer ${action}ed successfully.`);
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : 'Unable to update offer.'
      );
    } finally {
      setOfferLoading(null);
    }
  }

  return (
    <main className="min-h-screen bg-[#f5f7f2] text-[#163c30]">
      <AmanahNav />

      <section className="mx-auto max-w-6xl px-5 py-10 sm:px-6">
        <header className="mb-8 flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
          <div>
            <p className="font-semibold tracking-wider text-emerald-700">
              AMANAH COMMUNITY SUPPORT
            </p>
            <h1 className="mt-2 text-3xl font-bold text-emerald-950 sm:text-4xl">
              Help one another
            </h1>
            <p className="mt-3 max-w-2xl text-gray-600">
              Request assistance or share your skills to support someone in
              the Ummah. Every sincere act of help matters.
            </p>
          </div>

          <button
            onClick={() => {
              if (!token) {
                router.push('/login');
                return;
              }
              setShowForm((current) => !current);
            }}
            className="rounded-xl bg-emerald-800 px-6 py-3 font-semibold text-white transition hover:bg-emerald-900"
          >
            {showForm ? 'Close form' : '+ Request help'}
          </button>
        </header>

        {message && (
          <div
            role="status"
            className="mb-6 rounded-xl border border-emerald-100 bg-emerald-50 p-4 text-sm text-emerald-900"
          >
            {message}
          </div>
        )}

        {showForm && (
          <section className="mb-8 rounded-2xl border border-emerald-100 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-bold text-emerald-950">
              Create an assistance request
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Explain what support you need. Please do not share private
              information.
            </p>

            <form onSubmit={createRequest} className="mt-6 space-y-4">
              <div>
                <label className="mb-2 block text-sm font-semibold">
                  Request title
                </label>
                <input
                  required
                  maxLength={150}
                  value={form.title}
                  onChange={(event) =>
                    setForm({ ...form, title: event.target.value })
                  }
                  placeholder="What help do you need?"
                  className="w-full rounded-xl border border-gray-200 px-4 py-3 outline-none focus:border-emerald-700"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-semibold">
                  Description
                </label>
                <textarea
                  required
                  maxLength={3000}
                  rows={5}
                  value={form.description}
                  onChange={(event) =>
                    setForm({ ...form, description: event.target.value })
                  }
                  placeholder="Describe your request clearly..."
                  className="w-full rounded-xl border border-gray-200 px-4 py-3 outline-none focus:border-emerald-700"
                />
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="mb-2 block text-sm font-semibold">
                    Category
                  </label>
                  <select
                    value={form.category}
                    onChange={(event) =>
                      setForm({ ...form, category: event.target.value })
                    }
                    className="w-full rounded-xl border border-gray-200 bg-white px-4 py-3"
                  >
                    {categories.map((item) => (
                      <option key={item.value} value={item.value}>
                        {item.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-semibold">
                    Location (optional)
                  </label>
                  <input
                    maxLength={150}
                    value={form.location}
                    onChange={(event) =>
                      setForm({ ...form, location: event.target.value })
                    }
                    placeholder="City or online"
                    className="w-full rounded-xl border border-gray-200 px-4 py-3"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="rounded-xl bg-emerald-800 px-6 py-3 font-semibold text-white hover:bg-emerald-900 disabled:opacity-50"
              >
                {submitting ? 'Publishing...' : 'Publish request'}
              </button>
            </form>
          </section>
        )}

        <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-xl font-bold text-emerald-950">
            Community requests
          </h2>

          <select
            value={categoryFilter}
            onChange={(event) => setCategoryFilter(event.target.value)}
            className="rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm"
            aria-label="Filter requests by category"
          >
            <option value="all">All categories</option>
            {categories.map((item) => (
              <option key={item.value} value={item.value}>
                {item.label}
              </option>
            ))}
          </select>
        </div>

        {loading ? (
          <p className="py-12 text-center text-gray-500">
            Loading community requests...
          </p>
        ) : requests.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-emerald-200 bg-white p-12 text-center">
            <h3 className="text-lg font-bold text-emerald-950">
              No requests yet
            </h3>
            <p className="mt-2 text-sm text-gray-500">
              Be the first to ask for help or make a difference.
            </p>
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2">
            {requests.map((item) => (
              <article
                key={item.id}
                className="rounded-2xl border border-[#e5e9df] bg-white p-6 shadow-sm"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold capitalize text-emerald-800">
                    {item.category.replace('_', ' ')}
                  </span>
                  <span className="text-xs font-semibold capitalize text-gray-500">
                    {item.status.replace('_', ' ')}
                  </span>
                </div>

                <h3 className="mt-4 text-xl font-bold text-emerald-950">
                  {item.title}
                </h3>

                <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-gray-600">
                  {item.description}
                </p>

                <div className="mt-5 border-t border-gray-100 pt-4 text-xs text-gray-500">
                  <p>Posted by @{item.requester_username}</p>
                  {item.location && <p className="mt-1">Location: {item.location}</p>}
                  <p className="mt-1">
                    {new Date(item.created_at).toLocaleDateString()}
                  </p>
                </div>

                {item.status === 'open' &&
                  item.requester_username !== username && (
                    <div className="mt-5">
                      {activeOffer === item.id ? (
                        <div className="space-y-3">
                          <textarea
                            rows={3}
                            maxLength={1000}
                            value={offerMessage}
                            onChange={(event) =>
                              setOfferMessage(event.target.value)
                            }
                            placeholder="Explain how you can help..."
                            className="w-full rounded-xl border border-gray-200 p-3 text-sm outline-none focus:border-emerald-700"
                          />
                          <div className="flex gap-2">
                            <button
                              onClick={() => void submitOffer(item.id)}
                              disabled={offerLoading === item.id}
                              className="rounded-lg bg-emerald-800 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
                            >
                              {offerLoading === item.id ? 'Sending...' : 'Send offer'}
                            </button>
                            <button
                              onClick={() => setActiveOffer(null)}
                              className="rounded-lg border px-4 py-2 text-sm"
                            >
                              Cancel
                            </button>
                          </div>
                        </div>
                      ) : (
                        <button
                          onClick={() => {
                            if (!token) {
                              router.push('/login');
                              return;
                            }
                            setActiveOffer(item.id);
                          }}
                          className="w-full rounded-xl border border-emerald-800 py-3 text-sm font-semibold text-emerald-800 transition hover:bg-emerald-50"
                        >
                          Offer to help
                        </button>
                      )}
                    </div>
                  )}

                {item.requester_username === username && token && (
                  <div className="mt-5">
                    <button
                      onClick={() => void loadOffers(item.id)}
                      disabled={offerLoading === item.id}
                      className="text-sm font-semibold text-emerald-800 hover:underline disabled:opacity-50"
                    >
                      {offerLoading === item.id ? 'Loading...' : 'View volunteer offers'}
                    </button>

                    {offers[item.id] && (
                      <div className="mt-4 space-y-3">
                        {offers[item.id].length === 0 ? (
                          <p className="text-sm text-gray-500">
                            No offers received yet.
                          </p>
                        ) : (
                          offers[item.id].map((offer) => (
                            <div
                              key={offer.id}
                              className="rounded-xl bg-[#f5f7f2] p-4"
                            >
                              <p className="font-semibold text-emerald-950">
                                @{offer.volunteer_username}
                              </p>
                              <p className="mt-2 text-sm text-gray-600">
                                {offer.message}
                              </p>
                              <p className="mt-2 text-xs capitalize text-gray-500">
                                Status: {offer.status}
                              </p>

                              {offer.status === 'pending' && (
                                <div className="mt-3 flex gap-2">
                                  <button
                                    onClick={() =>
                                      void manageOffer(item.id, offer.id, 'accept')
                                    }
                                    disabled={offerLoading === item.id}
                                    className="rounded-lg bg-emerald-800 px-3 py-2 text-xs font-semibold text-white disabled:opacity-50"
                                  >
                                    Accept
                                  </button>
                                  <button
                                    onClick={() =>
                                      void manageOffer(item.id, offer.id, 'decline')
                                    }
                                    disabled={offerLoading === item.id}
                                    className="rounded-lg border border-gray-300 px-3 py-2 text-xs font-semibold text-gray-600 disabled:opacity-50"
                                  >
                                    Decline
                                  </button>
                                </div>
                              )}
                            </div>
                          ))
                        )}
                      </div>
                    )}
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
