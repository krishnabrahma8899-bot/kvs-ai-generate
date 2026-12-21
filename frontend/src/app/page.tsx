'use client';

import { useEffect, useState } from 'react';
import { API_URL, fetchEstimate, fetchHealth, attachMusic, exportFilm, generateAllScenes, generateOneScene, generateSfx, generateVoice, adjustVolume, applyLipSync, deleteProject, deleteFromCharacterLibrary, downloadHref, duplicateProject, exportVertical, fetchPipeline, zipClips, fetchSpend, listCharacterLibrary, saveToCharacterLibrary, getToken, pausePipeline, startPipeline, listProjects, login, makeSubtitles, makeThumbnail, loginRequired, loadProject, saveProject, imageToVideo, uploadImage, generateScript, fetchJob, joinClips, retryFailed, uploadReferenceImage, type ClipResult, type Estimate, type ExportResult, type Job, type MusicResult, type PipelineJob, type ProjectSummary, type Character, type SfxResult, type JoinResult, type VoiceResult, type Health, type Scene } from '@/lib/api';

const inputCls = 'w-full rounded-lg border border-neutral-700 bg-neutral-900 px-3 py-2 text-neutral-100';
const labelCls = 'mb-1 block text-sm text-neutral-400';

export default function Home() {
  const [health, setHealth] = useState<Health | null>(null);
  const [idea, setIdea] = useState('');
  const [language, setLanguage] = useState('en');
  const [sceneCount, setSceneCount] = useState(6);
  const [style, setStyle] = useState('cinematic dark fantasy');
  const [title, setTitle] = useState('');
  const [provider, setProvider] = useState('');
  const [scenes, setScenes] = useState<Scene[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [videoProvider, setVideoProvider] = useState('mock');
  const [estimate, setEstimate] = useState<Estimate | null>(null);
  const [clips, setClips] = useState<Record<number, ClipResult>>({});
  const [clipBusy, setClipBusy] = useState<number | null>(null);
  const [clipError, setClipError] = useState('');
  const [job, setJob] = useState<Job | null>(null);
  const [film, setFilm] = useState<JoinResult | null>(null);
  const [joinBusy, setJoinBusy] = useState(false);
  const [voiceMap, setVoiceMap] = useState<Record<string, string>>({});
  const [voices, setVoices] = useState<Record<number, VoiceResult>>({});
  const [voiceBusy, setVoiceBusy] = useState(false);
  const [voiceStatus, setVoiceStatus] = useState('');
  const [exported, setExported] = useState<ExportResult | null>(null);
  const [exportBusy, setExportBusy] = useState(false);
  const [musicMood, setMusicMood] = useState('epic');
  const [musicVolume, setMusicVolume] = useState(0.35);
  const [music, setMusic] = useState<MusicResult | null>(null);
  const [musicBusy, setMusicBusy] = useState(false);
  const [sfxChoice, setSfxChoice] = useState<Record<number, string>>({});
  const [sfxResults, setSfxResults] = useState<Record<number, SfxResult>>({});
  const [sfxBusy, setSfxBusy] = useState(false);
  const [sfxStatus, setSfxStatus] = useState('');
  const [characters, setCharacters] = useState<Record<string, Character>>({});
  const [i2vImage, setI2vImage] = useState('');
  const [i2vPrompt, setI2vPrompt] = useState('slow cinematic zoom, dramatic light');
  const [i2vDuration, setI2vDuration] = useState(8);
  const [i2vClip, setI2vClip] = useState<ClipResult | null>(null);
  const [i2vBusy, setI2vBusy] = useState(false);
  const [i2vScene, setI2vScene] = useState(0);
  const [lipsyncBusy, setLipsyncBusy] = useState(false);
  const [lipsyncStatus, setLipsyncStatus] = useState('');
  const [filmLength, setFilmLength] = useState('custom');
  const [baseFilmUrl, setBaseFilmUrl] = useState('');
  const [selectedScene, setSelectedScene] = useState(0);
  const [finalVolume, setFinalVolume] = useState(1);
  const [projectName, setProjectName] = useState('');
  const [projectId, setProjectId] = useState('');
  const [projectList, setProjectList] = useState<ProjectSummary[]>([]);
  const [projectStatus, setProjectStatus] = useState('');
  const [needsLogin, setNeedsLogin] = useState<boolean | null>(null);
  const [view, setView] = useState<'home'|'dashboard'|'projects'|'research'|'pricing'|'billing'|'settings'|'privacy'|'terms'|'refunds'|'admin'>('dashboard');
  const [theme, setTheme] = useState<'dark'|'light'>('dark');
  const [plusOpen, setPlusOpen] = useState(false);
  const [billing, setBilling] = useState<any>(null);
  const [payMsg, setPayMsg] = useState('');
  const [rq, setRq] = useState(''); const [rDeep, setRDeep] = useState(false);
  const [rAnswer, setRAnswer] = useState(''); const [rSources, setRSources] = useState<any[]>([]);
  const [rBusy, setRBusy] = useState(false);
  const [cookieOk, setCookieOk] = useState(true);
  const [saveHistory, setSaveHistory] = useState(true);
  const [profile, setProfile] = useState<any>(null);
  const [setMsg, setSetMsg] = useState('');
  const [admin, setAdmin] = useState<any>(null);
  useEffect(() => { if (view==='admin') fetch(`${API_URL}/api/admin/stats`, {headers:{Authorization:`Bearer ${getToken()}`}}).then(r=>r.json()).then(setAdmin).catch(()=>{}); }, [view]);
  async function adminAction(userId: string, patch: any) {
    await fetch(`${API_URL}/api/admin/user`, { method:'POST',
      headers:{'Content-Type':'application/json', Authorization:`Bearer ${getToken()}`},
      body: JSON.stringify({ user_id: userId, ...patch }) });
    const r = await fetch(`${API_URL}/api/admin/stats`, {headers:{Authorization:`Bearer ${getToken()}`}});
    setAdmin(await r.json());
  }
  useEffect(() => { if (view==='settings' && getToken()) fetch(`${API_URL}/api/auth/profile`, {headers:{Authorization:`Bearer ${getToken()}`}}).then(r=>r.json()).then(setProfile).catch(()=>{}); }, [view]);
  async function saveProfile(patch: any) {
    const body = { name: profile?.user?.name ?? '', photo: profile?.photo ?? '',
      language: profile?.language ?? 'en', default_style: profile?.default_style ?? 'cinematic dark fantasy',
      default_duration: profile?.default_duration ?? 60, notify_email: profile?.notify_email ?? true, ...patch };
    const r = await fetch(`${API_URL}/api/auth/profile`, { method:'PUT',
      headers:{'Content-Type':'application/json', Authorization:`Bearer ${getToken()}`}, body: JSON.stringify(body) });
    if (r.ok) { setSetMsg('Settings saved.'); setProfile({ ...profile, ...patch, user: { ...profile?.user, name: body.name } }); }
  }
  useEffect(() => { setCookieOk(localStorage.getItem('geol_cookie')==='1');
    setSaveHistory(localStorage.getItem('geol_save_history')!=='0'); }, []); const [rHistory, setRHistory] = useState<any[]>([]);
  useEffect(() => { if (view==='research') fetch(`${API_URL}/api/research/history`, {headers:{Authorization:`Bearer ${getToken()}`}}).then(r=>r.json()).then(d=>setRHistory(d.history??[])).catch(()=>{}); }, [view]);
  async function runResearch() {
    if (!rq.trim()) return;
    setRBusy(true); setRAnswer(''); setRSources([]);
    try {
      const res = await fetch(`${API_URL}/api/research/stream`, { method:'POST',
        headers:{'Content-Type':'application/json', Authorization:`Bearer ${getToken()}`},
        body: JSON.stringify({ query: rq, deep: rDeep, save_history: saveHistory }) });
      if (!res.ok) { const d = await res.json(); throw new Error(d.detail || 'Research failed.'); }
      const reader = res.body!.getReader(); const dec = new TextDecoder(); let buf = '';
      for (;;) { const { done, value } = await reader.read(); if (done) break;
        buf += dec.decode(value); const parts = buf.split('\n\n'); buf = parts.pop() ?? '';
        for (const part of parts) { if (!part.startsWith('data: ')) continue;
          const d = JSON.parse(part.slice(6));
          if (d.text) setRAnswer(a => a + d.text);
          if (d.sources) setRSources(d.sources); } }
    } catch (e) { setRAnswer(String(e).replace('Error: ','')); }
    setRBusy(false);
  }
  useEffect(() => { if (getToken()) fetch(`${API_URL}/api/billing/me`, {headers:{Authorization:`Bearer ${getToken()}`}}).then(r=>r.json()).then(setBilling).catch(()=>{}); }, [view]);
  useEffect(() => { if (view==='billing') fetch(`${API_URL}/api/billing/me`, {headers:{Authorization:`Bearer ${getToken()}`}}).then(r=>r.json()).then(setBilling).catch(()=>{}); }, [view]);
  async function buyPlan(planKey: string) {
    setPayMsg('');
    try {
      const res = await fetch(`${API_URL}/api/billing/order`, { method:'POST',
        headers:{'Content-Type':'application/json', Authorization:`Bearer ${getToken()}`},
        body: JSON.stringify({ plan: planKey }) });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Please sign in to buy a plan.');
      if (data.key_id && data.order.razorpay_order_id) {
        const s = document.createElement('script'); s.src = 'https://checkout.razorpay.com/v1/checkout.js';
        s.onload = () => { const rzp = new (window as any).Razorpay({
          key: data.key_id, amount: data.order.amount_paise, currency: 'INR',
          name: 'KVS AI Geol', order_id: data.order.razorpay_order_id,
          handler: async (resp: any) => {
            await fetch(`${API_URL}/api/billing/verify`, { method:'POST',
              headers:{'Content-Type':'application/json', Authorization:`Bearer ${getToken()}`},
              body: JSON.stringify({ order_id: data.order.id, payment_id: resp.razorpay_payment_id, signature: resp.razorpay_signature }) });
            go('billing');
          } }); rzp.open(); };
        document.body.appendChild(s);
      } else {
        // TEST mode mock payment - no real money
        const v = await fetch(`${API_URL}/api/billing/verify`, { method:'POST',
          headers:{'Content-Type':'application/json', Authorization:`Bearer ${getToken()}`},
          body: JSON.stringify({ order_id: data.order.id }) });
        if (!v.ok) throw new Error('Test payment failed.');
        setPayMsg('Test payment successful. Your plan is active.'); go('billing');
      }
    } catch (e) { setPayMsg(String(e).replace('Error: ','')); }
  }
  useEffect(() => { const s = localStorage.getItem('geol_theme'); if (s==='light'||s==='dark') setTheme(s); }, []);
  const toggleTheme = () => { const n = theme==='dark'?'light':'dark'; setTheme(n); localStorage.setItem('geol_theme', n); };
  const go = (v: typeof view) => { setView(v); setPlusOpen(false); window.scrollTo({top:0}); };
  const [password, setPassword] = useState('');
  const [authMode, setAuthMode] = useState<'login'|'signup'|'forgot'|'owner'>('login');
  const [authName, setAuthName] = useState('');
  const [authEmail, setAuthEmail] = useState('');
  const [authMsg, setAuthMsg] = useState('');
  async function authSubmit() {
    setLoginError(''); setAuthMsg('');
    try {
      const path = authMode==='signup' ? '/api/auth/signup' : authMode==='forgot' ? '/api/auth/forgot' : '/api/auth/login-email';
      const res = await fetch(`${API_URL}${path}`, { method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({ name: authName, email: authEmail, password }) });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Something went wrong. Please try again.');
      if (authMode==='signup') {
        if (data.verify_token) await fetch(`${API_URL}/api/auth/verify?token=${data.verify_token}`);
        setAuthMode('login'); setAuthMsg('Account created and email verified. Please sign in.');
      } else if (authMode==='forgot') setAuthMsg(data.message);
      else { localStorage.setItem('studio_token', data.token); setNeedsLogin(false); go('dashboard'); }
    } catch (e) { setLoginError(String(e).replace('Error: ','')); }
  }
  const [loginError, setLoginError] = useState('');
  const [spend, setSpend] = useState<{ today_usd: number; cap_usd: number } | null>(null);
  const [pipeDuration, setPipeDuration] = useState(60);
  const [pipeJob, setPipeJob] = useState<PipelineJob | null>(null);
  const [pipeError, setPipeError] = useState('');
  const [library, setLibrary] = useState<Character[]>([]);
  const [libraryStatus, setLibraryStatus] = useState('');
  const [emotionMap, setEmotionMap] = useState<Record<string, string>>({});
  const [voicePreview, setVoicePreview] = useState<Record<string, string>>({});
  const [previewBusy, setPreviewBusy] = useState('');
  const [pipeLipSync, setPipeLipSync] = useState(false);
  const [crossfade, setCrossfade] = useState(0.5);
  const [colorLook, setColorLook] = useState('cinematic');
  const [burnSubtitles, setBurnSubtitles] = useState(false);
  const [subtitlesUrl, setSubtitlesUrl] = useState('');
  const [thumbnailUrl, setThumbnailUrl] = useState('');
  const [vertical, setVertical] = useState<ExportResult | null>(null);
  const [zipResult, setZipResult] = useState<{ download_url: string; clip_count: number; size_mb: number } | null>(null);

  useEffect(() => {
    const checkLogin = () =>
      loginRequired().then((required) => setNeedsLogin(required && !getToken()));
    checkLogin();
    // Back dabakar purani login screen par aao to bhi dobara password na maange
    window.addEventListener('pageshow', checkLogin);
    fetchHealth().then(setHealth).catch(() => {});
    if (getToken()) fetchSpend().then(setSpend).catch(() => {});
    return () => window.removeEventListener('pageshow', checkLogin);
  }, []);

  async function onLogin() {
    setLoginError('');
    try {
      await login(password);
      setNeedsLogin(false);
      fetchSpend().then(setSpend).catch(() => {});
      refreshProjects();
    } catch (e) { setLoginError(String(e).replace('Error: ', '')); }
  }

  async function onGenerate() {
    setBusy(true); setError('');
    try {
      const r = await generateScript({ idea, language, scene_count: sceneCount, style });
      setTitle(r.title); setProvider(r.provider); setScenes(r.scenes);
    } catch (e) { setError(String(e)); }
    setBusy(false);
  }

  function update(i: number, field: keyof Scene, value: string | number) {
    setScenes(scenes.map((s, j) => (j === i ? { ...s, [field]: value } : s)));
  }
  function renumber(list: Scene[]) { return list.map((s, i) => ({ ...s, scene_number: i + 1 })); }
  function move(i: number, dir: number) {
    const list = [...scenes]; const j = i + dir;
    if (j < 0 || j >= list.length) return;
    [list[i], list[j]] = [list[j], list[i]];
    setScenes(renumber(list));
  }
  function remove(i: number) { setScenes(renumber(scenes.filter((_, j) => j !== i))); }
  function add() {
    setScenes(renumber([...scenes, {
      scene_number: scenes.length + 1, title: 'New Scene', visual_prompt: '', dialogue: '',
      speaker: 'Narrator', camera_move: 'slow push-in', mood: 'cinematic', location: '', duration_seconds: 8,
    }]));
  }

  const totalSeconds = scenes.reduce((a, s) => a + (Number(s.duration_seconds) || 0), 0);

  useEffect(() => {
    if (scenes.length === 0) { setEstimate(null); return; }
    const avg = Math.round(totalSeconds / scenes.length) || 8;
    fetchEstimate(videoProvider, avg, scenes.length).then(setEstimate).catch(() => setEstimate(null));
  }, [videoProvider, scenes.length, totalSeconds]);

  useEffect(() => {
    if (!job || job.status !== 'running') return;
    const timer = setInterval(() => {
      fetchJob(job.job_id).then((j) => {
        setJob(j);
        const done: Record<number, ClipResult> = {};
        j.scenes.forEach((s, i) => {
          if (s.status === 'done') done[i] = { provider: s.provider, requested_provider: j.requested_provider,
            clip_url: s.clip_url, duration_seconds: scenes[i]?.duration_seconds ?? 0,
            estimated_cost_usd: s.estimated_cost_usd, note: s.note };
        });
        if (Object.keys(done).length) setClips((prev) => ({ ...prev, ...done }));
      }).catch(() => {});
    }, 1000);
    return () => clearInterval(timer);
  }, [job?.job_id, job?.status]);

  async function onGenerateAll() {
    setClipError('');
    try { setJob(await generateAllScenes(videoProvider, scenes, Object.values(characters))); }
    catch (e) { setClipError(String(e)); }
  }

  async function onRetryFailed() {
    if (!job) return;
    try { setJob(await retryFailed(job.job_id)); } catch (e) { setClipError(String(e)); }
  }

  async function onJoin() {
    setJoinBusy(true); setClipError('');
    try {
      const urls = scenes.map((_, i) => clips[i]?.clip_url).filter(Boolean) as string[];
      const joined = await joinClips(urls, crossfade, colorLook);
      setFilm(joined);
      setBaseFilmUrl(joined.film_url);
      setMusic(null); setExported(null);
    } catch (e) { setClipError(String(e)); }
    setJoinBusy(false);
  }

  async function onGenerateVoices() {
    setVoiceBusy(true); setClipError('');
    const newVoices: Record<number, VoiceResult> = { ...voices };
    const newClips: Record<number, ClipResult> = { ...clips };
    for (let i = 0; i < scenes.length; i++) {
      if (!scenes[i].dialogue.trim()) continue;
      setVoiceStatus(`Scene ${i + 1} ki voice ban rahi hai...`);
      try {
        const r = await generateVoice(scenes[i], language, clips[i]?.clip_url ?? '', voiceMap, emotionMap[scenes[i].speaker] ?? 'auto');
        newVoices[i] = r;
        if (r.voiced_clip_url && newClips[i]) newClips[i] = { ...newClips[i], clip_url: r.voiced_clip_url };
        setVoices({ ...newVoices }); setClips({ ...newClips });
      } catch (e) { setClipError(String(e)); break; }
    }
    setVoiceStatus('Voice taiyaar hai. Ab film jodo, awaaz ke saath banegi.');
    setVoiceBusy(false);
  }

  async function onExport() {
    if (!film) return;
    setExportBusy(true); setClipError('');
    try {
      let subs = subtitlesUrl;
      if (burnSubtitles && !subs) {
        subs = (await makeSubtitles(scenes)).subtitles_url;
        setSubtitlesUrl(subs);
      }
      setExported(await exportFilm(film.film_url, title || 'AI Video Studio Film', subs, burnSubtitles));
    }
    catch (e) { setClipError(String(e)); }
    setExportBusy(false);
  }

  async function onAttachMusic() {
    if (!film) return;
    setMusicBusy(true); setClipError('');
    try {
      const r = await attachMusic(baseFilmUrl || film.film_url, musicMood, musicVolume);
      setMusic(r);
      setFilm({ ...film, film_url: r.film_with_music_url });
      setExported(null);
    } catch (e) { setClipError(String(e)); }
    setMusicBusy(false);
  }

  async function onGenerateSfxAll() {
    setSfxBusy(true); setClipError('');
    const newResults: Record<number, SfxResult> = { ...sfxResults };
    const newClips: Record<number, ClipResult> = { ...clips };
    for (let i = 0; i < scenes.length; i++) {
      setSfxStatus(`Scene ${i + 1} ka sound effect lag raha hai...`);
      try {
        const r = await generateSfx(scenes[i], sfxChoice[i] ?? 'auto', clips[i]?.clip_url ?? '');
        newResults[i] = r;
        if (r.clip_with_sfx_url && newClips[i]) newClips[i] = { ...newClips[i], clip_url: r.clip_with_sfx_url };
        setSfxResults({ ...newResults }); setClips({ ...newClips });
      } catch (e) { setClipError(String(e)); break; }
    }
    setSfxStatus('Sound effects taiyaar hain. Ab film jodo.');
    setSfxBusy(false);
  }

  useEffect(() => {
    const names = Array.from(new Set(scenes.map((s) => s.speaker).filter(Boolean)));
    setCharacters((prev) => {
      const next = { ...prev };
      let changed = false;
      names.forEach((name) => {
        if (!next[name]) {
          let hash = 0;
          for (const ch of name) hash = (hash * 31 + ch.charCodeAt(0)) % 100000;
          next[name] = { name, locked_description: '', seed: hash, reference_image_url: '' };
          changed = true;
        }
      });
      return changed ? next : prev;
    });
  }, [scenes]);

  function updateCharacter(name: string, field: keyof Character, value: string | number) {
    setCharacters({ ...characters, [name]: { ...characters[name], [field]: value } });
  }

  async function onReferenceImage(name: string, file: File | null) {
    if (!file) return;
    try {
      const url = await uploadReferenceImage(file);
      updateCharacter(name, 'reference_image_url', url);
    } catch (e) { setClipError(String(e)); }
  }

  async function onI2vImage(file: File | null) {
    if (!file) return;
    try { setI2vImage(await uploadImage(file)); } catch (e) { setClipError(String(e)); }
  }

  async function onImageToVideo() {
    if (!i2vImage) return;
    setI2vBusy(true); setClipError('');
    try { setI2vClip(await imageToVideo(videoProvider, i2vImage, i2vPrompt, i2vDuration)); }
    catch (e) { setClipError(String(e)); }
    setI2vBusy(false);
  }

  function assignI2vToScene() {
    if (!i2vClip || scenes.length === 0) return;
    setClips({ ...clips, [i2vScene]: i2vClip });
  }

  async function onLipSyncAll() {
    setLipsyncBusy(true); setClipError('');
    const newClips: Record<number, ClipResult> = { ...clips };
    for (let i = 0; i < scenes.length; i++) {
      if (!clips[i]) continue;
      setLipsyncStatus(`Scene ${i + 1} par lip sync lag raha hai...`);
      try {
        const r = await applyLipSync(clips[i].clip_url, voices[i]?.audio_url ?? '',
          scenes[i].dialogue, scenes[i].speaker);
        newClips[i] = { ...newClips[i], clip_url: r.clip_url };
        setClips({ ...newClips });
        if (r.note) setLipsyncStatus(r.note);
      } catch (e) { setClipError(String(e)); break; }
    }
    setLipsyncStatus((prev) => prev || 'Lip sync taiyaar hai. Ab film jodo.');
    setLipsyncBusy(false);
  }

  function moveSceneInTimeline(i: number, dir: number) {
    const j = i + dir;
    if (j < 0 || j >= scenes.length) return;
    const newScenes = [...scenes];
    [newScenes[i], newScenes[j]] = [newScenes[j], newScenes[i]];
    setScenes(renumber(newScenes));
    const newClips = { ...clips };
    const tmp = newClips[i]; newClips[i] = newClips[j]; newClips[j] = tmp;
    if (!newClips[i]) delete newClips[i];
    if (!newClips[j]) delete newClips[j];
    setClips(newClips);
    setSelectedScene(j);
    setFilm(null); setBaseFilmUrl(''); setMusic(null); setExported(null);
  }

  async function onAdjustFinalVolume() {
    if (!film) return;
    setClipError('');
    try {
      const r = await adjustVolume(film.film_url, finalVolume);
      setFilm({ ...film, film_url: r.film_url });
      setExported(null);
    } catch (e) { setClipError(String(e)); }
  }

  async function refreshProjects() {
    try { setProjectList(await listProjects()); } catch { /* backend band ho to chup */ }
  }
  useEffect(() => { refreshProjects(); }, []);

  async function onSaveProject() {
    const name = projectName.trim() || title.trim() || 'Bina naam ki film';
    try {
      const saved = await saveProject(name, {
        idea, language, style, title, scenes, characters, clips, voices,
        sfxChoice, videoProvider,
      }, projectId || undefined);
      setProjectId(saved.id); setProjectName(saved.name);
      setProjectStatus(`Project save ho gaya: ${saved.name} (${saved.scene_count} scenes)`);
      refreshProjects();
    } catch (e) { setProjectStatus(String(e)); }
  }

  async function onLoadProject(id: string) {
    try {
      const p = await loadProject(id);
      const d = p.data as Record<string, never>;
      setProjectId(p.id); setProjectName(p.name);
      if (d.idea) setIdea(d.idea);
      if (d.language) setLanguage(d.language);
      if (d.style) setStyle(d.style);
      if (d.title) setTitle(d.title);
      if (d.scenes) setScenes(d.scenes);
      if (d.characters) setCharacters(d.characters);
      if (d.clips) setClips(d.clips);
      if (d.voices) setVoices(d.voices);
      if (d.sfxChoice) setSfxChoice(d.sfxChoice);
      if (d.videoProvider) setVideoProvider(d.videoProvider);
      setFilm(null); setBaseFilmUrl(''); setMusic(null); setExported(null); setJob(null);
      setProjectStatus(`Project khul gaya: ${p.name}. Wahi se aage badho jahan chhoda tha.`);
    } catch (e) { setProjectStatus(String(e)); }
  }

  async function onDeleteProject(id: string) {
    try {
      await deleteProject(id);
      if (id === projectId) { setProjectId(''); setProjectName(''); }
      refreshProjects();
    } catch (e) { setProjectStatus(String(e)); }
  }

  useEffect(() => {
    if (!pipeJob || pipeJob.status !== 'running') return;
    const timer = setInterval(() => {
      fetchPipeline(pipeJob.job_id).then(setPipeJob).catch(() => {});
    }, 1500);
    return () => clearInterval(timer);
  }, [pipeJob?.job_id, pipeJob?.status]);

  const pipeScenes = Math.max(1, Math.round(pipeDuration / 8));
  const pipeRates: Record<string, number> = { mock: 0, kling: 0.1, veo: 0.4, runway: 0.05, luma: 0.08 };
  const pipeCost = (pipeRates[videoProvider] ?? 0) * pipeDuration;

  async function onStartPipeline() {
    setPipeError('');
    try {
      const started = await startPipeline({
        idea, language, style, duration_seconds: pipeDuration,
        provider: videoProvider, music_mood: musicMood,
        characters: Object.values(characters), lip_sync: pipeLipSync,
      });
      setPipeJob(await fetchPipeline(started.job_id));
    } catch (e) { setPipeError(String(e).replace('Error: ', '')); }
  }

  async function refreshLibrary() {
    try { setLibrary(await listCharacterLibrary()); } catch { /* chup */ }
  }
  useEffect(() => { if (needsLogin === false) refreshLibrary(); }, [needsLogin]);

  async function onSaveToLibrary(c: Character) {
    try {
      await saveToCharacterLibrary(c);
      setLibraryStatus(`${c.name} library mein save ho gaya. Har film mein yahi chehra milega.`);
      refreshLibrary();
    } catch (e) { setLibraryStatus(String(e)); }
  }

  function useFromLibrary(c: Character) {
    setCharacters({ ...characters, [c.name]: c });
    setLibraryStatus(`${c.name} is film mein lag gaya (seed ${c.seed}).`);
  }

  async function onVoicePreview(speaker: string) {
    setPreviewBusy(speaker);
    try {
      const sample: Scene = {
        scene_number: 0, title: 'Preview', visual_prompt: '',
        dialogue: language === 'hi'
          ? 'Main wapas aaunga, ye mera vaada hai.'
          : 'I will come back. That is my promise.',
        speaker, camera_move: '', mood: 'epic', location: '', duration_seconds: 4,
      };
      const r = await generateVoice(sample, language, '', voiceMap, emotionMap[speaker] ?? 'auto');
      setVoicePreview({ ...voicePreview, [speaker]: r.audio_url });
    } catch (e) { setClipError(String(e)); }
    setPreviewBusy('');
  }

  async function onGenerateClip(i: number) {
    setClipBusy(i); setClipError('');
    try {
      const r = await generateOneScene(videoProvider, scenes[i], Object.values(characters));
      setClips({ ...clips, [i]: r });
    } catch (e) { setClipError(String(e)); }
    setClipBusy(null);
  }

  if (needsLogin === null) {
    return (
      <main className="mx-auto flex min-h-screen max-w-md flex-col items-center justify-center px-4">
        <h1 className="bg-gradient-to-r from-amber-300 via-yellow-500 to-amber-200 bg-clip-text text-4xl font-extrabold text-transparent">
          AI Video Studio
        </h1>
        <p className="mt-3 text-neutral-400">Loading KVS AI Geol...</p>
      </main>
    );
  }

  if (needsLogin && !['home','pricing','privacy','terms','refunds'].includes(view)) {
    return (
      <main className="mx-auto flex min-h-screen max-w-md flex-col items-center justify-center px-5">
        <h1 className="font-serif text-4xl font-bold">KVS AI <span className="text-amber-500">Geol</span></h1>
        <p className="mt-2 text-center text-neutral-400">{authMode==='signup' ? 'Create your account and start your first film.' : authMode==='forgot' ? 'Enter your email to reset your password.' : 'Welcome back. Sign in to continue creating.'}</p>
        {authMode==='signup' && <input className={`${inputCls} mt-6 py-3`} placeholder="Your name" value={authName} onChange={(e)=>setAuthName(e.target.value)} />}
        {authMode!=='owner' && <input type="email" className={`${inputCls} mt-3 py-3`} placeholder="Email address" value={authEmail} onChange={(e)=>setAuthEmail(e.target.value)} />}
        {authMode!=='forgot' && <input type="password" className={`${inputCls} mt-3 py-3`} placeholder="Password"
          value={password} onChange={(e) => setPassword(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter') authMode==='owner' ? onLogin() : authSubmit(); }} />}
        {loginError && <p className="mt-3 text-red-400">{loginError}</p>}
        {authMsg && <p className="mt-3 text-emerald-400">{authMsg}</p>}
        <button onClick={() => authMode==='owner' ? onLogin() : authSubmit()}
          className="mt-5 w-full rounded-full bg-amber-500 px-6 py-4 text-lg font-semibold text-black">
          {authMode==='signup' ? 'Create account' : authMode==='forgot' ? 'Send reset link' : 'Sign in'}
        </button>
        <button onClick={() => setLoginError('Google sign-in will be enabled once Google keys are added. Please use email for now.')}
          className="mt-3 w-full rounded-full border border-neutral-700 px-6 py-3 font-medium">Continue with Google</button>
        <div className="mt-6 flex gap-5 text-sm text-neutral-400">
          <button onClick={()=>setAuthMode(authMode==='signup'?'login':'signup')}>{authMode==='signup'?'Already have an account? Sign in':'New here? Create account'}</button>
          <button onClick={()=>setAuthMode('forgot')}>Forgot password?</button>
        </div>
        <button onClick={()=>setAuthMode(authMode==='owner'?'login':'owner')} className="mt-4 text-xs text-neutral-500">{authMode==='owner'?'Back to user sign in':'Owner sign in'}</button>
      </main>
    );
  }

  const dark = theme === 'dark';
  const shellCls = dark ? 'bg-[#0b0b10] text-neutral-100' : 'bg-[#faf9f6] text-neutral-900';
  const cardCls = dark ? 'border-neutral-800 bg-neutral-900/70' : 'border-neutral-200 bg-white shadow-sm';
  const mutedCls = dark ? 'text-neutral-400' : 'text-neutral-500';
  const navItems: [typeof view, string][] = [['home','Home'],['dashboard','Create'],['projects','Projects'],['research','Research'],['pricing','Pricing'],['billing','Billing'],['settings','Settings'],['admin','Admin']];
  const plans = [
    { name: 'Monthly', price: '₹199', per: '1 month', note: 'Perfect to start', save: '' },
    { name: 'Half-Yearly', price: '₹599', per: '6 months', note: 'About ₹100/month', save: 'Save 50%' },
    { name: 'Yearly', price: '₹999', per: '12 months', note: 'About ₹83/month', save: 'Best value · Save 58%' },
  ];
  const shell = (content: React.ReactNode) => (
    <div className={`min-h-screen ${shellCls} transition-colors duration-300`} style={{fontFamily:'Inter, system-ui, sans-serif'}}>
      <aside className={`fixed inset-y-0 left-0 z-30 hidden w-60 flex-col border-r p-5 lg:flex ${dark?'border-neutral-800 bg-neutral-950':'border-neutral-200 bg-white'}`}>
        <div className="font-serif text-2xl font-bold tracking-tight">KVS AI <span className="text-amber-500">Geol</span></div>
        <p className={`mt-1 text-xs ${mutedCls}`}>Generate Epic Original Legends</p>
        <nav className="mt-8 space-y-1">
          {navItems.map(([v,label]) => (
            <button key={v} onClick={() => go(v)} className={`block w-full rounded-xl px-4 py-3 text-left text-sm font-medium transition ${view===v ? 'bg-amber-500 text-black' : dark?'hover:bg-neutral-800':'hover:bg-neutral-100'}`}>{label}</button>
          ))}
        </nav>
        <div className={`mt-auto rounded-2xl border p-4 text-sm ${cardCls}`}><span className={mutedCls}>Credits</span><span className="block text-2xl font-bold">{billing?.credits ?? '—'}</span><button onClick={()=>go('billing')} className="mt-1 text-amber-500">Buy more credits</button></div>
        <button onClick={toggleTheme} className={`mt-3 rounded-xl border px-4 py-3 text-sm ${dark?'border-neutral-700':'border-neutral-300'}`}>{dark ? '☀ Light mode' : '☾ Dark mode'}</button>
      </aside>
      <header className={`sticky top-0 z-20 flex items-center justify-between border-b px-4 py-3 backdrop-blur lg:ml-60 ${dark?'border-neutral-800 bg-[#0b0b10]/85':'border-neutral-200 bg-[#faf9f6]/85'}`}>
        <div className="font-serif text-xl font-bold lg:hidden">KVS AI <span className="text-amber-500">Geol</span></div>
        <div className="hidden lg:block text-sm font-medium capitalize">{view}</div>
        <button onClick={toggleTheme} aria-label="Toggle theme" className={`rounded-full border px-4 py-2 text-sm ${dark?'border-neutral-700':'border-neutral-300'}`}>{dark ? '☀' : '☾'}</button>
      </header>
      <div className="lg:ml-60">{content}</div>
      {plusOpen && (
        <div className="fixed inset-0 z-40 bg-black/50" onClick={() => setPlusOpen(false)}>
          <div className={`absolute inset-x-4 bottom-24 mx-auto max-w-md rounded-3xl border p-3 shadow-2xl ${cardCls}`} onClick={(e)=>e.stopPropagation()}>
            {[['dashboard','🎬 Create Video','Turn an idea into a cinematic film'],['dashboard','🖼 Create Image','Start from a photo or reference'],['research','🔎 Research','Fast answers with sources'],['projects','📁 My Projects','Continue your saved work'],['pricing','⭐ Go Premium','Unlock long videos in 1080p']].map(([v,t,d]) => (
              <button key={t} onClick={() => go(v as typeof view)} className={`block w-full rounded-2xl px-4 py-3 text-left transition ${dark?'hover:bg-neutral-800':'hover:bg-neutral-100'}`}>
                <span className="block font-medium">{t}</span><span className={`block text-sm ${mutedCls}`}>{d}</span>
              </button>
            ))}
          </div>
        </div>
      )}
      <nav className={`fixed inset-x-0 bottom-0 z-30 border-t lg:hidden ${dark?'border-neutral-800 bg-neutral-950':'border-neutral-200 bg-white'}`}>
        <div className="mx-auto flex max-w-md items-end justify-around px-2 pb-2 pt-1">
          {[['home','⌂','Home'],['projects','▦','Projects']].map(([v,ic,l]) => (
            <button key={v} onClick={() => go(v as typeof view)} className={`flex flex-col items-center px-3 py-1 text-xs ${view===v?'text-amber-500':mutedCls}`}><span className="text-xl leading-none">{ic}</span>{l}</button>
          ))}
          <button onClick={() => setPlusOpen(!plusOpen)} aria-label="Create" className="-mt-6 flex h-14 w-14 items-center justify-center rounded-full bg-amber-500 text-3xl font-light text-black shadow-lg transition active:scale-95">+</button>
          {[['research','◎','Research'],['settings','⚙','Settings']].map(([v,ic,l]) => (
            <button key={v} onClick={() => go(v as typeof view)} className={`flex flex-col items-center px-3 py-1 text-xs ${view===v?'text-amber-500':mutedCls}`}><span className="text-xl leading-none">{ic}</span>{l}</button>
          ))}
        </div>
      </nav>
      {!cookieOk && <div className={`fixed inset-x-4 bottom-24 z-40 mx-auto max-w-md rounded-3xl border p-4 shadow-2xl lg:bottom-6 ${cardCls}`}>
        <p className="text-sm">We use only essential cookies to keep you signed in. No advertising trackers. <button onClick={()=>go('privacy')} className="text-amber-500 underline">Privacy Policy</button></p>
        <button onClick={()=>{ localStorage.setItem('geol_cookie','1'); setCookieOk(true); }} className="mt-3 rounded-full bg-amber-500 px-5 py-2 font-semibold text-black">Got it</button>
      </div>}
      <div className="h-24 lg:hidden" />
    </div>
  );

  if (view === 'home') return shell(
    <main className="mx-auto max-w-5xl px-5 py-14 text-center">
      <p className="text-sm font-semibold uppercase tracking-[0.25em] text-amber-500">KVS AI Geol</p>
      <h1 className="mx-auto mt-4 max-w-3xl font-serif text-5xl font-bold leading-tight sm:text-6xl">Generate Epic Original Legends</h1>
      <p className={`mx-auto mt-5 max-w-2xl text-lg ${mutedCls}`}>Turn one idea into a cinematic film — script, scenes, voice, music and final MP4, all in one place.</p>
      <div className="mt-8 flex flex-wrap justify-center gap-3">
        <button onClick={() => go('dashboard')} className="rounded-full bg-amber-500 px-8 py-4 font-semibold text-black">Start creating free</button>
        <button onClick={() => go('pricing')} className={`rounded-full border px-8 py-4 font-semibold ${dark?'border-neutral-700':'border-neutral-300'}`}>View pricing</button>
      </div>
      <div className="mt-16 grid gap-4 text-left sm:grid-cols-3">
        {[['🎬 Cinematic films','Up to 10-minute films in 1080p with consistent characters.'],['🎙 Voice & lip sync','Hindi and English voices with emotion, music and sound effects.'],['🔎 Research to story','Research any topic with sources, then turn it into a video.']].map(([t,d]) => (
          <div key={t} className={`rounded-3xl border p-6 ${cardCls}`}><h3 className="font-serif text-xl font-semibold">{t}</h3><p className={`mt-2 ${mutedCls}`}>{d}</p></div>
        ))}
      </div>
      <h2 className="mt-20 font-serif text-4xl font-bold">How it works</h2>
      <div className="mt-8 grid gap-4 text-left sm:grid-cols-3">
        {[['1. Describe your idea','Write one line — a hero, a world, a legend.'],['2. AI builds the film','Script, scenes, clips, voice and music come together.'],['3. Download & publish','Export in 1080p or vertical Shorts format.']].map(([t,d]) => (
          <div key={t} className={`rounded-3xl border p-6 ${cardCls}`}><h3 className="font-semibold">{t}</h3><p className={`mt-2 ${mutedCls}`}>{d}</p></div>
        ))}
      </div>
      <h2 className="mt-20 font-serif text-4xl font-bold">Frequently asked questions</h2>
      <div className="mx-auto mt-8 max-w-2xl space-y-3 text-left">
        {[['Is there a free plan?','Yes — create one short 20-second video free, with a small watermark.'],['Which languages are supported?','Hindi and English voices, with subtitles in both.'],['How do I pay?','UPI, cards and netbanking via Razorpay. Plans are prepaid — no auto-renewal.']].map(([q,a]) => (
          <div key={q} className={`rounded-3xl border p-5 ${cardCls}`}><p className="font-semibold">{q}</p><p className={`mt-1 ${mutedCls}`}>{a}</p></div>
        ))}
      </div>
      <footer className={`mt-20 border-t pt-8 text-sm ${dark?'border-neutral-800':''} ${mutedCls}`}>© KVS AI Geol · Generate Epic Original Legends · <button onClick={()=>go('privacy')} className="underline">Privacy Policy</button> · <button onClick={()=>go('terms')} className="underline">Terms of Service</button> · <button onClick={()=>go('refunds')} className="underline">Refund Policy</button></footer>
    </main>
  );

  if (view === 'pricing') return shell(
    <main className="mx-auto max-w-5xl px-5 py-14">
      <h1 className="text-center font-serif text-5xl font-bold">Simple, honest pricing</h1>
      <p className={`mt-3 text-center ${mutedCls}`}>Prepaid plans. No auto-renewal. Pay with UPI, cards or netbanking.</p>
      <div className="mt-10 grid gap-5 md:grid-cols-3">
        {plans.map((p, i) => (
          <div key={p.name} className={`relative rounded-3xl border p-7 ${cardCls} ${i===2?'ring-2 ring-amber-500':''}`}>
            {p.save && <span className="absolute -top-3 left-6 rounded-full bg-amber-500 px-3 py-1 text-xs font-bold text-black">{p.save}</span>}
            <h3 className="font-serif text-2xl font-semibold">{p.name}</h3>
            <p className="mt-4 text-5xl font-bold">{p.price}</p>
            <p className={mutedCls}>{p.per} · {p.note}</p>
            <ul className="mt-6 space-y-2 text-sm"><li>✓ Long videos up to 10 minutes</li><li>✓ 1080p, no watermark</li><li>✓ Research with sources</li><li>✓ Hindi & English voices</li></ul>
            <button onClick={() => buyPlan(['monthly','halfyearly','yearly'][i])} className={`mt-7 w-full rounded-full py-3 font-semibold ${i===2?'bg-amber-500 text-black':dark?'bg-neutral-800':'bg-neutral-100'}`}>Choose {p.name}</button>
          </div>
        ))}
      </div>
      <p className={`mt-8 text-center ${mutedCls}`}>Free trial: 1 short 20-second video with watermark — no card required.</p>
    </main>
  );


  const legalPages: Record<string, [string, string[]]> = {
    privacy: ['Privacy Policy', [
      'KVS AI Geol ("we", "our") respects your privacy. This policy explains what we collect, why, and the choices you have.',
      'What we collect: your name and email when you create an account; the stories, images and videos you create; payment records (amount, plan, invoice number) processed by Razorpay; and basic usage data such as credits used.',
      'What we never collect: your card, UPI or bank details (Razorpay handles payments directly), and we never sell your personal data to anyone.',
      'Your content is private by default. Uploaded images and generated videos are visible only to you, and download links require your sign-in and expire.',
      'Research history is saved only to show it back to you. You can turn off saving, or delete your history at any time in Settings.',
      'You may download all your data, delete a single project, delete all your data, or delete your account permanently from Settings > Privacy.',
      'We use only essential cookies/local storage to keep you signed in and remember your theme. No advertising trackers.',
      'Questions about privacy: contact us through the app. We respond within 7 working days.']],
    terms: ['Terms of Service', [
      'By using KVS AI Geol you agree to these terms. You must be 18 or older, or use the service with a parent or guardian.',
      'You own the videos you create. You are responsible for the stories and images you upload and must not create unlawful, hateful or infringing content.',
      'Plans are prepaid and do not auto-renew. Credits are used per generated clip as shown before generation.',
      'AI-generated output may occasionally contain errors or unexpected results. Please review your video before publishing.',
      'We may suspend accounts that abuse the service, attempt to bypass limits, or violate these terms.',
      'The service is provided "as is". Our liability is limited to the amount you paid in the last 3 months.']],
    refunds: ['Refund Policy', [
      'Plans are prepaid. If a payment succeeds but your plan does not activate, contact us within 7 days for a full refund or activation.',
      'Unused plans may be refunded within 7 days of purchase if no credits have been used.',
      'Credits already used for generation are non-refundable, because generation costs are incurred immediately.',
      'Approved refunds are returned to the original payment method within 5-7 working days via Razorpay.']],
  };
  if (view === 'privacy' || view === 'terms' || view === 'refunds') {
    const [title, paras] = legalPages[view];
    return shell(<main className="mx-auto max-w-3xl px-5 py-12">
      <h1 className="font-serif text-4xl font-bold">{title}</h1>
      <p className={`mt-2 text-sm ${mutedCls}`}>KVS AI Geol · Last updated December 2026</p>
      <div className="mt-8 space-y-5 leading-relaxed">{paras.map((para, i) => <p key={i}>{para}</p>)}</div>
    </main>);
  }


  if (view === 'admin') return shell(
    <main className="mx-auto max-w-4xl px-5 py-12">
      <h1 className="font-serif text-4xl font-bold">Admin Dashboard</h1>
      {!admin || admin.detail ? <p className={`mt-6 ${mutedCls}`}>Admin access only. Sign in with the owner password to view this page.</p> : <>
        <div className="mt-8 grid grid-cols-2 gap-4 md:grid-cols-4">
          {[['Total users', admin.total_users],['Active subscriptions', admin.active_subscriptions],
            ['Revenue', '₹' + admin.revenue_inr],['Payments', admin.payments],
            ['Generation cost today', '$' + Number(admin.generation_cost_today_usd).toFixed(2)],
            ['Daily cap', '$' + admin.daily_cap_usd],['Failed jobs', admin.failed_jobs]].map(([l,v]) => (
            <div key={String(l)} className={`rounded-3xl border p-5 ${cardCls}`}>
              <p className={`text-sm ${mutedCls}`}>{l}</p><p className="mt-1 text-3xl font-bold">{v}</p></div>
          ))}
        </div>
        <h2 className="mt-10 font-serif text-2xl font-semibold">Users</h2>
        <div className="mt-4 space-y-3">
          {(admin.users ?? []).map((u:any) => (
            <div key={u.id} className={`rounded-3xl border p-5 ${cardCls}`}>
              <p className="font-semibold">{u.name} <span className={`font-normal ${mutedCls}`}>{u.email}</span></p>
              <p className={`text-sm capitalize ${mutedCls}`}>Plan: {u.plan} · Credits: {u.credits}{u.plan_expires ? ` · Expires ${new Date(u.plan_expires).toLocaleDateString()}` : ''}</p>
              <div className="mt-3 flex flex-wrap gap-2 text-sm">
                <button onClick={()=>adminAction(u.id,{credits:100})} className="rounded-full bg-amber-500 px-4 py-2 font-semibold text-black">+100 credits</button>
                <button onClick={()=>adminAction(u.id,{extend_days:30})} className={`rounded-full border px-4 py-2 ${dark?'border-neutral-700':'border-neutral-300'}`}>Extend 30 days</button>
                <button onClick={()=>adminAction(u.id,{banned:true})} className="rounded-full border border-red-500 px-4 py-2 text-red-400">Ban</button>
                <button onClick={()=>adminAction(u.id,{banned:false})} className={`rounded-full border px-4 py-2 ${dark?'border-neutral-700':'border-neutral-300'}`}>Unban</button>
              </div>
            </div>
          ))}
        </div>
      </>}
    </main>
  );

  if (view !== 'dashboard') return shell(
    <main className="mx-auto max-w-3xl px-5 py-12">
      <h1 className="font-serif text-4xl font-bold capitalize">{view}</h1>
      {view === 'projects' && <div className="mt-8 space-y-3">{projectList.length===0 ? <div className={`rounded-3xl border p-8 text-center ${cardCls}`}><p className="text-lg font-medium">No projects yet</p><p className={mutedCls}>Your saved films will appear here.</p><button onClick={()=>go('dashboard')} className="mt-5 rounded-full bg-amber-500 px-6 py-3 font-semibold text-black">Create your first film</button></div> : projectList.map(p => <div key={p.id} className={`flex items-center justify-between rounded-3xl border p-5 ${cardCls}`}><span className="font-medium">{p.name}</span><span className={mutedCls}>{p.scene_count} scenes</span></div>)}</div>}
      {view === 'research' && <div className="mt-8 space-y-4">
        <div className={`rounded-3xl border p-5 ${cardCls}`}>
          <input className={inputCls} placeholder="Ask anything..." value={rq} onChange={(e)=>setRq(e.target.value)}
            onKeyDown={(e)=>{ if(e.key==='Enter') runResearch(); }} />
          <div className="mt-3 flex items-center justify-between">
            <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={rDeep} onChange={(e)=>setRDeep(e.target.checked)} /> Deep research</label>
            <button onClick={runResearch} disabled={rBusy} className="rounded-full bg-amber-500 px-6 py-3 font-semibold text-black disabled:opacity-50">{rBusy ? 'Searching...' : 'Research'}</button>
          </div>
          <p className={`mt-2 text-sm ${mutedCls}`}>Free plan: 3 searches per day. Premium: unlimited.</p>
        </div>
        {rAnswer && <div className={`whitespace-pre-wrap rounded-3xl border p-6 leading-relaxed ${cardCls}`}>{rAnswer}
          {rSources.length>0 && <div className="mt-5 space-y-2"><p className="font-semibold">Sources</p>
            {rSources.map((s:any,i:number)=><a key={i} href={s.url} target="_blank" rel="noreferrer" className="block text-amber-500 underline">[{i+1}] {s.title}</a>)}</div>}
          <button onClick={()=>{ setIdea(rq + ' — ' + rAnswer.slice(0,400)); go('dashboard'); }} className="mt-6 rounded-full bg-amber-500 px-6 py-3 font-semibold text-black">Turn this research into a video story</button>
        </div>}
        {rHistory.length>0 && <div><div className="flex items-center justify-between"><h2 className="font-serif text-2xl font-semibold">History</h2>
          <button onClick={async()=>{ await fetch(`${API_URL}/api/research/history`,{method:'DELETE',headers:{Authorization:`Bearer ${getToken()}`}}); setRHistory([]); }} className="text-sm text-red-400">Delete history</button></div>
          <div className="mt-3 space-y-2">{rHistory.map((h:any,i:number)=><button key={i} onClick={()=>setRq(h.query)} className={`block w-full rounded-2xl border p-4 text-left ${cardCls}`}>{h.query}</button>)}</div></div>}
      </div>}
      {view === 'billing' && <div className="mt-8 space-y-4">
        <div className={`rounded-3xl border p-6 ${cardCls}`}>
          <p className="font-medium">Current plan: <span className="capitalize">{billing?.plan ?? 'Free'}</span>{billing?.active ? ` · ${billing.days_left} days left` : ''}</p>
          <p className={`mt-2 ${mutedCls}`}>{billing?.expires ? `Expires ${new Date(billing.expires).toLocaleDateString()}` : 'Upgrade to unlock long videos, 1080p and Research.'} · Credits: {billing?.credits ?? 0}</p>
          {payMsg && <p className="mt-2 text-emerald-400">{payMsg}</p>}
          <button onClick={()=>go('pricing')} className="mt-5 rounded-full bg-amber-500 px-6 py-3 font-semibold text-black">{billing?.active ? 'Renew / Upgrade' : 'View plans'}</button>
        </div>
        <div className={`rounded-3xl border p-6 ${cardCls}`}>
          <h2 className="font-serif text-2xl font-semibold">Buy more credits</h2>
          <p className={`mt-1 ${mutedCls}`}>Each clip uses 10 credits. Test mode — no real money.</p>
          <div className="mt-4 flex flex-wrap gap-3">
            {[['pack_100','100 credits · ₹99'],['pack_500','500 credits · ₹399']].map(([k,l]) => (
              <button key={k} onClick={async () => { await fetch(`${API_URL}/api/billing/credits/buy`, {method:'POST', headers:{'Content-Type':'application/json', Authorization:`Bearer ${getToken()}`}, body: JSON.stringify({pack:k})}); const r = await fetch(`${API_URL}/api/billing/me`, {headers:{Authorization:`Bearer ${getToken()}`}}); setBilling(await r.json()); }}
                className="rounded-full bg-amber-500 px-5 py-3 font-semibold text-black">{l}</button>
            ))}
          </div>
        </div>
        <h2 className="font-serif text-2xl font-semibold">Payment history</h2>
        {(billing?.history ?? []).length===0 ? <p className={mutedCls}>No payments yet.</p> : billing.history.map((o:any) => (
          <div key={o.id} className={`flex items-center justify-between rounded-3xl border p-5 ${cardCls}`}>
            <span><span className="block font-medium capitalize">{o.plan} · ₹{o.amount_inr}</span>
            <span className={`block text-sm ${mutedCls}`}>{o.invoice_no ?? 'Pending'} · {new Date(o.created_at).toLocaleDateString()}</span></span>
            <span className={o.status==='paid'?'text-emerald-400':mutedCls}>{o.status}</span>
          </div>))}
      </div>}
      {view === 'settings' && <div className="mt-8 space-y-3">
        <h2 className="font-serif text-2xl font-semibold">Profile</h2>
        <div className={`rounded-3xl border p-5 ${cardCls}`}>
          <div className="flex items-center gap-4">
            <div className="flex h-16 w-16 items-center justify-center rounded-full bg-amber-500 font-serif text-2xl font-bold text-black">{(profile?.user?.name ?? 'K').slice(0,1).toUpperCase()}</div>
            <div><p className="font-semibold">{profile?.user?.name ?? 'Your account'}</p>
            <p className={mutedCls}>{profile?.user?.email ?? ''}</p>
            <p className={`text-sm capitalize ${mutedCls}`}>Plan: {billing?.plan ?? 'free'}{billing?.active ? ` · ${billing.days_left} days left` : ''} · Credits: {billing?.credits ?? 0}</p></div>
          </div>
          <input className={`${inputCls} mt-4`} placeholder="Your name" defaultValue={profile?.user?.name ?? ''}
            onBlur={(e)=>saveProfile({ name: e.target.value })} />
          {setMsg && <p className="mt-2 text-emerald-400">{setMsg}</p>}
        </div>
        <h2 className="pt-4 font-serif text-2xl font-semibold">Preferences</h2>
        <label className={`flex items-center justify-between rounded-3xl border p-5 ${cardCls}`}><span className="font-medium">Appearance</span>
          <button onClick={toggleTheme} className="text-amber-500">{dark ? 'Dark' : 'Light'} — tap to switch</button></label>
        <label className={`flex items-center justify-between rounded-3xl border p-5 ${cardCls}`}><span className="font-medium">Default language</span>
          <select className="rounded-lg bg-transparent" value={profile?.language ?? 'en'} onChange={(e)=>saveProfile({ language: e.target.value })}>
            <option value="en">English</option><option value="hi">Hindi</option></select></label>
        <label className={`flex items-center justify-between rounded-3xl border p-5 ${cardCls}`}><span className="font-medium">Default video style</span>
          <select className="rounded-lg bg-transparent" value={profile?.default_style ?? 'cinematic dark fantasy'} onChange={(e)=>saveProfile({ default_style: e.target.value })}>
            <option value="cinematic dark fantasy">Dark Fantasy</option><option value="cinematic">Cinematic</option>
            <option value="anime">Anime</option><option value="realistic">Realistic</option><option value="epic fantasy">Epic Fantasy</option></select></label>
        <label className={`flex items-center justify-between rounded-3xl border p-5 ${cardCls}`}><span className="font-medium">Default duration</span>
          <select className="rounded-lg bg-transparent" value={profile?.default_duration ?? 60} onChange={(e)=>saveProfile({ default_duration: Number(e.target.value) })}>
            <option value={30}>30 seconds</option><option value={60}>1 minute</option>
            <option value={300}>5 minutes</option><option value={600}>10 minutes</option></select></label>
        <label className={`flex items-center justify-between rounded-3xl border p-5 ${cardCls}`}><span className="font-medium">Email me when a video is ready</span>
          <input type="checkbox" checked={profile?.notify_email ?? true} onChange={(e)=>saveProfile({ notify_email: e.target.checked })} /></label>
        <h2 className="pt-4 font-serif text-2xl font-semibold">Account</h2>
        <button onClick={async()=>{ const cur=prompt('Current password'); if(!cur) return; const nw=prompt('New password (8+ characters)'); if(!nw) return;
            const r=await fetch(`${API_URL}/api/auth/change-password`,{method:'POST',headers:{'Content-Type':'application/json',Authorization:`Bearer ${getToken()}`},body:JSON.stringify({current_password:cur,new_password:nw})});
            const d=await r.json(); alert(d.message || d.detail || 'Done'); }}
          className={`w-full rounded-full border py-3 font-medium ${dark?'border-neutral-700':'border-neutral-300'}`}>Change password</button>
        <button onClick={async()=>{ await fetch(`${API_URL}/api/auth/logout-all`,{method:'POST',headers:{Authorization:`Bearer ${getToken()}`}}); localStorage.removeItem('studio_token'); location.reload(); }}
          className={`w-full rounded-full border py-3 font-medium ${dark?'border-neutral-700':'border-neutral-300'}`}>Sign out from all devices</button>
        <button onClick={()=>go('billing')} className="w-full rounded-full bg-amber-500 py-3 font-semibold text-black">Billing & usage</button>
        <h2 className="pt-4 font-serif text-2xl font-semibold">Privacy</h2>
        <label className={`flex items-center justify-between rounded-3xl border p-5 ${cardCls}`}><span className="font-medium">Save research history</span>
          <input type="checkbox" checked={saveHistory} onChange={(e)=>{ setSaveHistory(e.target.checked); localStorage.setItem('geol_save_history', e.target.checked?'1':'0'); }} /></label>
        <div className="flex flex-wrap gap-3">
          <button onClick={()=>go('privacy')} className={`rounded-full border px-5 py-3 ${dark?'border-neutral-700':'border-neutral-300'}`}>Privacy Policy</button>
          <button onClick={()=>go('terms')} className={`rounded-full border px-5 py-3 ${dark?'border-neutral-700':'border-neutral-300'}`}>Terms</button>
          <button onClick={()=>go('refunds')} className={`rounded-full border px-5 py-3 ${dark?'border-neutral-700':'border-neutral-300'}`}>Refunds</button>
        </div>
        <button onClick={async()=>{ const r=await fetch(`${API_URL}/api/privacy/export`,{headers:{Authorization:`Bearer ${getToken()}`}}); const d=await r.json();
            const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([JSON.stringify(d,null,2)],{type:'application/json'})); a.download='kvs-ai-geol-my-data.json'; a.click(); }}
          className={`w-full rounded-full border py-3 font-medium ${dark?'border-neutral-700':'border-neutral-300'}`}>Download my data</button>
        <button onClick={async()=>{ if(confirm('Delete all your projects and research history?')){ await fetch(`${API_URL}/api/privacy/data`,{method:'DELETE',headers:{Authorization:`Bearer ${getToken()}`}}); alert('Your data has been deleted.'); } }}
          className="w-full rounded-full border border-red-500 py-3 font-medium text-red-400">Delete all my data</button>
        <button onClick={async()=>{ const c=prompt('Type DELETE to permanently delete your account'); if(c){ const r=await fetch(`${API_URL}/api/privacy/delete-account`,{method:'POST',headers:{'Content-Type':'application/json',Authorization:`Bearer ${getToken()}`},body:JSON.stringify({confirm:c})});
            if(r.ok){ localStorage.removeItem('studio_token'); location.reload(); } else alert('Account was not deleted.'); } }}
          className="w-full rounded-full bg-red-600 py-3 font-semibold text-white">Delete my account</button>
      </div>}
    </main>
  );

  return shell(
    <main className="mx-auto min-h-screen max-w-4xl overflow-x-hidden px-4 py-8 sm:px-6 sm:py-10">
      <h1 className="bg-gradient-to-r from-amber-300 via-yellow-500 to-amber-200 bg-clip-text text-5xl font-extrabold tracking-tight text-transparent">
        KVS AI Geol
      </h1>
      <p className="mt-1 text-neutral-400">Text ya image se cinematic film — script, scenes, voice, music, SFX aur final MP4.</p>
      <p className="mt-1 text-neutral-400">
        Backend: {health ? health.status : '...'} | Database: {health?.database ?? '...'} | Redis: {health?.redis ?? '...'}
        {spend && <> | Aaj ka kharcha: ${spend.today_usd.toFixed(2)} / cap ${spend.cap_usd.toFixed(2)}</>}
      </p>

      <section className="mt-8 rounded-2xl border border-amber-900/60 bg-neutral-950 p-5 shadow-[0_0_40px_rgba(245,158,11,0.07)]">
        <h2 className="mb-1 text-xl font-semibold">Mere Projects</h2>
        <p className="text-sm text-neutral-400">Kaam save karke baad mein wahi se aage badhao. Page band ho jaye to bhi project safe rahega.</p>
        <div className="mt-3 flex gap-3">
          <input className={inputCls} placeholder="Project ka naam (jaise: The Drowned Hymn)"
            value={projectName} onChange={(e) => setProjectName(e.target.value)} />
          <button onClick={onSaveProject}
            className="whitespace-nowrap rounded-lg bg-amber-500 px-5 py-2 font-semibold text-black">
            Project save karo
          </button>
        </div>
        {projectStatus && <p className="mt-2 text-sm text-neutral-300">{projectStatus}</p>}
        {projectList.length > 0 && (
          <ul className="mt-3 space-y-2">
            {projectList.map((p) => (
              <li key={p.id} className="flex items-center justify-between rounded-lg border border-neutral-700 bg-neutral-900 px-3 py-2">
                <span className="text-neutral-200">{p.name}
                  <span className="ml-2 text-xs text-neutral-500">{p.scene_count} scenes</span>
                </span>
                <span className="flex gap-2">
                  <button onClick={() => onLoadProject(p.id)}
                    className="rounded border border-amber-500 px-3 py-1 text-sm font-semibold text-amber-400">Kholo</button>
                  <button onClick={() => duplicateProject(p.id).then(refreshProjects).catch((e) => setProjectStatus(String(e)))}
                    className="rounded border border-neutral-500 px-3 py-1 text-sm text-neutral-200">Duplicate</button>
                  <button onClick={() => onDeleteProject(p.id)}
                    className="rounded border border-red-700 px-3 py-1 text-sm text-red-400">Hatao</button>
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="mt-8 rounded-2xl border border-amber-500/50 bg-neutral-950 p-5 shadow-[0_0_50px_rgba(245,158,11,0.10)]">
        <h2 className="mb-1 text-2xl font-bold">Ek Click Mein Poori Film</h2>
        <p className="text-sm text-neutral-400">
          Neeche wale hisse mein story idea likho, yahan lambai chuno, ek button dabao —
          script, scenes, clips, voice, music sab apne aap hokar final MP4 milegi.
        </p>
        <div className="mt-3 grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div>
            <label className={labelCls}>Film ki lambai</label>
            <select className={inputCls} value={pipeDuration} onChange={(e) => setPipeDuration(Number(e.target.value))}>
              <option value={30}>30 second</option>
              <option value={60}>1 minute</option>
              <option value={300}>5 minute</option>
              <option value={600}>10 minute</option>
            </select>
          </div>
          <div>
            <label className={labelCls}>Video provider</label>
            <select className={inputCls} value={videoProvider} onChange={(e) => setVideoProvider(e.target.value)}>
              <option value="mock">Mock (free test)</option>
              <option value="kling">Kling</option>
              <option value="veo">Veo</option>
              <option value="runway">Runway</option>
              <option value="luma">Luma</option>
            </select>
          </div>
          <div className="rounded-lg border border-neutral-700 bg-neutral-900 px-3 py-2">
            <p className="text-sm text-neutral-400">Cost estimate (pehle se)</p>
            <p className="font-semibold text-amber-400">${pipeCost.toFixed(2)} — {pipeScenes} scenes</p>
            <p className="text-xs text-neutral-500">Rate approx hai. Mock hamesha free.</p>
          </div>
        </div>
        <label className="mt-3 flex items-center gap-2 text-neutral-200">
          <input type="checkbox" className="h-5 w-5" checked={pipeLipSync}
            onChange={(e) => setPipeLipSync(e.target.checked)} />
          Lip sync bhi lagao (dialogue chehre ke saath)
        </label>
        <button onClick={onStartPipeline} disabled={idea.trim().length < 3 || pipeJob?.status === 'running'}
          className="mt-4 w-full rounded-lg bg-amber-500 px-6 py-4 text-lg font-bold text-black disabled:opacity-40 sm:w-auto">
          {pipeJob?.status === 'running' ? 'Film ban rahi hai...' : 'Generate Full Video'}
        </button>
        {idea.trim().length < 3 && <p className="mt-2 text-sm text-neutral-500">Pehle neeche story idea likho.</p>}
        {pipeError && <p className="mt-2 text-red-400">{pipeError}</p>}
        {pipeJob && (
          <div className="mt-4">
            <div className="h-4 w-full overflow-hidden rounded bg-neutral-700">
              <div className="h-full bg-amber-500 transition-all" style={{ width: `${pipeJob.progress_percent}%` }} />
            </div>
            <p className="mt-1 text-neutral-200">
              {pipeJob.progress_percent}% — {pipeJob.stage}
              {pipeJob.total_scenes > 0 && ` (Scene ${pipeJob.done_scenes}/${pipeJob.total_scenes})`}
            </p>
            {pipeJob.chapters.length > 0 && (
              <p className="text-sm text-neutral-400">
                {pipeJob.title} | {pipeJob.chapters.map((c) => `Chapter ${c.chapter}: scenes ${c.scenes}`).join(' | ')}
              </p>
            )}
            {pipeJob.status === 'running' && (
              <button onClick={() => pausePipeline(pipeJob.job_id, !pipeJob.paused).then(setPipeJob)}
                className="mt-2 rounded-lg border border-amber-500 px-5 py-2 font-semibold text-amber-400">
                {pipeJob.paused ? 'Resume karo' : 'Pause karo'}
              </button>
            )}
            {pipeJob.status === 'failed' && <p className="mt-2 text-red-400">Gadbad: {pipeJob.error}</p>}
            {pipeJob.status === 'done' && pipeJob.film_url && (
              <div className="mt-3">
                <video controls className="w-full rounded-lg" src={`${API_URL}${pipeJob.film_url}`} />
                <a href={downloadHref(pipeJob.download_url)} download
                  className="mt-2 inline-block rounded-lg bg-green-600 px-6 py-3 font-bold text-white">
                  Final MP4 Download karo ({pipeJob.duration_seconds} second)
                </a>
                {pipeJob.note && <p className="mt-1 text-sm text-neutral-400">{pipeJob.note}</p>}
              </div>
            )}
          </div>
        )}
      </section>

      <section className="mt-8 rounded-2xl border border-neutral-700 bg-neutral-950 p-5">
        <h2 className="mb-4 text-xl font-semibold">1. Apni story ka idea likho</h2>
        <label className={labelCls}>Story idea</label>
        <textarea className={inputCls} rows={3} value={idea} onChange={(e) => setIdea(e.target.value)}
          placeholder="Ek machhuaara aakhri jalpari ko pakadta hai, aur ek zalim warden use lene aa jata hai..." />
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className={labelCls}>Dialogue language</label>
            <select className={inputCls} value={language} onChange={(e) => setLanguage(e.target.value)}>
              <option value="en">English</option>
              <option value="hi">Hindi</option>
            </select>
          </div>
          <div>
            <label className={labelCls}>Film ki lambai</label>
            <select className={inputCls} value={filmLength}
              onChange={(e) => {
                setFilmLength(e.target.value);
                if (e.target.value === '5') setSceneCount(38);
                if (e.target.value === '10') setSceneCount(75);
                if (e.target.value === '1') setSceneCount(8);
              }}>
              <option value="custom">Apni marzi (scenes chuno)</option>
              <option value="1">1 minute (8 scenes)</option>
              <option value="5">5 minute (38 scenes)</option>
              <option value="10">10 minute (75 scenes)</option>
            </select>
          </div>
          <div>
            <label className={labelCls}>Kitne scenes? (har scene 8 second)</label>
            <input type="number" min={1} max={120} className={inputCls} value={sceneCount}
              onChange={(e) => { setSceneCount(Number(e.target.value)); setFilmLength('custom'); }} />
          </div>
          <div>
            <label className={labelCls}>Style preset</label>
            <select className={inputCls} value={style} onChange={(e) => setStyle(e.target.value)}>
              <option value="cinematic dark fantasy">Dark Fantasy</option>
              <option value="cinematic, photorealistic, dramatic lighting">Cinematic</option>
              <option value="anime style, vibrant, detailed">Anime</option>
              <option value="realistic, natural light, documentary feel">Realistic</option>
              <option value="epic fantasy, golden light, grand scale">Epic Fantasy</option>
            </select>
          </div>
        </div>
        <button onClick={onGenerate} disabled={busy || idea.trim().length < 3}
          className="mt-5 rounded-lg bg-amber-500 px-6 py-3 font-semibold text-black disabled:opacity-40">
          {busy ? 'Script ban rahi hai...' : 'Script Banao'}
        </button>
        {error && <p className="mt-3 text-red-400">{error}</p>}
      </section>

      <section className="mt-8 rounded-2xl border border-neutral-700 bg-neutral-950 p-5">
        <h2 className="mb-1 text-xl font-semibold">Image-to-Video</h2>
        <p className="text-sm text-neutral-400">Apni photo/image do, usi se video clip banega. Provider upar scenes wale hisse se chuna jata hai (bina key ke test zoom clip).</p>
        <div className="mt-3 grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className={labelCls}>Image chuno</label>
            <input type="file" accept="image/png,image/jpeg,image/webp" className={inputCls}
              onChange={(e) => onI2vImage(e.target.files?.[0] ?? null)} />
            {i2vImage && (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={`${API_URL}${i2vImage}`} alt="uploaded" className="mt-2 w-full rounded-lg" />
            )}
          </div>
          <div>
            <label className={labelCls}>Video mein kya hoga (prompt)</label>
            <textarea className={inputCls} rows={3} value={i2vPrompt}
              onChange={(e) => setI2vPrompt(e.target.value)} />
            <label className={`${labelCls} mt-3`}>Kitne second?</label>
            <input type="number" min={1} max={30} className={inputCls} value={i2vDuration}
              onChange={(e) => setI2vDuration(Number(e.target.value))} />
          </div>
        </div>
        <button onClick={onImageToVideo} disabled={i2vBusy || !i2vImage}
          className="mt-4 rounded-lg bg-amber-500 px-6 py-3 font-semibold text-black disabled:opacity-40">
          {i2vBusy ? 'Video ban raha hai...' : 'Image se video banao'}
        </button>
        {i2vClip && (
          <div className="mt-4">
            <video controls className="w-full rounded-lg" src={`${API_URL}${i2vClip.clip_url}`} />
            <p className="mt-1 text-sm text-neutral-400">
              Provider: {i2vClip.provider} | Cost: ${i2vClip.estimated_cost_usd.toFixed(2)}
              {i2vClip.note && ` | ${i2vClip.note}`}
            </p>
            {scenes.length > 0 && (
              <div className="mt-2 flex items-center gap-3">
                <select className={inputCls} value={i2vScene} onChange={(e) => setI2vScene(Number(e.target.value))}>
                  {scenes.map((s, i) => (
                    <option key={i} value={i}>Scene {s.scene_number}: {s.title}</option>
                  ))}
                </select>
                <button onClick={assignI2vToScene}
                  className="whitespace-nowrap rounded-lg border border-amber-500 px-4 py-2 font-semibold text-amber-400">
                  Is scene mein lagao
                </button>
              </div>
            )}
          </div>
        )}
      </section>

      {scenes.length > 0 && (
        <section className="mt-8">
          <h2 className="text-xl font-semibold">2. Scenes check karo aur edit karo</h2>
          <p className="mt-1 text-sm text-neutral-400">
            Provider: {provider}{provider === 'mock' && ' (Claude key .env mein bharoge to asli script banegi)'}
            {' '}| Kul samay: {totalSeconds} second
          </p>
          <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className={labelCls}>Video provider</label>
              <select className={inputCls} value={videoProvider} onChange={(e) => setVideoProvider(e.target.value)}>
                <option value="mock">Mock (free test clip)</option>
                <option value="kling">Kling</option>
                <option value="veo">Veo</option>
                <option value="runway">Runway</option>
                <option value="luma">Luma</option>
              </select>
            </div>
            <div className="rounded-lg border border-neutral-700 bg-neutral-900 px-3 py-2">
              <p className="text-sm text-neutral-400">Cost estimate (generate se pehle)</p>
              <p className="font-semibold text-amber-400">
                {estimate ? `$${estimate.total_usd.toFixed(2)} kul (${scenes.length} scenes, $${estimate.rate_usd_per_second}/second)` : '...'}
              </p>
              <p className="text-xs text-neutral-500">Rate approx hai. Key .env mein na ho to free mock clip banega.</p>
            </div>
          </div>
          {clipError && <p className="mt-3 text-red-400">{clipError}</p>}
          <div className="mt-4 rounded-lg border border-neutral-700 bg-neutral-900 px-4 py-3">
            <button onClick={onGenerateAll} disabled={job?.status === 'running'}
              className="rounded-lg bg-amber-500 px-5 py-2 font-semibold text-black disabled:opacity-40">
              Saare scenes ka video banao
            </button>
            {job && (
              <div className="mt-3">
                <div className="h-3 w-full overflow-hidden rounded bg-neutral-700">
                  <div className="h-full bg-amber-500 transition-all" style={{ width: `${job.progress_percent}%` }} />
                </div>
                <p className="mt-1 text-sm text-neutral-300">
                  {job.progress_percent}% — {job.done}/{job.total} scenes taiyaar
                  {job.total_batches > 1 && ` | Batch ${job.current_batch}/${job.total_batches}`}
                  {job.failed > 0 && `, ${job.failed} fail`}
                  {job.status !== 'running' && ` | Kul cost: $${job.total_estimated_cost_usd.toFixed(2)}`}
                </p>
                {job.failed > 0 && job.status !== 'running' && (
                  <button onClick={onRetryFailed}
                    className="mt-2 rounded-lg border border-amber-500 px-4 py-2 font-semibold text-amber-400">
                    Sirf fail hue scenes dobara banao ({job.failed})
                  </button>
                )}
              </div>
            )}
          </div>
          <div className="mt-4 rounded-lg border border-neutral-700 bg-neutral-900 px-4 py-3">
            <p className="font-semibold">Characters — har scene mein ek jaisa chehra</p>
            <p className="text-sm text-neutral-400">
              Har character ki pehchan (locked description) likh do, seed fix rahega,
              aur chaaho to reference photo bhi lagao. Video banate waqt ye har scene mein jayega.
            </p>
            {library.length > 0 && (
              <div className="mt-3">
                <p className="text-sm font-semibold text-neutral-200">Character library (save kiye hue chehre)</p>
                <div className="mt-1 flex flex-wrap gap-2">
                  {library.map((c) => (
                    <span key={c.name} className="flex items-center gap-2 rounded-lg border border-neutral-600 px-3 py-1">
                      {c.name}
                      <button onClick={() => useFromLibrary(c)} className="text-sm font-semibold text-amber-400">Use karo</button>
                      <button onClick={() => deleteFromCharacterLibrary(c.name).then(refreshLibrary)}
                        className="text-sm text-red-400">Hatao</button>
                    </span>
                  ))}
                </div>
              </div>
            )}
            {libraryStatus && <p className="mt-2 text-sm text-neutral-300">{libraryStatus}</p>}
            {Object.values(characters).map((c) => (
              <div key={c.name} className="mt-3 rounded-lg border border-neutral-700 bg-neutral-950 p-3">
                <div className="flex items-start gap-3">
                  {c.reference_image_url && (
                    // eslint-disable-next-line @next/next/no-img-element
                    <img src={`${API_URL}${c.reference_image_url}`} alt={c.name}
                      className="h-16 w-16 rounded-lg object-cover" />
                  )}
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <p className="font-semibold text-amber-400">{c.name}</p>
                      <button onClick={() => onSaveToLibrary(c)}
                        className="rounded border border-amber-500 px-3 py-1 text-sm font-semibold text-amber-400">
                        Library mein save karo
                      </button>
                    </div>
                    <label className={labelCls}>Locked description (chehra, kapde, baal)</label>
                    <textarea className={inputCls} rows={2} value={c.locked_description}
                      placeholder="30 saal ka machhuaara, kaali daadhi, neela purana coat, baayein gaal par nishan"
                      onChange={(e) => updateCharacter(c.name, 'locked_description', e.target.value)} />
                    <div className="mt-2 grid grid-cols-1 gap-3 sm:grid-cols-2">
                      <div>
                        <label className={labelCls}>Fixed seed</label>
                        <input type="number" className={inputCls} value={c.seed}
                          onChange={(e) => updateCharacter(c.name, 'seed', Number(e.target.value))} />
                      </div>
                      <div>
                        <label className={labelCls}>Reference photo</label>
                        <input type="file" accept="image/png,image/jpeg,image/webp" className={inputCls}
                          onChange={(e) => onReferenceImage(c.name, e.target.files?.[0] ?? null)} />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
          <div className="mt-4 rounded-lg border border-neutral-700 bg-neutral-900 px-4 py-3">
            <p className="font-semibold">Voice ({language === 'hi' ? 'Hindi' : 'English'}) — har character ki alag awaaz</p>
            <p className="text-sm text-neutral-400">
              ElevenLabs voice id ho to character ke saamne bhar do, warna khaali chhodo.
              Key .env mein na ho to test awaaz lagegi.
            </p>
            {Array.from(new Set(scenes.map((s) => s.speaker))).map((speaker) => (
              <div key={speaker} className="mt-3 rounded-lg border border-neutral-700 bg-neutral-950 p-3">
                <span className="font-semibold text-neutral-200">{speaker}</span>
                <div className="mt-2 grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <input className={inputCls} placeholder="ElevenLabs voice id (optional)"
                    value={voiceMap[speaker] ?? ''}
                    onChange={(e) => setVoiceMap({ ...voiceMap, [speaker]: e.target.value })} />
                  <select className={inputCls} value={emotionMap[speaker] ?? 'auto'}
                    onChange={(e) => setEmotionMap({ ...emotionMap, [speaker]: e.target.value })}>
                    <option value="auto">Emotion: Auto (scene ke mood se)</option>
                    <option value="neutral">Neutral</option>
                    <option value="happy">Khush</option>
                    <option value="sad">Udaas</option>
                    <option value="angry">Gussa</option>
                    <option value="fearful">Dara hua</option>
                    <option value="epic">Epic / veerta</option>
                    <option value="whisper">Dheere / rahasya</option>
                  </select>
                </div>
                <button onClick={() => onVoicePreview(speaker)} disabled={previewBusy === speaker}
                  className="mt-2 rounded-lg border border-amber-500 px-4 py-2 font-semibold text-amber-400 disabled:opacity-40">
                  {previewBusy === speaker ? 'Awaaz ban rahi hai...' : 'Voice preview suno'}
                </button>
                {voicePreview[speaker] && (
                  <audio controls autoPlay className="mt-2 w-full" src={`${API_URL}${voicePreview[speaker]}`} />
                )}
              </div>
            ))}
            <button onClick={onGenerateVoices} disabled={voiceBusy}
              className="mt-3 rounded-lg bg-amber-500 px-5 py-2 font-semibold text-black disabled:opacity-40">
              {voiceBusy ? 'Voice ban rahi hai...' : 'Saare scenes mein voice lagao'}
            </button>
            {voiceStatus && <p className="mt-2 text-sm text-neutral-300">{voiceStatus}</p>}
          </div>
          <div className="mt-4 rounded-lg border border-neutral-700 bg-neutral-900 px-4 py-3">
            <p className="font-semibold">Sound effects (har scene)</p>
            <p className="text-sm text-neutral-400">
              Auto rakho to scene dekh kar khud chunega (samundar, baarish, aag...),
              ya har scene ke card mein apni pasand chuno.
            </p>
            <button onClick={onGenerateSfxAll} disabled={sfxBusy}
              className="mt-2 rounded-lg bg-amber-500 px-5 py-2 font-semibold text-black disabled:opacity-40">
              {sfxBusy ? 'SFX lag raha hai...' : 'Saare scenes mein sound effects lagao'}
            </button>
            {sfxStatus && <p className="mt-2 text-sm text-neutral-300">{sfxStatus}</p>}
          </div>
          <div className="mt-4 rounded-lg border border-neutral-700 bg-neutral-900 px-4 py-3">
            <p className="font-semibold">Lip sync</p>
            <p className="text-sm text-neutral-400">
              Pehle voice lagao, phir lip sync dabao — dialogue clip ke saath jud jayega.
              Asli honth hilane ke liye lip-sync API key lagegi; abhi test mode mein captions dikhenge.
            </p>
            <button onClick={onLipSyncAll} disabled={lipsyncBusy || Object.keys(clips).length === 0}
              className="mt-2 rounded-lg bg-amber-500 px-5 py-2 font-semibold text-black disabled:opacity-40">
              {lipsyncBusy ? 'Lip sync lag raha hai...' : 'Saare scenes par lip sync lagao'}
            </button>
            {lipsyncStatus && <p className="mt-2 text-sm text-neutral-300">{lipsyncStatus}</p>}
          </div>
          {Object.keys(clips).length > 0 && (
            <div className="mt-4 rounded-lg border border-neutral-700 bg-neutral-900 px-4 py-3">
              <p className="font-semibold">Timeline editor</p>
              <p className="text-sm text-neutral-400">Scene par click karke chuno, phir use dobara banao ya aage-peeche karo. Order badalne ke baad film dobara jodni hogi.</p>
              <div className="mt-3 flex gap-2 overflow-x-auto pb-2">
                {scenes.map((s, i) => (
                  <button key={i} onClick={() => setSelectedScene(i)}
                    className={`w-32 shrink-0 rounded-lg border p-1 text-left ${selectedScene === i ? 'border-amber-400' : 'border-neutral-700'}`}>
                    {clips[i] ? (
                      <video muted preload="metadata" className="h-16 w-full rounded object-cover"
                        src={`${API_URL}${clips[i].clip_url}`} />
                    ) : (
                      <div className="flex h-16 w-full items-center justify-center rounded bg-neutral-800 text-xs text-neutral-400">clip nahi</div>
                    )}
                    <span className="mt-1 block truncate text-xs text-neutral-200">{s.scene_number}. {s.title}</span>
                    <span className="block text-xs text-neutral-500">{s.duration_seconds} second</span>
                  </button>
                ))}
              </div>
              <div className="mt-2 flex flex-wrap gap-2">
                <button onClick={() => onGenerateClip(selectedScene)} disabled={clipBusy !== null}
                  className="rounded-lg bg-amber-500 px-4 py-2 font-semibold text-black disabled:opacity-40">
                  {clipBusy === selectedScene ? 'Ban raha hai...' : `Scene ${selectedScene + 1} dobara banao`}
                </button>
                <button onClick={() => moveSceneInTimeline(selectedScene, -1)}
                  className="rounded-lg border border-neutral-600 px-4 py-2">← Pehle lao</button>
                <button onClick={() => moveSceneInTimeline(selectedScene, 1)}
                  className="rounded-lg border border-neutral-600 px-4 py-2">Baad mein le jao →</button>
              </div>
              {film && (
                <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <label className="text-sm text-neutral-300">
                    Film ki kul awaaz: {Math.round(finalVolume * 100)}%
                    <input type="range" min={0} max={2} step={0.1} className="w-full"
                      value={finalVolume} onChange={(e) => setFinalVolume(Number(e.target.value))} />
                  </label>
                  <button onClick={onAdjustFinalVolume}
                    className="self-end rounded-lg border border-amber-500 px-4 py-2 font-semibold text-amber-400">
                    Awaaz itni kar do
                  </button>
                </div>
              )}
              <p className="mt-2 text-sm text-neutral-500">Music badalna ho to neeche film preview mein naya mood chun kar phir se Music lagao dabao — purana music hat kar naya lagega.</p>
            </div>
          )}
          {Object.keys(clips).length === scenes.length && scenes.length > 0 && (
            <div className="mt-4 rounded-lg border border-neutral-700 bg-neutral-900 px-4 py-3">
              <div className="mb-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
                <label className="text-sm text-neutral-300">
                  Clips ke beech crossfade: {crossfade} second
                  <input type="range" min={0} max={2} step={0.25} className="w-full"
                    value={crossfade} onChange={(e) => setCrossfade(Number(e.target.value))} />
                </label>
                <div>
                  <label className={labelCls}>Color look (poori film ek jaisi)</label>
                  <select className={inputCls} value={colorLook} onChange={(e) => setColorLook(e.target.value)}>
                    <option value="none">Koi nahi</option>
                    <option value="cinematic">Cinematic</option>
                    <option value="dark_fantasy">Dark Fantasy</option>
                    <option value="anime">Anime</option>
                    <option value="realistic">Realistic</option>
                  </select>
                </div>
              </div>
              <button onClick={onJoin} disabled={joinBusy}
                className="rounded-lg bg-amber-500 px-5 py-2 font-semibold text-black disabled:opacity-40">
                {joinBusy ? 'Film jud rahi hai...' : 'Saare clips jodkar film banao'}
              </button>
              {film && (
                <div className="mt-3">
                  <p className="mb-2 font-semibold">Film preview ({film.clip_count} clips, {film.duration_seconds} second)</p>
                  <video controls className="w-full rounded-lg" src={`${API_URL}${film.film_url}`} />
                  <a href={`${API_URL}/api/video/download/${film.film_url.split('/').pop()}`}
                    download className="mt-2 inline-block rounded-lg border border-green-600 px-5 py-2 font-semibold text-green-400">
                    Ye film download karo
                  </a>
                  <div className="mt-3 rounded-lg border border-neutral-700 bg-neutral-950 px-4 py-3">
                    <p className="font-semibold">Background music</p>
                    <p className="text-sm text-neutral-400">Dialogue aate hi music apne aap dheema ho jayega (auto-ducking).</p>
                    <div className="mt-2 grid grid-cols-1 gap-3 sm:grid-cols-2">
                      <select className={inputCls} value={musicMood} onChange={(e) => setMusicMood(e.target.value)}>
                        <option value="epic">Epic</option>
                        <option value="dark">Dark</option>
                        <option value="emotional">Emotional</option>
                        <option value="hopeful">Hopeful</option>
                        <option value="tense">Tense</option>
                      </select>
                      <label className="text-sm text-neutral-300">
                        Music volume: {Math.round(musicVolume * 100)}%
                        <input type="range" min={0} max={1} step={0.05} className="w-full"
                          value={musicVolume} onChange={(e) => setMusicVolume(Number(e.target.value))} />
                      </label>
                    </div>
                    <button onClick={onAttachMusic} disabled={musicBusy}
                      className="mt-2 rounded-lg bg-amber-500 px-5 py-2 font-semibold text-black disabled:opacity-40">
                      {musicBusy ? 'Music lag raha hai...' : 'Music lagao'}
                    </button>
                    {music && <p className="mt-2 text-sm text-neutral-300">Music lag gaya ({music.mood}). {music.note}</p>}
                  </div>
                  <div className="mt-3 flex flex-wrap items-center gap-4">
                    <label className="flex items-center gap-2 text-neutral-200">
                      <input type="checkbox" className="h-5 w-5" checked={burnSubtitles}
                        onChange={(e) => setBurnSubtitles(e.target.checked)} />
                      Subtitles film par lagao (Hindi/English)
                    </label>
                    <button onClick={async () => {
                        try { setSubtitlesUrl((await makeSubtitles(scenes)).subtitles_url); }
                        catch (e) { setClipError(String(e)); }
                      }} className="rounded-lg border border-neutral-600 px-4 py-2 text-sm">
                      SRT subtitles banao
                    </button>
                    {subtitlesUrl && (
                      <a href={`${API_URL}${subtitlesUrl}`} download className="text-green-400 underline">SRT download</a>
                    )}
                    <button onClick={async () => {
                        try { setThumbnailUrl(await makeThumbnail(film.film_url, title || 'AI Video Studio')); }
                        catch (e) { setClipError(String(e)); }
                      }} className="rounded-lg border border-amber-500 px-4 py-2 text-sm font-semibold text-amber-400">
                      Thumbnail banao
                    </button>
                  </div>
                  {thumbnailUrl && (
                    <div className="mt-3">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img src={`${API_URL}${thumbnailUrl}`} alt="thumbnail" className="w-full max-w-md rounded-lg" />
                      <a href={`${API_URL}${thumbnailUrl}`} download
                        className="mt-1 inline-block text-green-400 underline">Thumbnail download</a>
                    </div>
                  )}
                  <div className="mt-3 flex flex-wrap gap-3">
                    <button onClick={async () => {
                        try { setVertical(await exportVertical(film.film_url, title || 'AI Video Studio Film')); }
                        catch (e) { setClipError(String(e)); }
                      }} className="rounded-lg border border-amber-500 px-4 py-2 font-semibold text-amber-400">
                      Vertical 9:16 banao (Shorts/Reels)
                    </button>
                    <button onClick={async () => {
                        try {
                          const urls = scenes.map((_, i) => clips[i]?.clip_url).filter(Boolean) as string[];
                          setZipResult(await zipClips(urls));
                        } catch (e) { setClipError(String(e)); }
                      }} className="rounded-lg border border-neutral-500 px-4 py-2 font-semibold text-neutral-200">
                      Saare clips ka zip download
                    </button>
                  </div>
                  {vertical && (
                    <div className="mt-3">
                      <video controls className="mx-auto w-full max-w-[270px] rounded-lg" src={`${API_URL}${vertical.export_url}`} />
                      <a href={downloadHref(vertical.download_url)} download
                        className="mt-1 inline-block text-green-400 underline">
                        Vertical MP4 download ({vertical.resolution}, {vertical.size_mb} MB)
                      </a>
                    </div>
                  )}
                  {zipResult && (
                    <p className="mt-2">
                      <a href={downloadHref(zipResult.download_url)} download className="text-green-400 underline">
                        Zip download karo ({zipResult.clip_count} clips, {zipResult.size_mb} MB)
                      </a>
                    </p>
                  )}
                  <button onClick={onExport} disabled={exportBusy}
                    className="mt-3 rounded-lg bg-amber-500 px-5 py-2 font-semibold text-black disabled:opacity-40">
                    {exportBusy ? 'Final MP4 ban rahi hai...' : 'Final MP4 export karo (1080p)'}
                  </button>
                  {exported && (
                    <div className="mt-3 rounded-lg border border-green-700 bg-neutral-950 px-4 py-3">
                      <p className="font-semibold text-green-400">Export taiyaar hai</p>
                      <p className="text-sm text-neutral-300">
                        {exported.filename} | {exported.resolution} | {exported.video_codec} + {exported.audio_codec}
                        {' '}| {exported.duration_seconds} second | {exported.size_mb} MB
                      </p>
                      <a href={downloadHref(exported.download_url)} download={exported.filename}
                        className="mt-2 inline-block rounded-lg bg-green-600 px-5 py-2 font-semibold text-white">
                        MP4 Download karo
                      </a>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
          <label className={`${labelCls} mt-4`}>Film title</label>
          <input className={inputCls} value={title} onChange={(e) => setTitle(e.target.value)} />
          <div className="mt-5 space-y-5">
            {scenes.map((s, i) => (
              <div key={i} className="rounded-2xl border border-neutral-700 bg-neutral-950 p-5">
                <div className="mb-3 flex items-center justify-between">
                  <span className="font-semibold text-amber-400">Scene {s.scene_number}
                    {job?.scenes[i] && <span className="ml-2 text-sm text-neutral-300">
                      [{job.scenes[i].status}{job.scenes[i].status === 'failed' && `: ${job.scenes[i].error}`}]
                    </span>}
                  </span>
                  <div className="space-x-2 text-sm">
                    <button onClick={() => move(i, -1)} className="rounded border border-neutral-600 px-2 py-1">Upar</button>
                    <button onClick={() => move(i, 1)} className="rounded border border-neutral-600 px-2 py-1">Neeche</button>
                    <button onClick={() => remove(i)} className="rounded border border-red-700 px-2 py-1 text-red-400">Hatao</button>
                  </div>
                </div>
                <label className={labelCls}>Scene title</label>
                <input className={inputCls} value={s.title} onChange={(e) => update(i, 'title', e.target.value)} />
                <label className={`${labelCls} mt-3`}>Visual prompt (video banane ke liye)</label>
                <textarea className={inputCls} rows={3} value={s.visual_prompt}
                  onChange={(e) => update(i, 'visual_prompt', e.target.value)} />
                <div className="mt-3 grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div>
                    <label className={labelCls}>Kaun bolega</label>
                    <input className={inputCls} value={s.speaker} onChange={(e) => update(i, 'speaker', e.target.value)} />
                  </div>
                  <div>
                    <label className={labelCls}>Jagah (location)</label>
                    <input className={inputCls} value={s.location} onChange={(e) => update(i, 'location', e.target.value)} />
                  </div>
                </div>
                <label className={`${labelCls} mt-3`}>Dialogue</label>
                <textarea className={inputCls} rows={2} value={s.dialogue}
                  onChange={(e) => update(i, 'dialogue', e.target.value)} />
                <div className="mt-3 grid grid-cols-1 gap-4 sm:grid-cols-3">
                  <div>
                    <label className={labelCls}>Camera move</label>
                    <input className={inputCls} value={s.camera_move} onChange={(e) => update(i, 'camera_move', e.target.value)} />
                  </div>
                  <div>
                    <label className={labelCls}>Mood</label>
                    <input className={inputCls} value={s.mood} onChange={(e) => update(i, 'mood', e.target.value)} />
                  </div>
                  <div>
                    <label className={labelCls}>Seconds</label>
                    <input type="number" min={3} max={30} className={inputCls} value={s.duration_seconds}
                      onChange={(e) => update(i, 'duration_seconds', Number(e.target.value))} />
                  </div>
                </div>
                <label className={`${labelCls} mt-3`}>Sound effect</label>
                <select className={inputCls} value={sfxChoice[i] ?? 'auto'}
                  onChange={(e) => setSfxChoice({ ...sfxChoice, [i]: e.target.value })}>
                  <option value="auto">Auto (scene dekh kar)</option>
                  <option value="ocean">Samundar ki lehrein</option>
                  <option value="rain">Baarish</option>
                  <option value="wind">Hawa</option>
                  <option value="thunder">Bijli / garaj</option>
                  <option value="fire">Aag</option>
                  <option value="sword">Talwaar</option>
                  <option value="magic">Jaadu</option>
                  <option value="none">Koi nahi</option>
                </select>
                {sfxResults[i] && sfxResults[i].audio_url && (
                  <div className="mt-2">
                    <audio controls className="w-full" src={`${API_URL}${sfxResults[i].audio_url}`} />
                    <p className="text-sm text-neutral-400">Laga hua SFX: {sfxResults[i].sfx_type}</p>
                  </div>
                )}
                <button onClick={() => onGenerateClip(i)} disabled={clipBusy !== null}
                  className="mt-4 rounded-lg bg-amber-500 px-4 py-2 font-semibold text-black disabled:opacity-40">
                  {clipBusy === i ? 'Video ban raha hai...' : 'Is scene ka video banao'}
                </button>
                {clips[i] && (
                  <div className="mt-3">
                    <video controls className="w-full rounded-lg" src={`${API_URL}${clips[i].clip_url}`} />
                    <p className="mt-1 text-sm text-neutral-400">
                      Provider: {clips[i].provider} | Cost: ${clips[i].estimated_cost_usd.toFixed(2)}
                      {' '}| <a className="text-green-400 underline" download
                        href={`${API_URL}/api/video/download/${clips[i].clip_url.split('/').pop()}`}>Clip download</a>
                      {clips[i].note && ` | ${clips[i].note}`}
                    </p>
                    {voices[i] && (
                      <div className="mt-2">
                        <audio controls className="w-full" src={`${API_URL}${voices[i].audio_url}`} />
                        <p className="text-sm text-neutral-400">
                          Voice: {voices[i].speaker} ({voices[i].provider}){voices[i].note && ` | ${voices[i].note}`}
                        </p>
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
          <button onClick={add} className="mt-5 rounded-lg border border-neutral-600 px-5 py-2">+ Scene jodo</button>
          <p className="mt-4 text-sm text-neutral-500">Saare 15 steps poore. Ab API keys bhar kar asli film banao.</p>
        </section>
      )}
    </main>
  );
}
