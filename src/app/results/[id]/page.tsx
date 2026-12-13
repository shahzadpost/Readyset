'use client';
import { useParams } from 'next/navigation';
import { Dashboard } from '@/components/Dashboard';

export default function Results() {
  const { id } = useParams<{ id: string }>();
  return <Dashboard attemptId={id} />;
}
