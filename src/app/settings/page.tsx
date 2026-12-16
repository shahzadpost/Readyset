'use client';
import { useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { Overlay, Shell } from '@/components/Shell';
import { SET_SIZE, YEARS } from '@/lib/config';
import type { Settings } from '@/lib/types';

// Owner settings. In the full site this moves to an admin area behind two-factor sign-in.
export default function SettingsPage() {
  const { state, bank, update, reset, remote } = useApp();
  const [s, setS] = useState<Settings>(() => structuredClone(state.settings));
  const [saved, setSaved] = useState('');
  const [confirm, setConfirm] = useState(false);
  const edit = (fn: (x: Settings) => void) => {
    const n = structuredClone(s);
    fn(n);
    setS(n);
    setSaved('');
  };
  const qs = bank.questions;
  const cnt = (f: (q: (typeof qs)[number]) => boolean) => qs.filter(f).length;
  const num = (v: string) => (v === '' ? 0 : Number(v));

  return (
    <Shell>
      {remote && !state.isAdmin ? (
        <section className="wrap" style={{ paddingTop: 28 }}>
          <h1>Site settings</h1>
          <p>Only the site owner can change these.</p>
        </section>
      ) : (
      <section className="wrap" style={{ paddingTop: 28 }}>
        <h1>Site settings</h1>
        <p className="note">For the site owner. {remote ? 'Changes apply to every family on the site.' : 'Demo mode: changes stay in this browser.'}</p>

        <h2 style={{ marginTop: 24 }}>Plans and prices</h2>
        <p>Prices are a setting, not code, so they can be decided later.</p>
        <label className="check">
          <input type="checkbox" checked={s.pricing.show} onChange={(e) => edit((x) => void (x.pricing.show = e.target.checked))} />
          <span>Show plans to parents</span>
        </label>
        <label className="check">
          <input
            type="checkbox"
            checked={s.pricing.freeCheckup}
            onChange={(e) => edit((x) => void (x.pricing.freeCheckup = e.target.checked))}
          />
          <span>Quick check-up is free before paying</span>
        </label>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>Plan</th>
                <th>Price ({s.pricing.currency})</th>
                <th>Per</th>
              </tr>
            </thead>
            <tbody>
              {s.pricing.plans.map((p, i) => (
                <tr key={i}>
                  <td>
                    <input type="text" value={p.name} style={{ width: 140 }} onChange={(e) => edit((x) => void (x.pricing.plans[i].name = e.target.value))} />
                  </td>
                  <td>
                    <input type="number" value={p.price} placeholder="not set" onChange={(e) => edit((x) => void (x.pricing.plans[i].price = e.target.value))} />
                  </td>
                  <td>
                    <select value={p.period} onChange={(e) => edit((x) => void (x.pricing.plans[i].period = e.target.value))}>
                      <option>month</option>
                      <option>year</option>
                      <option>term</option>
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h2 style={{ marginTop: 28 }}>Branching rules</h2>
        <p>Number right in a section decides the next one. Quick check-ups halve these numbers.</p>
        <div className="scroll">
          <table>
            <tbody>
              {YEARS.map(String).flatMap((y) =>
                (['A', 'B', 'D'] as const).map((n) => (
                  <tr key={y + n}>
                    <td>
                      After {n} (Year {y}, out of {SET_SIZE[y]})
                    </td>
                    <td>
                      0 to{' '}
                      <input type="number" min={0} value={s.branching[y][n][0]} onChange={(e) => edit((x) => void (x.branching[y][n][0] = num(e.target.value)))} />{' '}
                      → {n === 'A' ? 'C then B' : 'C'}
                    </td>
                    <td>
                      up to{' '}
                      <input type="number" min={0} value={s.branching[y][n][1]} onChange={(e) => edit((x) => void (x.branching[y][n][1] = num(e.target.value)))} />{' '}
                      → {n === 'A' ? 'B' : 'E'}
                    </td>
                    <td>above → {n === 'A' ? 'D' : 'F'}</td>
                  </tr>
                )),
              )}
            </tbody>
          </table>
        </div>

        <h2 style={{ marginTop: 28 }}>Level cut-points</h2>
        <p>Provisional values on our ability scale, until teachers run the standard-setting session.</p>
        <div className="scroll">
          <table>
            <tbody>
              {['Needs additional support / Developing', 'Developing / Strong', 'Strong / Exceeding'].map((l, i) => (
                <tr key={l}>
                  <td>{l}</td>
                  <td>
                    <input type="number" step={0.05} value={s.levelCuts[i]} onChange={(e) => edit((x) => void (x.levelCuts[i] = num(e.target.value)))} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h2 style={{ marginTop: 28 }}>Skill colours</h2>
        <div className="scroll">
          <table>
            <tbody>
              <tr>
                <td>Strong from</td>
                <td>
                  <input type="number" step={0.05} value={s.skill.strong} onChange={(e) => edit((x) => void (x.skill.strong = num(e.target.value)))} />
                </td>
              </tr>
              <tr>
                <td>Needs practice below</td>
                <td>
                  <input type="number" step={0.05} value={s.skill.weak} onChange={(e) => edit((x) => void (x.skill.weak = num(e.target.value)))} />
                </td>
              </tr>
              <tr>
                <td>Answers needed before a colour</td>
                <td>
                  <input type="number" value={s.skill.min} onChange={(e) => edit((x) => void (x.skill.min = num(e.target.value)))} />
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <label className="check" style={{ marginTop: 16 }}>
          <input type="checkbox" checked={s.showScoreToChild} onChange={(e) => edit((x) => void (x.showScoreToChild = e.target.checked))} />
          <span>Show the score to the child straight after a test</span>
        </label>

        <h2 style={{ marginTop: 28 }}>Question bank loaded</h2>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th />
                {YEARS.map((y) => (
                  <th key={y}>Year {y}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Practice questions</td>
                {YEARS.map((y) => (
                  <td key={y}>{cnt((q) => q.y == y && q.pool === 'practice')}</td>
                ))}
              </tr>
              <tr>
                <td>Test questions (18 sets each)</td>
                {YEARS.map((y) => (
                  <td key={y}>{cnt((q) => q.y == y && q.pool === 'test')}</td>
                ))}
              </tr>
              <tr>
                <td>Still need teacher review</td>
                {YEARS.map((y) => (
                  <td key={y}>{cnt((q) => q.y == y && /needs/i.test(q.st))}</td>
                ))}
              </tr>
              <tr>
                <td>Draft, awaiting teacher review (used in practice)</td>
                {YEARS.map((y) => (
                  <td key={y}>{cnt((q) => q.y == y && /draft/i.test(q.st))}</td>
                ))}
              </tr>
              <tr>
                <td>Have a drawn picture</td>
                {YEARS.map((y) => (
                  <td key={y}>{cnt((q) => q.y == y && !!q.svg)}</td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
        <div className="actions">
          <button
            className="btn"
            onClick={() => {
              update((st) => {
                st.settings = structuredClone(s);
              });
              setSaved('Saved.');
            }}
          >
            Save settings
          </button>
          {!remote && (
            <button className="btn alt" onClick={() => setConfirm(true)}>
              Reset all data
            </button>
          )}
        </div>
        <p className="note" role="status">
          {saved}
        </p>
      </section>
      )}
      {confirm && (
        <Overlay>
          <h2>Reset everything?</h2>
          <p>This removes every child and result saved in this browser, then adds the sample child again.</p>
          <div className="actions">
            <button className="fb" onClick={() => setConfirm(false)}>
              Cancel
            </button>
            <button
              className="fb go"
              onClick={() => {
                reset();
                setConfirm(false);
                setS(structuredClone(state.settings));
              }}
            >
              Reset
            </button>
          </div>
        </Overlay>
      )}
    </Shell>
  );
}
