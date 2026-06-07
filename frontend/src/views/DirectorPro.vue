<template>
  <div class="director-pro-shell" data-testid="director-pro-shell">
    <header class="director-hero">
      <div class="hero-copy">
        <div class="eyebrow">PROJECT ADAM · AICON FORK · STEP 2 UI RESKIN</div>
        <h1>Project Adam Director Pro 導演台</h1>
        <p>
          基於 ai-moive-studio / AICON 的 Vue 3 產品底座，先完成可見 UI reskin；
          本階段不接 ComfyUI、不做 Firebase / worker / queue integration。
        </p>
      </div>

      <div class="hero-actions">
        <div class="credit-pill">420 credits</div>
        <div class="mode-pill">NSFW unrestricted</div>
        <el-button type="primary" size="large">Upgrade Pro</el-button>
      </div>
    </header>

    <section class="studio-grid">
      <aside class="production-rail glass-panel">
        <div class="rail-title">Production Rail</div>
        <button
          v-for="tool in productionTools"
          :key="tool.id"
          class="rail-tool rail-button"
          :class="{ active: activeTool === tool.id }"
          @click="activeTool = tool.id"
        >
          <span class="tool-icon">{{ tool.icon }}</span>
          <span>
            <strong>{{ tool.label }}</strong>
            <small>{{ tool.caption }}</small>
          </span>
        </button>
      </aside>

      <main class="story-surface glass-panel">
        <div class="surface-header">
          <div>
            <div class="eyebrow">Story Mode / Shot Board</div>
            <h2>一眼見到劇本 → 分鏡 → 生成資產</h2>
          </div>
          <div class="tab-switch">
            <button class="active">Story Mode</button>
            <button>Canvas Mode</button>
          </div>
        </div>

        <div class="shot-board">
          <article v-for="shot in shots" :key="shot.id" class="shot-card">
            <div class="shot-preview" :class="shot.tone">
              <span>{{ shot.frame }}</span>
              <b>{{ shot.status }}</b>
            </div>
            <div class="shot-meta">
              <span>{{ shot.id }}</span>
              <span>{{ shot.duration }}</span>
            </div>
            <h3>{{ shot.title }}</h3>
            <p>{{ shot.prompt }}</p>
            <div class="shot-tags">
              <span v-for="tag in shot.tags" :key="tag">{{ tag }}</span>
            </div>
          </article>
        </div>

        <div class="pipeline-strip">
          <div v-for="stage in pipeline" :key="stage.label" class="pipeline-step">
            <span class="dot" :class="stage.state"></span>
            <strong>{{ stage.label }}</strong>
            <small>{{ stage.note }}</small>
          </div>
        </div>

        <div class="blueprint-grid" data-testid="schema-skeleton">
          <section class="blueprint-card">
            <div class="eyebrow">Schema v2 skeleton</div>
            <div v-for="item in schemaSkeleton" :key="item.key" class="schema-row">
              <strong>{{ item.label }}</strong>
              <span>{{ item.fields }}</span>
              <small>{{ item.state }}</small>
            </div>
          </section>

          <section class="blueprint-card" data-testid="asset-library">
            <div class="eyebrow">Asset Library</div>
            <div v-for="asset in assetLibrary" :key="asset.type" class="asset-row">
              <b>{{ asset.count }}</b>
              <span>
                <strong>{{ asset.type }}</strong>
                <small>{{ asset.note }}</small>
              </span>
            </div>
          </section>
        </div>
      </main>

      <aside class="ai-panel glass-panel" data-testid="director-assistant">
        <div class="panel-header">
          <div>
            <div class="eyebrow">AI Director Assistant</div>
            <h2>下一步動作</h2>
          </div>
          <span class="live-dot"></span>
        </div>

        <div class="prompt-box">
          <label>導演 Prompt</label>
          <textarea v-model="directorPrompt" rows="6" />
        </div>

        <div class="quick-prompts">
          <button v-for="preset in presets" :key="preset" @click="directorPrompt = preset">
            {{ preset }}
          </button>
        </div>

        <div class="action-preview">
          <div class="eyebrow">Action Preview</div>
          <h3>建立 4 個可生成 shot cards</h3>
          <p>只建立 AICON 專案 / canvas / movie pipeline UI 意圖；Integration 階段之後才接 backend。</p>
          <button>Confirm UI-only action · 8 credits</button>
        </div>

        <div class="queue-card" data-testid="queue-strip">
          <div>
            <strong>GPU Queue</strong>
            <small>Broker disconnected by design</small>
          </div>
          <span>UI ONLY</span>
        </div>

        <div class="error-parser" data-testid="comfy-error-parser">
          <div class="eyebrow">ComfyUI error parser skeleton</div>
          <div v-for="pattern in comfyErrorPatterns" :key="pattern.code" class="error-row">
            <code>{{ pattern.code }}</code>
            <span>{{ pattern.label }}</span>
          </div>
        </div>
      </aside>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import {
  assetLibrary,
  comfyErrorPatterns,
  pipeline,
  presets,
  productionTools,
  schemaSkeleton,
  shots
} from '@/constants/projectAdamDirectorPro'

