'use client';
import { useParams, useRouter } from 'next/navigation';
import { useEffect } from 'react';
import { useApp } from '@/components/AppProvider';
import { Dashboard } from '@/components/Dashboard';
import { DOMAINS } from '@/lib/config';

/** One test area's dashboard (results, skill map, start a test) inside the year course. */
export default function LearnDomain() {
  const { domain: id } = useParams<{ domain: string }>();
  const { domain, setDomain } = useApp();
  const router = useRouter();
  const d = DOMAINS.find((x) => x.id === id && x.ready);
  useEffect(() => {
    if (!d) router.replace('/learn');
    else if (d.id !== domain) setDomain(d.id);
  }, [d, domain, setDomain, router]);
  if (!d || d.id !== domain) return null;
  return <Dashboard />;
}
