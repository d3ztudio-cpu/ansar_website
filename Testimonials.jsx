import React, { useEffect, useMemo, useState } from 'react';
import { addDoc, collection, onSnapshot, query, serverTimestamp, where } from 'firebase/firestore';
import { db } from './firebase-init';
import Layout from './Layout';
import { isImageFile, uploadImageToHostinger } from './hostingerUpload';

export const TESTIMONIAL_CATEGORIES = [
  { key: 'student', label: 'Students', title: "Students' Voices" },
  { key: 'parent', label: 'Parents', title: "Parents' Voices" },
  { key: 'former-staff', label: 'Former Staff', title: 'Our Former Staff' },
  { key: 'alumni', label: 'Alumni', title: "Alumni's Voices" },
];

const matchesCategory = (item, category) => {
  const value = String(item.category || '').toLowerCase();
  return value === category || (category === 'parent' && value === 'parents') || (category === 'former-staff' && value === 'staff');
};

function usePublishedTestimonials() {
  const [items, setItems] = useState([]);
  const [state, setState] = useState({ loading: true, error: '' });
  useEffect(() => {
    const q = query(collection(db, 'testimonials'), where('published', '==', true));
    const unsubscribe = onSnapshot(q, snapshot => {
      setItems(snapshot.docs.map(item => ({ id: item.id, ...item.data() })).sort((a, b) => {
        const at = a.createdAt?.toMillis?.() || Date.parse(a.createdAt || '') || 0;
        const bt = b.createdAt?.toMillis?.() || Date.parse(b.createdAt || '') || 0;
        return bt - at;
      }));
      setState({ loading: false, error: '' });
    }, error => setState({ loading: false, error: 'Testimonials are temporarily unavailable.' }));
    return unsubscribe;
  }, []);
  return { items, ...state };
}

function TestimonialCard({ item }) {
  const [expanded, setExpanded] = useState(false);
  const [imageFailed, setImageFailed] = useState(false);
  const text = String(item.testimonial || '').trim();
  const long = text.length > 190;
  const imageUrl = item.imageUrl || item.photoUrl || item.photoURL || '';
  return <article className="group flex h-full flex-col overflow-hidden rounded-[1.5rem] border border-emerald-100 bg-white shadow-[0_18px_55px_-28px_rgba(4,66,61,.45)] transition duration-500 hover:-translate-y-1 hover:shadow-2xl sm:flex-row sm:items-start">
    <div className="relative flex shrink-0 items-center justify-center bg-emerald-950 px-6 py-6 sm:w-44 sm:self-stretch sm:px-5">
      <div className="relative h-28 w-28 overflow-hidden rounded-full border-4 border-white/80 bg-emerald-900 shadow-xl sm:h-32 sm:w-32">
        {imageUrl && !imageFailed ? <img src={imageUrl} alt={`${item.name} — ${item.categoryLabel || item.category || 'Ansar testimonial'}`} loading="lazy" decoding="async" onError={() => setImageFailed(true)} className="h-full w-full object-cover" /> : <div className="grid h-full place-items-center text-emerald-100"><svg className="h-12 w-12" viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="12" cy="8" r="4" strokeWidth="1.5"/><path d="M4 21a8 8 0 0 1 16 0" strokeWidth="1.5"/></svg></div>}
      </div>
      <span className="absolute left-4 top-4 rounded-full bg-amber-300 px-3 py-1 text-[10px] font-black uppercase tracking-[.18em] text-emerald-950">{item.categoryLabel || item.category}</span>
    </div>
    <div className="flex min-w-0 flex-1 flex-col p-5 sm:p-6">
      <div className="flex items-start justify-between gap-3"><div><h3 className="text-xl font-extrabold text-emerald-950">{item.name}</h3><p className="mt-1 text-sm font-bold text-amber-600">{item.detail || item.batch || item.relationship || ''}</p></div>{item.year && <span className="shrink-0 text-xs font-black text-slate-400">{item.year}</span>}</div>
      <p className={`mt-5 whitespace-pre-wrap text-[15px] leading-7 text-slate-600 ${!expanded && long ? 'line-clamp-4' : ''}`}>“{text}”</p>
      {long && <button type="button" onClick={() => setExpanded(value => !value)} className="mt-3 self-start text-sm font-black text-emerald-700 underline decoration-amber-400 decoration-2 underline-offset-4">{expanded ? 'Show less' : 'Read more'}</button>}
    </div>
  </article>;
}