const activeTool = ref('script')
const directorPrompt = ref('把第一幕變成黑雨街頭的角色登場，保持電影級光影與一致角色輪廓。')
</script>

<style scoped>
.director-pro-shell {
  min-height: calc(100vh - 72px);
  padding: 28px;
  color: #f8fafc;
  background:
    radial-gradient(circle at 20% 10%, rgba(245, 158, 11, 0.18), transparent 32%),
    radial-gradient(circle at 78% 0%, rgba(56, 189, 248, 0.16), transparent 28%),
    linear-gradient(135deg, #020617 0%, #070b14 42%, #111827 100%);
}

.director-hero {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  align-items: flex-start;
  margin-bottom: 24px;
}

.hero-copy h1 {
  margin: 8px 0 10px;
  font-size: clamp(40px, 6vw, 76px);
  line-height: 0.9;
  letter-spacing: -0.08em;
}

.hero-copy p {
  max-width: 780px;
  color: #a7b3c8;
  font-size: 16px;
}

.eyebrow {
  color: #fbbf24;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.hero-actions {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.credit-pill,
.mode-pill {
  border: 1px solid rgba(251, 191, 36, 0.28);
  background: rgba(15, 23, 42, 0.68);
  color: #fde68a;
  padding: 10px 14px;
  border-radius: 999px;
  font-weight: 800;
}

.mode-pill {
  color: #f0abfc;
  border-color: rgba(217, 70, 239, 0.32);
}

.studio-grid {
  display: grid;
  grid-template-columns: 210px minmax(520px, 1fr) 340px;
  gap: 18px;
  min-height: 680px;
}

.glass-panel {
  border: 1px solid rgba(148, 163, 184, 0.16);
  background: rgba(2, 6, 23, 0.62);
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.38);
  backdrop-filter: blur(22px);
  border-radius: 28px;
}

.production-rail,
.ai-panel {
  padding: 18px;
}

.rail-title {
  margin-bottom: 14px;
  color: #64748b;
  font-weight: 900;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  font-size: 11px;
}

.rail-tool {
  width: 100%;
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 13px 12px;
  margin-bottom: 8px;
  border: 1px solid transparent;
  border-radius: 18px;
  color: #cbd5e1;
  background: transparent;
  text-align: left;
  cursor: pointer;
}

.rail-tool.active,
.rail-tool:hover {
  background: rgba(251, 191, 36, 0.12);
  border-color: rgba(251, 191, 36, 0.28);
  color: #fff7ed;
}

.tool-icon {
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  background: rgba(15, 23, 42, 0.9);
  color: #fbbf24;
  font-size: 17px;
}

.rail-tool strong,
.rail-tool small {
  display: block;
}

.rail-tool small {
  color: #718096;
  font-size: 11px;
  margin-top: 2px;
}

.story-surface {
  padding: 22px;
  overflow: hidden;
}

.surface-header,
.panel-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 20px;
}

.surface-header h2,
.panel-header h2 {
  margin: 6px 0 0;
  font-size: 24px;
  letter-spacing: -0.04em;
}

.tab-switch {
  padding: 5px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(148, 163, 184, 0.14);
}

.tab-switch button {
  border: 0;
  border-radius: 999px;
  padding: 9px 13px;
  color: #94a3b8;
  background: transparent;
}

.tab-switch button.active {
  color: #0f172a;
  background: #fbbf24;
  font-weight: 900;
}

