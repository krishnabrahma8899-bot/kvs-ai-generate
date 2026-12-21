export function getToken(): string {
  return typeof window !== 'undefined' ? localStorage.getItem('studio_token') ?? '' : '';
}
export function setToken(token: string) {
  if (typeof window !== 'undefined') localStorage.setItem('studio_token', token);
}

async function authFetch(url: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  const token = getToken();
  if (token) headers.set('Authorization', `Bearer ${token}`);
  const res = await fetch(url, { ...init, headers });
  if (res.status === 401 && token && typeof window !== 'undefined') {
    // Sirf purana/galata token ho tabhi login par bhejo.
    // Bina token ke reload karne se page baar-baar jhapakta hai.
    localStorage.removeItem('studio_token');
    window.location.reload();
  }
  return res;
}

export async function friendlyError(res: Response): Promise<string> {
  try {
    const data = await res.json();
    if (data?.detail) return String(data.detail);
  } catch { /* ignore */ }
  return `Something went wrong (error ${res.status}). Please try again.`;
}

export const API_URL =
  process.env.NEXT_PUBLIC_API_URL ??
  (typeof window !== 'undefined' && window.location.hostname !== 'localhost'
    ? ''
    : 'http://localhost:8000');

export type Health = { status: string; app: string; database: string; redis: string };

export async function fetchHealth(): Promise<Health> {
  const res = await authFetch(`${API_URL}/health`, { cache: 'no-store' });
  if (!res.ok) throw new Error(`Backend error: ${res.status}`);
  return res.json();
}

export type Scene = {
  scene_number: number;
  title: string;
  visual_prompt: string;
  dialogue: string;
  speaker: string;
  camera_move: string;
  mood: string;
  location: string;
  duration_seconds: number;
};

export type ScriptResult = { title: string; language: string; provider: string; scenes: Scene[] };

export async function generateScript(body: {
  idea: string; language: string; scene_count: number; style: string;
}): Promise<ScriptResult> {
  const res = await authFetch(`${API_URL}/api/scripts/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`Script error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type Estimate = {
  provider: string; rate_usd_per_second: number; duration_seconds: number;
  scene_count: number; total_usd: number; note: string;
};

export async function fetchEstimate(provider: string, duration: number, count: number): Promise<Estimate> {
  const res = await authFetch(`${API_URL}/api/video/estimate`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ provider, duration_seconds: duration, scene_count: count }),
  });
  if (!res.ok) throw new Error(`Estimate error: ${res.status}`);
  return res.json();
}

export type ClipResult = {
  provider: string; requested_provider: string; clip_url: string;
  duration_seconds: number; estimated_cost_usd: number; note: string;
};

