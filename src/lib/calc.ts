// The on-screen calculator's arithmetic. A small parser, so no eval():
// numbers, + - × ÷, brackets, %, x², √ and π, with the usual order of operations.

export type CalcResult = { ok: true; value: number } | { ok: false };

export function evaluate(expr: string): CalcResult {
  const s = expr.replace(/\s+/g, '').replace(/×/g, '*').replace(/÷/g, '/').replace(/−/g, '-');
  let i = 0;
  const peek = () => s[i];
  const fail = (): never => {
    throw new Error('bad');
  };

  function sum(): number {
    let v = product();
    while (peek() === '+' || peek() === '-') v = s[i++] === '+' ? v + product() : v - product();
    return v;
  }
  function product(): number {
    let v = unary();
    for (;;) {
      if (peek() === '*') {
        i++;
        v *= unary();
      } else if (peek() === '/') {
        i++;
        const d = unary();
        if (d === 0) fail();
        v /= d;
      } else if (peek() === '(' || peek() === 'π' || peek() === '√' || /[0-9.]/.test(peek() ?? '')) {
        v *= unary(); // 2π, 3(4), 2√9
      } else return v;
    }
  }
  function unary(): number {
    if (peek() === '-') {
      i++;
      return -unary();
    }
    if (peek() === '+') {
      i++;
      return unary();
    }
    if (peek() === '√') {
      i++;
      const v = unary();
      if (v < 0) fail();
      return Math.sqrt(v);
    }
    return postfix(atom());
  }
  function postfix(v: number): number {
    for (;;) {
      if (peek() === '²') {
        i++;
        v = v * v;
      } else if (peek() === '%') {
        i++;
        v = v / 100;
      } else return v;
    }
  }
  function atom(): number {
    if (peek() === '(') {
      i++;
      const v = sum();
      if (peek() !== ')') fail();
      i++;
      return v;
    }
    if (peek() === 'π') {
      i++;
      return Math.PI;
    }
    const m = /^(\d+\.?\d*|\.\d+)/.exec(s.slice(i));
    if (!m) return fail();
    i += m[0].length;
    return parseFloat(m[0]);
  }

  try {
    if (!s) return { ok: false };
    const v = sum();
    if (i !== s.length || !Number.isFinite(v)) return { ok: false };
    return { ok: true, value: v };
  } catch {
    return { ok: false };
  }
}

/** Shows a result the way a school calculator does: up to 10 significant figures, no float noise. */
export function show(v: number): string {
  if (Object.is(v, -0)) v = 0;
  const r = Number(v.toPrecision(10));
  if (Math.abs(r) >= 1e12 || (r !== 0 && Math.abs(r) < 1e-9)) return r.toExponential(6).replace(/\.?0+e/, 'e');
  return String(r);
}