function ReviewForm({ onClose }) {
  const [form, setForm] = useState({ name: '', designation: '', message: '', year: '', category: 'parent' });
  const [file, setFile] = useState(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const submit = async event => {
    event.preventDefault(); setSaving(true); setMessage('');
    try {
      if (!file) throw new Error('Please upload a photo to submit your review.');
      if (!isImageFile(file)) throw new Error('Please select a valid image file.');
      const photoUrl = file ? await uploadImageToHostinger(file) : '';
      await addDoc(collection(db, 'testimonials'), {
        name: form.name.trim(), detail: form.designation.trim(), designation: form.designation.trim(),
        testimonial: form.message.trim(), message: form.message.trim(), year: form.year.trim(),
        category: form.category, categoryLabel: TESTIMONIAL_CATEGORIES.find(item => item.key === form.category)?.label || form.category,
        imageUrl: photoUrl, photoUrl, published: false, featured: false, status: 'pending',
        createdAt: serverTimestamp(), updatedAt: serverTimestamp()
      });
      setSubmitted(true);
      setForm({ name: '', designation: '', message: '', year: '', category: 'parent' }); setFile(null);
    } catch (error) { setMessage(error.message || 'Unable to submit your review.'); }
    finally { setSaving(false); }
  };
  return <div className="fixed inset-0 z-[100] flex items-center justify-center bg-emerald-950/60 p-4 backdrop-blur-sm" role="dialog" aria-modal="true" aria-labelledby="review-title">
    <form onSubmit={submit} className="max-h-[92vh] w-full max-w-2xl overflow-y-auto rounded-3xl bg-white p-6 shadow-2xl sm:p-8">
      <div className="flex items-start justify-between gap-4"><div><p className="text-xs font-black uppercase tracking-[.2em] text-emerald-600">Share your experience</p><h2 id="review-title" className="mt-2 text-3xl font-black text-emerald-950">Add your review</h2></div><button type="button" onClick={onClose} className="rounded-full p-2 text-2xl text-slate-400 hover:bg-slate-100" aria-label="Close review form">×</button></div>
      <p className="mt-3 text-sm leading-6 text-slate-500">Your review will be checked by the Ansar English School administration before it appears publicly.</p>
      <div className="mt-6 grid gap-4 sm:grid-cols-2"><label className="text-sm font-bold text-slate-700">Name<input required maxLength={120} value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} className="admin-input" /></label><label className="text-sm font-bold text-slate-700">Designation<input required maxLength={120} value={form.designation} onChange={e => setForm({ ...form, designation: e.target.value })} className="admin-input" /></label><label className="text-sm font-bold text-slate-700">Year<input required maxLength={20} value={form.year} onChange={e => setForm({ ...form, year: e.target.value })} className="admin-input" /></label><label className="text-sm font-bold text-slate-700">Category<select value={form.category} onChange={e => setForm({ ...form, category: e.target.value })} className="admin-input"><option value="student">Student</option><option value="parent">Parent</option><option value="former-staff">Former Staff</option><option value="alumni">Alumni</option></select></label></div>
      <label className="mt-4 block text-sm font-bold text-slate-700">Upload photo <span className="font-normal text-red-500">(required)</span><input required type="file" accept="image/jpeg,image/png,image/webp" onChange={e => setFile(e.target.files?.[0] || null)} className="admin-input file:mr-3 file:rounded-lg file:border-0 file:bg-emerald-50 file:px-3 file:py-2 file:font-bold file:text-emerald-800" /></label>
      <label className="mt-4 block text-sm font-bold text-slate-700">Message <span className="font-normal text-slate-400">(20–1,500 characters)</span><textarea required minLength={20} maxLength={1500} rows="6" value={form.message} onChange={e => setForm({ ...form, message: e.target.value })} className="admin-input" /></label>
      {message && <p className="mt-4 rounded-xl bg-emerald-50 p-3 text-sm font-bold text-emerald-800" role="status">{message}</p>}
      <div className="mt-6 flex justify-end gap-3"><button type="button" onClick={onClose} className="rounded-xl border border-slate-200 px-5 py-3 font-bold text-slate-600">Cancel</button><button disabled={saving} className="rounded-xl bg-emerald-800 px-5 py-3 font-black text-white disabled:opacity-60">{saving ? 'Submitting…' : 'Submit review'}</button></div>
    </form>
    {submitted && <div className="fixed inset-0 z-[110] flex items-center justify-center bg-emerald-950/50 p-4 backdrop-blur-sm"><div className="w-full max-w-sm rounded-3xl bg-white p-8 text-center shadow-2xl motion-safe:animate-[flow-fade_300ms_ease-out]"><div className="mx-auto grid h-20 w-20 place-items-center rounded-full bg-emerald-100 text-emerald-700"><svg className="h-12 w-12 motion-safe:animate-[scale-in_500ms_ease-out]" viewBox="0 0 52 52" fill="none" aria-hidden="true"><circle cx="26" cy="26" r="23" stroke="currentColor" strokeWidth="4" className="opacity-20" /><path d="M14 27.5 22 35l16-18" stroke="currentColor" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" className="motion-safe:animate-[draw-check_600ms_ease-out_forwards]" strokeDasharray="40" strokeDashoffset="40" /></svg></div><h3 className="mt-5 text-2xl font-black text-emerald-950">Review submitted</h3><p className="mt-3 leading-7 text-slate-600">Thank you for sharing your experience. Your review has been sent to the school administration for approval.</p><button type="button" onClick={onClose} className="mt-6 rounded-xl bg-emerald-800 px-6 py-3 font-black text-white hover:bg-emerald-700">Done</button></div></div>}
  </div>;
}

export default function Testimonials({ compact = false }) {
  const { items, loading, error } = usePublishedTestimonials();
  const [active, setActive] = useState('parent');
  const [showReviewForm, setShowReviewForm] = useState(false);
  const [slideIndex, setSlideIndex] = useState(0);
  const visible = useMemo(() => compact ? items : items.filter(item => matchesCategory(item, active)), [items, active, compact]);
  useEffect(() => { setSlideIndex(0); }, [active, items.length, compact]);
  useEffect(() => {
    if (!compact || visible.length < 2) return;
    const timer = window.setInterval(() => setSlideIndex(index => (index + 1) % visible.length), 5200);
    return () => window.clearInterval(timer);
  }, [compact, visible.length]);
  const category = TESTIMONIAL_CATEGORIES.find(item => item.key === active);
  const content = <section id="testimonials" className={`${compact ? 'mt-24' : 'min-h-screen'} bg-gradient-to-b from-emerald-50/50 via-white to-white py-16 sm:py-24`}>
    <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-3xl text-center motion-safe:animate-[flow-fade_700ms_ease-out]">
        <p className="text-sm font-black uppercase tracking-[.25em] text-emerald-600">Community voices</p><h1 className="mt-3 text-4xl font-black tracking-tight text-emerald-950 sm:text-6xl">Voices of Ansar</h1><p className="mt-4 text-lg text-slate-600 sm:text-xl">Stories, Memories &amp; Experiences</p>{!compact && <button type="button" onClick={() => setShowReviewForm(true)} className="mt-7 inline-flex items-center gap-2 rounded-full bg-emerald-800 px-5 py-3 font-black text-white shadow-lg transition hover:bg-emerald-700"><span className="text-2xl leading-none">+</span> Add your review</button>}
      </div>
      {!compact && <div className="mt-10 flex justify-center"><div className="inline-flex flex-wrap justify-center gap-2 rounded-2xl border border-emerald-100 bg-white p-2 shadow-sm" role="tablist" aria-label="Testimonial categories">{TESTIMONIAL_CATEGORIES.map(item => <button key={item.key} type="button" role="tab" aria-selected={active === item.key} onClick={() => setActive(item.key)} className={`rounded-xl px-4 py-2.5 text-sm font-black transition duration-300 sm:px-6 ${active === item.key ? 'bg-emerald-800 text-white shadow-lg' : 'text-slate-600 hover:bg-emerald-50 hover:text-emerald-800'}`}>{item.label}</button>)}</div></div>}
      <div className="mt-12"><h2 className="text-center text-2xl font-extrabold text-emerald-950 sm:text-3xl">{compact ? 'Stories from our community' : category.title}</h2>{loading ? <div className="mt-8 rounded-3xl bg-white p-12 text-center text-slate-500 shadow-sm" role="status">Loading testimonials…</div> : error ? <div className="mt-8 rounded-3xl border border-red-100 bg-red-50 p-8 text-center text-red-700">{error}</div> : visible.length ? (compact ? <div key={visible[slideIndex]?.id} className="mx-auto mt-8 max-w-3xl motion-safe:animate-[testimonial-in-out_5200ms_ease-in-out_infinite]"><TestimonialCard item={visible[slideIndex]} /></div> : <div key={active} className="mx-auto mt-8 grid max-w-5xl gap-6 motion-safe:animate-[flow-fade_420ms_ease-out]">{visible.map(item => <TestimonialCard item={item} key={item.id} />)}</div>) : <div className="mt-8 rounded-3xl border border-dashed border-emerald-200 bg-white p-12 text-center text-slate-500">There are no published stories in this category yet.</div>}</div>
    </div>
  </section>;
  return compact ? content : <Layout>{content}{showReviewForm && <ReviewForm onClose={() => setShowReviewForm(false)} />}</Layout>;
}