export async function generateOneScene(provider: string, scene: Scene, characters: Character[] = []): Promise<ClipResult> {
  const res = await authFetch(`${API_URL}/api/video/generate-one`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ provider, scene, characters }),
  });
  if (!res.ok) throw new Error(`Video error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type JobScene = {
  scene_number: number; status: string; clip_url: string; provider: string;
  note: string; error: string; attempts: number; estimated_cost_usd: number;
};
export type Job = {
  job_id: string; requested_provider: string; status: string; total: number;
  done: number; failed: number; progress_percent: number;
  current_batch: number; total_batches: number;
  total_estimated_cost_usd: number; scenes: JobScene[];
};

export async function generateAllScenes(provider: string, scenes: Scene[], characters: Character[] = []): Promise<Job> {
  const res = await authFetch(`${API_URL}/api/video/generate-all`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ provider, scenes, characters, batch_size: 10 }),
  });
  if (!res.ok) throw new Error(`Generate-all error: ${res.status} ${await res.text()}`);
  return res.json();
}

export async function fetchJob(jobId: string): Promise<Job> {
  const res = await authFetch(`${API_URL}/api/video/jobs/${jobId}`, { cache: 'no-store' });
  if (!res.ok) throw new Error(`Job error: ${res.status}`);
  return res.json();
}

export async function retryFailed(jobId: string): Promise<Job> {
  const res = await authFetch(`${API_URL}/api/video/jobs/${jobId}/retry-failed`, { method: 'POST' });
  if (!res.ok) throw new Error(`Retry error: ${res.status}`);
  return res.json();
}

export type JoinResult = { film_url: string; duration_seconds: number; clip_count: number };

export async function joinClips(clipUrls: string[], crossfade = 0, colorLook = 'none'): Promise<JoinResult> {
  const res = await authFetch(`${API_URL}/api/video/join`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ clip_urls: clipUrls, crossfade_seconds: crossfade, color_look: colorLook }),
  });
  if (!res.ok) throw new Error(`Join error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type VoiceResult = {
  provider: string; speaker: string; voice: string; audio_url: string;
  voiced_clip_url: string; duration_seconds: number; note: string;
};

export async function generateVoice(
  scene: Scene, language: string, clipUrl: string, voiceMap: Record<string, string>,
  emotion: string = 'auto',
): Promise<VoiceResult> {
  const res = await authFetch(`${API_URL}/api/voice/generate`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ scene, language, clip_url: clipUrl, voice_map: voiceMap, emotion }),
  });
  if (!res.ok) throw new Error(`Voice error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type ExportResult = {
  export_url: string; download_url: string; filename: string;
  duration_seconds: number; size_mb: number; resolution: string;
  video_codec: string; audio_codec: string;
};

export async function exportFilm(filmUrl: string, title: string, subtitlesUrl = '', burnSubtitles = false): Promise<ExportResult> {
  const res = await authFetch(`${API_URL}/api/video/export`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ film_url: filmUrl, title, subtitles_url: subtitlesUrl, burn_subtitles: burnSubtitles }),
  });
  if (!res.ok) throw new Error(`Export error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type MusicResult = {
  provider: string; mood: string; music_url: string;
  film_with_music_url: string; duration_seconds: number; note: string;
};

export async function attachMusic(filmUrl: string, mood: string, volume: number): Promise<MusicResult> {
  const res = await authFetch(`${API_URL}/api/music/attach`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ film_url: filmUrl, mood, volume }),
  });
  if (!res.ok) throw new Error(`Music error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type SfxResult = {
  provider: string; sfx_type: string; audio_url: string;
  clip_with_sfx_url: string; note: string;
};

export async function generateSfx(scene: Scene, sfxType: string, clipUrl: string): Promise<SfxResult> {
  const res = await authFetch(`${API_URL}/api/sfx/generate`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ scene, sfx_type: sfxType, clip_url: clipUrl }),
  });
  if (!res.ok) throw new Error(`SFX error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type Character = {
  name: string; locked_description: string; seed: number; reference_image_url: string;
};

export async function uploadReferenceImage(file: File): Promise<string> {
  const form = new FormData();
  form.append('file', file);
  const res = await authFetch(`${API_URL}/api/characters/reference-image`, { method: 'POST', body: form });
  if (!res.ok) throw new Error(`Upload error: ${res.status} ${await res.text()}`);
  return (await res.json()).reference_image_url;
}

export async function uploadImage(file: File): Promise<string> {
  const form = new FormData();
  form.append('file', file);
  const res = await authFetch(`${API_URL}/api/video/upload-image`, { method: 'POST', body: form });
  if (!res.ok) throw new Error(`Upload error: ${res.status} ${await res.text()}`);
  return (await res.json()).image_url;
}

export async function imageToVideo(
  provider: string, imageUrl: string, prompt: string, duration: number,
): Promise<ClipResult> {
  const res = await authFetch(`${API_URL}/api/video/image-to-video`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ provider, image_url: imageUrl, prompt, duration_seconds: duration }),
  });
  if (!res.ok) throw new Error(`Image-to-video error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type LipSyncResult = { provider: string; clip_url: string; note: string };

export async function applyLipSync(
  clipUrl: string, audioUrl: string, dialogue: string, speaker: string,
): Promise<LipSyncResult> {
  const res = await authFetch(`${API_URL}/api/lipsync/apply`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ clip_url: clipUrl, audio_url: audioUrl, dialogue, speaker }),
  });
  if (!res.ok) throw new Error(`Lip sync error: ${res.status} ${await res.text()}`);
  return res.json();
}

export async function adjustVolume(filmUrl: string, volume: number): Promise<JoinResult> {
  const res = await authFetch(`${API_URL}/api/video/adjust-volume`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ film_url: filmUrl, volume }),
  });
  if (!res.ok) throw new Error(`Volume error: ${res.status} ${await res.text()}`);
  return res.json();
}

export type ProjectSummary = { id: string; name: string; updated_at: string; scene_count: number };
export type ProjectDetail = ProjectSummary & { data: Record<string, unknown> };

export async function listProjects(): Promise<ProjectSummary[]> {
  const res = await authFetch(`${API_URL}/api/projects`, { cache: 'no-store' });
  if (!res.ok) throw new Error(`Projects error: ${res.status}`);
  return res.json();
}

export async function saveProject(name: string, data: Record<string, unknown>, id?: string): Promise<ProjectDetail> {
  const res = await authFetch(id ? `${API_URL}/api/projects/${id}` : `${API_URL}/api/projects`, {
    method: id ? 'PUT' : 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, data }),
  });
  if (!res.ok) throw new Error(`Save error: ${res.status} ${await res.text()}`);
  return res.json();
}

export async function loadProject(id: string): Promise<ProjectDetail> {
  const res = await authFetch(`${API_URL}/api/projects/${id}`, { cache: 'no-store' });
  if (!res.ok) throw new Error(`Load error: ${res.status}`);
  return res.json();
}

export async function deleteProject(id: string): Promise<void> {
  const res = await authFetch(`${API_URL}/api/projects/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error(`Delete error: ${res.status}`);
}


