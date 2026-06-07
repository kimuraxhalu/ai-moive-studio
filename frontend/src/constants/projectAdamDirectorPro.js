// Project Adam Director Pro UI-only planning schema.
// Clean-room data: no external GPL/AGPL code, CSS, assets, or workflows imported.
// This file intentionally contains labels and placeholder contracts only; it does not call ComfyUI,
// Firebase, workers, queues, credentials, or model-provider APIs.

export const productionTools = [
  { id: 'script', label: 'Script', caption: '劇本拆解', icon: '✍' },
  { id: 'characters', label: 'Characters', caption: '角色一致性', icon: '◎' },
  { id: 'assets', label: 'Assets', caption: '素材庫', icon: '◫' },
  { id: 'models', label: 'Models', caption: '模型選擇', icon: '✦' },
  { id: 'canvas', label: 'Canvas', caption: '依賴圖', icon: '⌁' },
  { id: 'export', label: 'Export', caption: '交付版本', icon: '⇧' }
]

export const shots = [
  {
    id: 'SHOT 01',
    duration: '00:04',
    title: '雨夜街角開場',
    prompt: '低角度鏡頭，霓虹反光，主角背影進入畫面。',
    frame: '16:9',
    status: 'READY',
    tone: 'cyan',
    tags: ['Wide', 'Noir', 'Z-Image']
  },
  {
    id: 'SHOT 02',
    duration: '00:06',
    title: '角色近景停頓',
    prompt: '半身 close-up，眼神有故事，保留皮膚紋理。',
    frame: 'CU',
    status: 'DRAFT',
    tone: 'amber',
    tags: ['Actor', 'Reference', 'PiD 4K']
  },
  {
    id: 'SHOT 03',
    duration: '00:05',
    title: '追光轉場',
    prompt: '車燈掃過鏡頭，形成下一鏡 transition keyframe。',
    frame: 'I2V',
    status: 'PLAN',
    tone: 'violet',
    tags: ['LTX', 'Transition']
  }
]

export const pipeline = [
  { label: 'AICON fork', note: 'Apache base', state: 'done' },
  { label: 'UI reskin', note: 'current step', state: 'active' },
  { label: 'ComfyUI broker', note: 'later', state: 'idle' },
  { label: 'Firebase / worker', note: 'later', state: 'idle' }
]

export const presets = [
  '生成 8 格電影分鏡',
  '提取角色三視圖',
  '重寫成黑色電影語氣',
  '準備 4K export checklist'
]

export const schemaSkeleton = [
  { key: 'project', label: 'Project', fields: 'title / rating / delivery / budget', state: 'v2 shell' },
  { key: 'script', label: 'Script', fields: 'scene beats / dialogue / notes', state: 'draft' },
  { key: 'shot', label: 'Shot', fields: 'lens / blocking / references / seed', state: 'draft' },
  { key: 'asset', label: 'Asset', fields: 'actor / costume / prop / location', state: 'library' },
  { key: 'render', label: 'Render', fields: 'model / queue / status / output', state: 'later' }
]

export const assetLibrary = [
  { type: 'Actor', count: 12, note: '角色演員卡、三視圖、表情參考' },
  { type: 'Costume', count: 8, note: '服裝 continuity / 場次版本' },
  { type: 'Location', count: 6, note: '場景、燈光、時間 continuity' },
  { type: 'Prop', count: 15, note: '道具、武器、手持物一致性' }
]

export const comfyErrorPatterns = [
  { code: 'MODEL_MISSING', label: '模型缺失', hint: '顯示缺失 model 名稱；稍後接 broker 再提供修復動作。' },
  { code: 'VRAM_LIMIT', label: 'VRAM 不足', hint: '提示降 resolution / batch / precision；目前只作 UI copy。' },
  { code: 'NODE_FAILED', label: '節點失敗', hint: '保留 failed node / prompt / seed 欄位；不直接重試。' }
]
