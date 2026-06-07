const path = require('node:path')
const { chromium } = require('playwright')

async function main() {
  const baseUrl = process.env.BASE_URL || 'http://127.0.0.1:3002/director-pro'
  const screenshotPath = process.env.SCREENSHOT_PATH || path.resolve(__dirname, '../../outputs/project-adam-director-pro-step2.png')
  const executablePath = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH
  const launchOptions = executablePath ? { headless: true, executablePath } : { headless: true }
  const browser = await chromium.launch(launchOptions)
  const page = await browser.newPage({ viewport: { width: 1728, height: 1080 } })
  const errors = []

  page.on('console', (msg) => {
    if (['error', 'warning'].includes(msg.type())) {
      errors.push(`${msg.type()}: ${msg.text()}`)
    }
  })
  page.on('pageerror', (error) => errors.push(`pageerror: ${error.message}`))

  await page.goto(baseUrl, { waitUntil: 'networkidle' })
  await page.screenshot({ path: screenshotPath, fullPage: true })

  const metrics = await page.evaluate(() => ({
    title: document.title,
    shell: Boolean(document.querySelector('[data-testid="director-pro-shell"]')),
    assistant: Boolean(document.querySelector('[data-testid="director-assistant"]')),
    queue: Boolean(document.querySelector('[data-testid="queue-strip"]')),
    schemaSkeleton: Boolean(document.querySelector('[data-testid="schema-skeleton"]')),
    assetLibrary: Boolean(document.querySelector('[data-testid="asset-library"]')),
    comfyErrorParser: Boolean(document.querySelector('[data-testid="comfy-error-parser"]')),
    shots: document.querySelectorAll('.shot-card').length,
    railButtons: document.querySelectorAll('.rail-button').length,
    schemaRows: document.querySelectorAll('.schema-row').length,
    assetRows: document.querySelectorAll('.asset-row').length,
    errorRows: document.querySelectorAll('.error-row').length,
    hasProjectAdam: document.body.innerText.toLowerCase().includes('project adam'),
    hasDeferredIntegration: document.body.innerText.includes('不接 ComfyUI') || document.body.innerText.includes('Broker disconnected by design'),
    hasNoTofu: !document.body.innerText.includes('□')
  }))

  const ok =
    metrics.shell &&
    metrics.assistant &&
    metrics.queue &&
    metrics.schemaSkeleton &&
    metrics.assetLibrary &&
    metrics.comfyErrorParser &&
    metrics.shots >= 3 &&
    metrics.railButtons >= 5 &&
    metrics.schemaRows >= 5 &&
    metrics.assetRows >= 4 &&
    metrics.errorRows >= 3 &&
    metrics.hasProjectAdam &&
    metrics.hasDeferredIntegration &&
    metrics.hasNoTofu &&
    errors.length === 0

  console.log(JSON.stringify({ ok, screenshotPath, metrics, errors }, null, 2))
  await browser.close()

  if (!ok) {
    process.exit(1)
  }
}

main().catch((error) => {
  console.error(error)
  process.exit(1)
})
