// AI feedback on a finished practice test (Numeracy, Language conventions, Reading).
//
// Off until ANTHROPIC_API_KEY is set in Vercel. The browser sends an anonymous summary built by
// buildSummary (no name, no ids, no dates); it is checked again here before anything goes to Anthropic.
//   ANTHROPIC_API_KEY    required to switch it on
//   RESULTS_AI_MODEL     optional, default claude-opus-5-5
//   AI_DEMO=on           also allow it in demo mode (no parent login); otherwise a signed-in parent is required
import Anthropic from '@anthropic-ai/sdk';
import { NextResponse } from 'next/server';
import { aiAccess } from '@/lib/aiAccess';
import { RESULTS_AI_ON } from '@/lib/config';
import { cleanFeedback, cleanSummary, FEEDBACK_SCHEMA, SYSTEM_PROMPT, userPrompt } from '@/lib/resultsFeedback';

export const runtime = 'nodejs';

const client = new Anthropic();

export async function POST(req: Request) {
  if (!RESULTS_AI_ON) return NextResponse.json({ error: 'not-configured' }, { status: 501 });
  const access = await aiAccess(req);
  if (!access.ok) return NextResponse.json({ error: access.error }, { status: access.status });

  let summary;
  try {
    summary = cleanSummary(await req.json());
  } catch {
    summary = null;
  }
  if (!summary || !summary.skills.length) return NextResponse.json({ error: 'bad-request' }, { status: 400 });

  const model = process.env.RESULTS_AI_MODEL || 'claude-opus-5-5';
  try {
    const res = await client.beta.messages.create({
      model,
      max_tokens: 4000,
      // Short, well-defined writing job: low effort keeps cost and wait down.
      output_config: { effort: 'low', format: { type: 'json_schema', schema: FEEDBACK_SCHEMA } },
      // If the model declines, the API retries on a fallback model in the same call.
      betas: ['server-side-fallback-2026-07-01'],
      fallbacks: 'default',
      system: SYSTEM_PROMPT,
      messages: [{ role: 'user', content: userPrompt(summary) }],
    });
    if (res.stop_reason !== 'end_turn') {
      console.error('results-feedback stop', res.stop_reason, res.stop_details ?? '');
      return NextResponse.json({ error: 'ai-failed' }, { status: 502 });
    }
    const text = res.content.map((b) => (b.type === 'text' ? b.text : '')).join('');
    const fb = cleanFeedback(JSON.parse(text), summary, res.model);
    if (!fb) return NextResponse.json({ error: 'ai-failed' }, { status: 502 });
    return NextResponse.json(fb);
  } catch (e) {
    if (e instanceof Anthropic.RateLimitError) return NextResponse.json({ error: 'busy' }, { status: 429 });
    console.error('results-feedback', e instanceof Anthropic.APIError ? `${e.status} ${e.message}` : e);
    return NextResponse.json({ error: 'ai-failed' }, { status: 502 });
  }
}
