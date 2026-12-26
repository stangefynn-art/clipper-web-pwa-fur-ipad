import type { ClipEffects, Settings, Campaign, Clip, Candidate } from './types';
export const DEFAULT_SETTINGS: Settings = {
  id: 'settings', theme: 'auto', language: 'german', model: 'auto', device: 'auto', cool_down: true, scene_scan: false,
  brain: 'bruecke', per_hour: 4, per_stream: 10, min_score: 8, block_minutes: 9, overlap_seconds: 60, min_len: 20, max_len: 60,
  profile: '', local_model: 'onnx-community/Qwen3-0.6B-ONNX', api_model: 'claude-opus-5-6', budget_note: '',
  template: 'gameplay_mitte_unscharf', regions: {},
  // Pixel bei 1080x1920 (meme: 1080x1080). Vorsichtige Startwerte, da die Plattformen keine festen Zahlen nennen.
  safe: {
    tiktok: { top: 160, bottom: 480, left: 60, right: 160 },
    youtube: { top: 200, bottom: 670, left: 60, right: 190 },
    meme: { top: 40, bottom: 40, left: 40, right: 40 },
  },
  max_length: { tiktok: 60, youtube: 60 },
  caption: { size: 68, highlight: '#ffd60a', position: 0.9, uppercase: false },
  lufs: -14, fps: 30, bitrate: 8, face_tracking: true, duck_game: true,
  profanity_words: ['scheiße', 'scheiß', 'fuck', 'fucking', 'arschloch', 'fotze', 'hurensohn', 'wichser', 'bitch', 'shit', 'hure', 'schlampe', 'missgeburt'],
  post_times: ['12:15', '18:30'], posts_per_day: 2, intro_done: false, last_backup: null, hourly_minutes_default: 15,
};
export const defaultEffects = (): ClipEffects => ({
  hook_text: false, hook_text_value: '', trim_pauses: false, teaser: null, voice: { on: false, preset: 'chipmunk', points: [] },
  zooms: { on: false, at: [] }, freeze: { on: false }, meme_text: '', layout_switches: [{ t: 0, layout: 'A' }], sfx: [], music_id: null, music_db: -20, beat_zooms: false,
});
export const emptyCampaign = (id: string): Campaign => ({
  id, name: '', platform: '', creator: '', pay_per_1000: null, currency: 'USD', budget: null, budget_left: null, limits: '', rules: [], required_tags: [],
  min_length: null, max_length: null, allowed_platforms: ['tiktok', 'youtube'], source_links: [], deadline: null, payout_proof: '', voice_effects: 'erlaubt', music: 'verboten',
  profanity: 'unveraendert', notes: '', unclear: [], raw: '', prepayment: false, asks_credentials: false, checked_rules: {},
});
export function clipFromCandidate(c: Candidate, videoId: string, extra: Partial<Clip> = {}): Clip {
  const tags = c.hashtags.map(h => h.replace(/^#*/, '#')).filter(h => h.length > 1);
  return {
    ...c, hashtags: tags, video_id: videoId, status: 'neu', parts: null, title: c.titles[0] ?? c.hook, description: c.titles[1] ?? c.titles[0] ?? '', tags,
    caption_words: null, captions_on: true, template: null, campaign_id: null, effects: { ...defaultEffects(), hook_text_value: c.hook }, created_at: new Date().toISOString(), ...extra,
  };
}
export const uid = (p = '') => p + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