.shot-board {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.shot-card {
  border: 1px solid rgba(148, 163, 184, 0.14);
  background: rgba(15, 23, 42, 0.62);
  border-radius: 24px;
  padding: 12px;
}

.shot-preview {
  height: 190px;
  border-radius: 18px;
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  padding: 14px;
  margin-bottom: 14px;
  background: linear-gradient(135deg, rgba(15, 23, 42, 0.4), rgba(251, 191, 36, 0.24));
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.shot-preview.cyan {
  background: linear-gradient(135deg, rgba(8, 47, 73, 0.9), rgba(34, 211, 238, 0.24));
}

.shot-preview.violet {
  background: linear-gradient(135deg, rgba(46, 16, 101, 0.9), rgba(168, 85, 247, 0.26));
}

.shot-preview span,
.shot-preview b {
  padding: 7px 9px;
  border-radius: 999px;
  background: rgba(2, 6, 23, 0.62);
  font-size: 11px;
}

.shot-meta,
.shot-tags {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  color: #94a3b8;
  font-size: 11px;
  font-weight: 800;
  text-transform: uppercase;
}

.shot-card h3 {
  margin: 10px 0 6px;
}

.shot-card p {
  color: #a7b3c8;
  min-height: 44px;
}

.shot-tags {
  justify-content: flex-start;
  flex-wrap: wrap;
  margin-top: 10px;
}

.shot-tags span {
  padding: 6px 8px;
  border-radius: 999px;
  color: #fde68a;
  background: rgba(251, 191, 36, 0.1);
}

.pipeline-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  margin-top: 18px;
}

.pipeline-step {
  border-radius: 18px;
  background: rgba(15, 23, 42, 0.58);
  border: 1px solid rgba(148, 163, 184, 0.12);
  padding: 12px;
}

.pipeline-step strong,
.pipeline-step small {
  display: block;
}

.pipeline-step small {
  color: #94a3b8;
  margin-top: 4px;
}

.blueprint-grid {
  display: grid;
  grid-template-columns: 1.35fr 0.9fr;
  gap: 12px;
  margin-top: 14px;
}

.blueprint-card,
.error-parser {
  border-radius: 20px;
  border: 1px solid rgba(148, 163, 184, 0.14);
  background: rgba(15, 23, 42, 0.56);
  padding: 14px;
}

.schema-row,
.asset-row,
.error-row {
  display: grid;
  grid-template-columns: 84px 1fr auto;
  gap: 10px;
  align-items: center;
  padding: 9px 0;
  border-bottom: 1px solid rgba(148, 163, 184, 0.1);
}

.schema-row:last-child,
.asset-row:last-child,
.error-row:last-child {
  border-bottom: 0;
}

.schema-row span,
.schema-row small,
.asset-row small {
  color: #94a3b8;
}

.asset-row {
  grid-template-columns: 42px 1fr;
}

.asset-row b {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  color: #020617;
  background: #67e8f9;
}

.dot {
  width: 10px;
  height: 10px;
  display: inline-block;
  border-radius: 50%;
  margin-right: 8px;
  background: #475569;
}

.dot.done { background: #22c55e; }
.dot.active { background: #fbbf24; box-shadow: 0 0 20px rgba(251, 191, 36, 0.55); }

.live-dot {
  width: 12px;
  height: 12px;
  margin-top: 8px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 24px rgba(34, 197, 94, 0.75);
}

.prompt-box label {
  display: block;
  margin-bottom: 8px;
  color: #94a3b8;
  font-weight: 800;
}

.prompt-box textarea {
  width: 100%;
  resize: vertical;
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 18px;
  background: rgba(15, 23, 42, 0.86);
  color: #f8fafc;
  padding: 14px;
  line-height: 1.6;
}

.quick-prompts {
  display: grid;
  gap: 8px;
  margin: 14px 0;
}

.quick-prompts button,
.action-preview button {
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 15px;
  background: rgba(15, 23, 42, 0.62);
  color: #cbd5e1;
  padding: 10px 12px;
  text-align: left;
  cursor: pointer;
}

.action-preview {
  border: 1px solid rgba(251, 191, 36, 0.22);
  border-radius: 22px;
  padding: 16px;
  background: linear-gradient(135deg, rgba(251, 191, 36, 0.12), rgba(15, 23, 42, 0.72));
}

.action-preview h3 {
  margin: 8px 0;
}

.action-preview p {
  color: #a7b3c8;
}

.action-preview button {
  width: 100%;
  margin-top: 10px;
  background: #fbbf24;
  color: #0f172a;
  font-weight: 900;
  text-align: center;
}

.queue-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 14px;
  border-radius: 18px;
  padding: 13px;
  background: rgba(15, 23, 42, 0.62);
  border: 1px solid rgba(148, 163, 184, 0.12);
}

.queue-card strong,
.queue-card small {
  display: block;
}

.queue-card small {
  color: #94a3b8;
}

.queue-card span {
  color: #67e8f9;
  font-size: 11px;
  font-weight: 900;
}

.error-parser {
  margin-top: 14px;
}

.error-row {
  grid-template-columns: 112px 1fr;
}

.error-row code {
  color: #fbbf24;
  font-size: 11px;
}

.error-row span {
  color: #cbd5e1;
  font-weight: 700;
}

@media (max-width: 1280px) {
  .studio-grid {
    grid-template-columns: 180px 1fr;
  }

  .ai-panel {
    grid-column: 1 / -1;
  }

  .blueprint-grid {
    grid-template-columns: 1fr;
  }
}
</style>
