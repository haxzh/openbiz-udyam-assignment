'use client';
import { useEffect, useMemo, useState } from 'react';

type Field = {
  name: string;
  label: string;
  type: string;
  placeholder?: string;
  validation?: { regex?: string; required?: boolean; message?: string; minLength?: number };
  dynamicFrom?: string;
};

type Step = { id: number; title: string; fields: Field[] };

const API = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000';

function regexFor(field: Field) {
  try {
    if (field.validation?.regex) return new RegExp(field.validation.regex);
  } catch {}
  return null;
}

export default function FormRenderer() {
  const [schema, setSchema] = useState<{ steps: Step[] } | null>(null);
  const [stepIdx, setStepIdx] = useState(0);
  const [data1, setData1] = useState<Record<string, any>>({ consent: false });
  const [data2, setData2] = useState<Record<string, any>>({});
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [submitted, setSubmitted] = useState<any>(null);

  useEffect(() => {
    fetch(`${API}/schema`).then(r => r.json()).then(setSchema).catch(console.error);
  }, []);

  const step = schema?.steps?.[stepIdx];

  useEffect(() => {
    if (!step) return;
    setErrors({});
  }, [stepIdx, schema]);

  function onChange(stepN: 1|2, name: string, value: any) {
    const set = stepN === 1 ? setData1 : setData2;
    set(prev => ({ ...prev, [name]: value }));
  }

  async function validate(stepN: 1|2) {
    const data = stepN === 1 ? data1 : data2;
    const res = await fetch(`${API}/validate`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ step: stepN, data }) });
    const j = await res.json();
    setErrors(j.errors || {});
    return j.ok;
  }

  async function next() {
    const ok = await validate(1);
    if (ok) setStepIdx(1);
  }

  async function back() {
    setStepIdx(0);
  }

  async function submitAll() {
    const ok2 = await validate(2);
    if (!ok2) return;
    const res = await fetch(`${API}/submit`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ step1: data1, step2: data2 }) });
    const j = await res.json();
    if (j.ok) setSubmitted(j);
    else setErrors({ submit: 'Submission failed' });
  }

  async function fetchPin(pin: string) {
    if (!pin || pin.length !== 6) return;
    try {
      const r = await fetch(`https://api.postalpincode.in/pincode/${pin}`);
      const j = await r.json();
      const post = j?.[0];
      if (post?.Status === 'Success') {
        const office = post.PostOffice?.[0];
        if (office) {
          setData2(prev => ({ ...prev, state: office.State, city: office.District }));
        }
      }
    } catch (e) {
      // ignore
    }
  }

  function FieldInput({ f, stepN }: { f: Field, stepN: 1|2 }) {
    const val = stepN === 1 ? (data1 as any)[f.name] : (data2 as any)[f.name];
    const err = errors[f.name];
    const re = regexFor(f);
    return (
      <div>
        {f.type !== 'checkbox' ? <label className="label">{f.label}</label> : null}
        {f.type === 'checkbox' ? (
          <label className="checkbox"><input className="input" type="checkbox" checked={!!val}
            onChange={e => onChange(stepN, f.name, e.target.checked)} /> {f.label}</label>
        ) : (
          <input className="input" placeholder={f.placeholder} value={val || ''}
            type={f.type === 'email' ? 'email' : 'text'}
            onChange={e => {
              const v = e.target.value;
              onChange(stepN, f.name, v);
              if (f.name === 'pincode' && v.length === 6) fetchPin(v);
            }}
            onBlur={() => {
              if (re && (val ?? '').length > 0 && !re.test(String(val))) {
                setErrors(prev => ({ ...prev, [f.name]: f.validation?.message || 'Invalid value' }));
              } else {
                setErrors(prev => {
                  const { [f.name]: _, ...rest } = prev;
                  return rest;
                });
              }
            }}
          />
        )}
        {err ? <div className="error">{err}</div> : null}
      </div>
    );
  }

  if (!schema) return <div>Loading schema…</div>;

  return (
    <div className="card">
      <div className="h1">Udyam Form – Steps 1 & 2</div>
      <div className="progress">
        <div className={`pill ${stepIdx===0?'active':''}`}>Step 1</div>
        <div className={`pill ${stepIdx===1?'active':''}`}>Step 2</div>
      </div>

      {!submitted ? (
        <>
          <div className="small" style={{marginBottom: 12}}>{schema.steps[stepIdx]?.title}</div>
          <div className="grid">
            {schema.steps[stepIdx]?.fields.map((f) => (
              <FieldInput f={f} key={f.name} stepN={stepIdx===0?1:2} />
            ))}
          </div>

          <div className="row" style={{marginTop: 16}}>
            {stepIdx === 1 ? <button className="btn secondary" onClick={back}>← Back</button> : <span />}
            {stepIdx === 0 ? <button className="btn" onClick={next}>Continue →</button> : <button className="btn" onClick={submitAll}>Submit</button>}
          </div>
          {errors["submit"] ? <div className="error" style={{marginTop:8}}>{errors["submit"]}</div> : null}
        </>
      ) : (
        <div className="success">
          ✅ Submitted successfully! <div className="small">Record ID: {submitted.id}</div>
        </div>
      )}
    </div>
  );
}