export async function login(password: string): Promise<string> {
  const res = await fetch(`${API_URL}/api/auth/login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ password }),
  });
  if (!res.ok) throw new Error(await friendlyError(res));
  const data = await res.json();
  setToken(data.token);
  return data.token;
}

export async function loginRequired(): Promise<boolean> {
  try {
    const res = await fetch(`${API_URL}/api/auth/status`);
    return Boolean((await res.json()).login_required);
  } catch { return false; }
}

export async function fetchSpend(): Promise<{ today_usd: number; cap_usd: number }> {
  const res = await authFetch(`${API_URL}/api/spend`);
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export type PipelineJob = {
  job_id: string; status: string; paused: boolean; stage: string; title: string;
  chapters: { chapter: number; scenes: string; title: string }[];
  done_scenes: number; total_scenes: number; progress_percent: number;
  film_url: string; download_url: string; duration_seconds: number;
  error: string; note: string;
};

export async function startPipeline(body: Record<string, unknown>): Promise<{ job_id: string; scene_count: number; estimated_cost_usd: number }> {
  const res = await authFetch(`${API_URL}/api/pipeline/start`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export async function fetchPipeline(jobId: string): Promise<PipelineJob> {
  const res = await authFetch(`${API_URL}/api/pipeline/${jobId}`);
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export async function pausePipeline(jobId: string, pause: boolean): Promise<PipelineJob> {
  const res = await authFetch(`${API_URL}/api/pipeline/${jobId}/${pause ? 'pause' : 'resume'}`, { method: 'POST' });
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export async function listCharacterLibrary(): Promise<Character[]> {
  const res = await authFetch(`${API_URL}/api/characters/library`);
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export async function saveToCharacterLibrary(character: Character): Promise<Character> {
  const res = await authFetch(`${API_URL}/api/characters/library`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(character),
  });
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export async function deleteFromCharacterLibrary(name: string): Promise<void> {
  const res = await authFetch(`${API_URL}/api/characters/library/${encodeURIComponent(name)}`, { method: 'DELETE' });
  if (!res.ok) throw new Error(await friendlyError(res));
}

export async function makeSubtitles(scenes: Scene[]): Promise<{ subtitles_url: string; lines: number }> {
  const res = await authFetch(`${API_URL}/api/video/subtitles`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ scenes: scenes.map((s) => ({
      dialogue: s.dialogue, speaker: s.speaker, duration_seconds: s.duration_seconds })) }),
  });
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export async function makeThumbnail(filmUrl: string, title: string): Promise<string> {
  const res = await authFetch(`${API_URL}/api/video/thumbnail`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ film_url: filmUrl, title }),
  });
  if (!res.ok) throw new Error(await friendlyError(res));
  return (await res.json()).thumbnail_url;
}

export async function duplicateProject(id: string): Promise<ProjectDetail> {
  const res = await authFetch(`${API_URL}/api/projects/${id}/duplicate`, { method: 'POST' });
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export async function exportVertical(filmUrl: string, title: string): Promise<ExportResult> {
  const res = await authFetch(`${API_URL}/api/video/export-vertical`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ film_url: filmUrl, title }),
  });
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}

export async function zipClips(clipUrls: string[]): Promise<{ download_url: string; clip_count: number; size_mb: number }> {
  const res = await authFetch(`${API_URL}/api/video/zip-clips`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ clip_urls: clipUrls }),
  });
  if (!res.ok) throw new Error(await friendlyError(res));
  return res.json();
}


export function downloadHref(path: string): string {
  const token = typeof window !== 'undefined' ? localStorage.getItem('avs_token') || '' : '';
  return `${API_URL}${path}${path.includes('?') ? '&' : '?'}token=${token}`;
}
