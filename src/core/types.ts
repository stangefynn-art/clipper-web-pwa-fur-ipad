/** Gemeinsame Datenformate. Feldnamen in snake_case, damit das Desktop-Tool sie direkt lesen kann. */
export const FORMAT_VERSION = 1;

export interface Word { w: string; s: number; e: number }
export interface Segment { id: number; start: number; end: number; text: string; words: Word[] }
export interface Transcript { version: number; language: string; duration: number; model: string; source: string; segments: Segment[] }

export interface Signals {
  version: number; interval: number; start: number;
  loudness_db: number[]; jump_db: number[]; speech: number[]; words_per_sec: number[]; pause: number[]; laugh: number[];
  scene?: number[]; chat?: number[];
}
export interface Meta {
  version: number; name: string; size: number; duration: number; width: number; height: number; fps: number;
  video_codec: string | null; audio_codec: string | null; range: [number, number]; created_at: string; source_url?: string; campaign_id?: string;
}

export const SCORE_KEYS = ['hook', 'punchline', 'clarity', 'emotion', 'shareability'] as const;
export type ScoreKey = typeof SCORE_KEYS[number];
export interface Candidate {
  id: string; start: number; end: number; category: string; hook: string; punchline: string; punchline_t: number;
  standalone: boolean; standalone_reason: string; scores: Record<ScoreKey, number>; score: number; reason: string;
  titles: string[]; hashtags: string[]; risks: string[]; meme_texts?: string[];
}
export interface Rejected extends Candidate { rejected_reason: string }

export type ClipStatus = 'neu' | 'ja' | 'nein' | 'vielleicht' | 'aussortiert';
export type TemplateId = 'facecam_oben_gameplay_unten' | 'gameplay_mitte_unscharf' | 'vollbild_zentriert' | 'original_16_9_mit_balken' | 'meme_1x1';
export type Platform = 'tiktok' | 'youtube';
export type Variant = Platform | 'meme';
export interface Rect { x: number; y: number; w: number; h: number } // Anteile 0..1 des Bildes
export interface Part { s: number; e: number }
export interface VoicePoint { t: number; semitones: number } // t in Sekunden ab Clip-Anfang (Quellzeit)
export interface LayoutSwitch { t: number; layout: 'A' | 'B' }

export interface ClipEffects {
  hook_text: boolean; hook_text_value: string; trim_pauses: boolean; teaser: Part | null;
  voice: { on: boolean; preset: string; points: VoicePoint[] };
  zooms: { on: boolean; at: number[] }; freeze: { on: boolean };
  meme_text: string; layout_switches: LayoutSwitch[];
  sfx: { id: string; t: number }[];
  music_id: string | null; music_db: number; beat_zooms: boolean;
}
export interface Clip extends Candidate {
  video_id: string; status: ClipStatus; rejected_reason?: string; parts: Part[] | null;
  title: string; description: string; tags: string[]; caption_words: Word[] | null; captions_on: boolean;
  template: TemplateId | null; campaign_id: string | null; effects: ClipEffects;
  folder_id?: string | null; star?: boolean;
  thumb?: 'up' | 'down'; note?: string; created_at: string; ai_failed?: boolean;
}

export interface VideoRecord {
  id: string; name: string; size: number; last_modified: number; type: string; duration: number; width: number; height: number; fps: number;
  video_codec: string | null; audio_codec: string | null; audio_tracks: number; range: [number, number]; created_at: string;
  streamer: string; campaign_id: string | null; source_url?: string; language: string;
  analyzed_to: number | null; analysis_done: boolean; audio_track: number; mic_track: number | null; queue_pos: number;
}
export interface QcItem { key: string; label: string; level: 'gut' | 'warnung' | 'fehler'; text: string }
export interface RenderRecord {
  id: string; clip_id: string; video_id: string; variant: Variant; file: string; mime: string; bytes: number; duration: number;
  width: number; height: number; route: string; created_at: string; qc: QcItem[]; qc_confirmed: boolean; sheet: Blob | null; title: string; beats?: number[];
}

export interface Campaign {
  id: string; name: string; platform: string; creator: string; pay_per_1000: number | null; currency: string; budget: number | null; budget_left: number | null;
  limits: string; rules: string[]; required_tags: string[]; min_length: number | null; max_length: number | null; allowed_platforms: Platform[];
  source_links: string[]; deadline: string | null; payout_proof: string; voice_effects: 'erlaubt' | 'verboten'; music: 'erlaubt' | 'verboten';
  profanity: 'unveraendert' | 'untertitel' | 'stumm'; notes: string; unclear: string[]; raw: string; prepayment: boolean; asks_credentials: boolean; checked_rules: Record<string, boolean>;
}
export interface Folder { id: string; name: string; color: string; order: number }
export interface Account { id: string; name: string; platform: Platform; handle: string; color: string; order: number }
export interface QueueItem { id: string; account_id: string; clip_id: string; when: string | null; text_variant: number; campaign_id: string | null; order: number }
export interface Posted { id: string; clip_id: string; platform: Platform; account_id: string; account: string; campaign_id: string | null; date: string; title: string; duplicate_confirmed?: boolean }
export interface Performance { id: string; posted_id: string; clip_id: string; views: number; payout: number; date: string; minutes_spent: number }
export interface Example { id: string; good: boolean; text: string; note: string; clip_id?: string }
export interface MusicFile { id: string; kind: 'musik' | 'effekt'; title: string; bpm: number | null; license: string; file: string; duration: number; beats: number[]; campaigns_allowed: string[] }

export interface Settings {
  id: 'settings'; theme: 'auto' | 'hell' | 'dunkel'; language: string; model: string; device: 'auto' | 'webgpu' | 'wasm'; cool_down: boolean; scene_scan: boolean;
  brain: 'bruecke' | 'lokal' | 'api'; per_hour: number; per_stream: number; min_score: number; block_minutes: number; overlap_seconds: number;
  min_len: number; max_len: number; profile: string; local_model: string; api_model: string; budget_note: string;
  template: TemplateId; regions: Record<string, { facecam: Rect; gameplay: Rect }>;
  safe: Record<Variant, { top: number; bottom: number; left: number; right: number }>;
  max_length: Record<Platform, number>;
  caption: { size: number; highlight: string; position: number; uppercase: boolean };
  lufs: number; fps: number; bitrate: number; face_tracking: boolean; duck_game: boolean; profanity_words: string[];
  post_times: string[]; posts_per_day: number; intro_done: boolean; last_backup: string | null; hourly_minutes_default: number;
}
