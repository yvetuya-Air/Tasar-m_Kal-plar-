// Yalnızca scripts/ui_preview.py ile açılan, bağımsız yerel deneme sunucusu.
const { chromium } = require('../.ui-tools/node_modules/playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const auditStage = Number(process.env.UI_TEST_STAGE || 10);
const output = path.resolve(__dirname, '..', process.env.UI_TEST_OUTPUT || 'docs/screenshots');
const reportPath = path.join(output, 'ui-test-result.json');

(async () => {
  const base = process.env.UI_TEST_URL || 'http://127.0.0.1:5001';
  assert.equal(new URL(base).hostname, '127.0.0.1');
  assert.equal(new URL(base).port, '5001', 'Bu test üretim veritabanında çalıştırılmaz.');
  assert.ok(Number.isInteger(auditStage) && auditStage > 0);
  assert.ok(output.startsWith(path.resolve(__dirname, '..') + path.sep));
  fs.mkdirSync(output, { recursive: true });
  fs.writeFileSync(reportPath, JSON.stringify({ auditStage,status:'running',checks:0,startedAt:new Date().toISOString() },null,2));
  const executablePath = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
  assert.ok(executablePath, 'Yerel Chromium tarayıcısı bulunamadı.');
  const browser = await chromium.launch({ executablePath, headless: true });
  let checks = 0;
  const failures = [];
  const expectedHttp = [];
  function observe(target) {
    const allowed = (url,status) => (new URL(url).pathname === '/uyeler' && status === 403) || (new URL(url).pathname === '/giris' && status === 401);
    target.on('pageerror', error => failures.push(error.message));
    target.on('response', response => {
      if (response.status() < 400) return;
      if (allowed(response.url(),response.status())) expectedHttp.push({ path:new URL(response.url()).pathname,status:response.status() });
      else failures.push(`Beklenmeyen HTTP ${response.status()}: ${new URL(response.url()).pathname}`);
    });
    target.on('console', message => {
      if (message.type() !== 'error') return;
      const status = /status of (\d{3})/.exec(message.text());
      const url = message.location().url;
      if (status && url && allowed(url,Number(status[1]))) return;
      failures.push(message.text());
    });
  }
  const context = await browser.newContext({ viewport: { width: 1440, height: 1050 }, locale: 'tr-TR', timezoneId: 'Europe/Istanbul', colorScheme: 'light' });
  const page = await context.newPage();
  observe(page);
  async function visit(route) { const result = await page.goto(base + route); assert.equal(result.status(), 200, route); checks++; }
  async function noOverflow(label) { assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), `Yatay taşma: ${label}`); checks++; }
  try {
    await visit('/giris');
    await page.screenshot({ path: path.join(output, 'giris.png'), fullPage: true });
    await page.getByLabel('Kullanıcı adı', { exact: true }).fill('demo_yonetici');
    await page.getByLabel('Parola', { exact: true }).fill('wrong-password');
    await page.locator('.login-form button[type=submit]').click();
    assert.ok(await page.locator('.notice.error').isVisible()); checks++;
    await page.screenshot({ path:path.join(output,'giris-hatasi.png'),fullPage:true });
    await page.getByLabel('Parola', { exact: true }).fill('DemoYonetici!2026');
    await page.locator('.login-form button[type=submit]').click();
    await page.waitForURL('**/panel');
    assert.equal(await page.locator('[data-stat=members]').getAttribute('data-value'), '3'); checks++;
    await noOverflow('masaüstü panel');
    await page.screenshot({ path: path.join(output, 'dashboard-acik.png'), fullPage: true });
    await page.getByRole('button', { name: 'Koyu temaya geç' }).click();
    assert.equal(await page.locator('html').getAttribute('data-theme'), 'dark'); checks++;
    await page.reload();
    assert.equal(await page.locator('html').getAttribute('data-theme'), 'dark'); checks++;
    await page.screenshot({ path: path.join(output, 'dashboard-koyu.png'), fullPage: true });
    await visit('/ayarlar');
    await page.locator('[data-theme-choice=light]').click();
    await page.locator('[data-density-choice=compact]').click();
    assert.equal(await page.locator('html').getAttribute('data-density'), 'compact'); checks++;
    await page.locator('[data-density-choice=comfortable]').click();
    const routes = ['/kitaplar','/kitaplar/ekle','/kitaplar/google','/uyeler','/odunc','/odunc/ver','/rezervasyonlar','/rezervasyonlar/ekle','/bildirimler','/tasarim-kaliplari','/ayarlar'];
    for (const route of routes) { await visit(route); await noOverflow(route); }
    await visit('/tasarim-kaliplari');
    assert.equal(await page.locator('.uml-scroll img').count(), 4); checks++;
    for (const image of await page.locator('.uml-scroll img').all()) {
      await image.scrollIntoViewIfNeeded();
      await image.evaluate(img => img.decode());
    }
    assert.ok(await page.locator('.uml-scroll img').evaluateAll(images => images.every(img => img.complete && img.naturalWidth > 0))); checks++;
    await page.locator('#factory select').selectOption('ebook');
    await page.locator('#factory button[type=submit]').click();
    assert.match(await page.locator('#factory .demo-result').innerText(), /EBook/); checks++;
    await page.locator('#observer .demo-form button[type=submit]').click();
    assert.match(await page.locator('#observer .demo-result').innerText(), /1 gözlemci/); checks++;
    await page.locator('#factory').screenshot({ path: path.join(output, 'tasarim-kaliplari.png') });
    // Gerçek kitap formunda türe özgü alanlar ve sunucu kaydı.
    await visit('/kitaplar/ekle');
    await page.getByLabel('Kitap türü').selectOption('ebook');
    assert.ok(await page.getByLabel('Dosya adresi').isVisible());
    assert.ok(await page.getByLabel('Raf konumu').isDisabled()); checks++;
    await page.getByLabel('Kitap adı', { exact: true }).fill('Arayüz Test Kitabı');
    await page.getByLabel('Yazar', { exact: true }).fill('Test Yazarı');
    await page.getByLabel('Dosya adresi').fill('https://example.invalid/ui.pdf');
    await page.getByRole('button', { name: 'Kitabı ekle', exact: true }).click();
    await page.waitForURL('**/kitaplar');
    assert.ok(await page.getByText('Arayüz Test Kitabı', { exact: true }).isVisible()); checks++;
    // Gerçek üye kaydı ve onay penceresinde vazgeçme/uygulama.
    await visit('/uyeler/ekle');
    await page.getByLabel('Ad soyad', { exact: true }).fill('Arayüz Test Üyesi');
    await page.getByLabel('E-posta', { exact: true }).fill('ui-test@example.invalid');
    await page.getByRole('button', { name: 'Üyeyi kaydet' }).click();
    await page.waitForURL('**/uyeler');
    const row = page.locator('tr').filter({ hasText: 'Arayüz Test Üyesi' });
    await row.getByRole('button', { name: 'Pasif yap' }).click();
    assert.ok(await page.locator('#confirm-dialog').isVisible()); checks++;
    await page.getByRole('button', { name: 'Vazgeç', exact: true }).click();
    assert.ok(await row.getByText('Aktif', { exact: true }).isVisible()); checks++;
    await row.getByRole('button', { name: 'Pasif yap' }).click();
    await page.getByRole('button', { name: 'Evet, devam et' }).click();
    await page.waitForLoadState();
    assert.ok(await page.locator('tr').filter({ hasText: 'Arayüz Test Üyesi' }).getByText('Pasif', { exact: true }).isVisible()); checks++;
    // Tablet ve telefon görünümü; yan menü ve Escape ile kapatma.
    for (const width of [768,390]) {
      await page.setViewportSize({ width, height: 844 });
      for (const route of ['/panel','/kitaplar','/uyeler','/odunc','/rezervasyonlar','/bildirimler','/tasarim-kaliplari','/ayarlar']) { await visit(route); await noOverflow(`${width}px ${route}`); }
      await page.getByRole('button', { name: 'Menüyü aç', exact: true }).click();
      assert.equal(await page.locator('#menu-toggle').getAttribute('aria-expanded'), 'true'); checks++;
      await page.keyboard.press('Escape');
      assert.equal(await page.locator('#menu-toggle').getAttribute('aria-expanded'), 'false'); checks++;
      if (width === 390) { await visit('/panel'); await page.screenshot({ path: path.join(output, 'dashboard-mobil.png'), fullPage: true }); }
    }
    const memberContext = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: 'tr-TR' });
    const member = await memberContext.newPage();
    observe(member);
    await member.goto(base+'/giris');
    await member.getByLabel('Kullanıcı adı', { exact:true }).fill('demo_uye');
    await member.getByLabel('Parola', { exact:true }).fill('DemoUye!2026');
    await member.locator('.login-form button[type=submit]').click();
    await member.waitForURL('**/panel');
    assert.equal(await member.locator('[data-stat=members]').count(), 0); checks++;
    // Aşama 9: gerçek ödünç → rezervasyon → iade → özel bildirim → iptal.
    await visit('/odunc/ver');
    const testBookId = await page.locator('#book_id option').filter({ hasText:'Arayüz Test Kitabı' }).getAttribute('value');
    const teacherId = await page.locator('#member_id option').filter({ hasText:'Demo Öğretmen' }).getAttribute('value');
    await page.locator('#book_id').selectOption(testBookId);
    await page.locator('#member_id').selectOption(teacherId);
    await page.getByRole('button', { name:'Ödünç kaydet', exact:true }).click();
    await page.waitForURL('**/odunc');
    assert.ok(await page.locator('tr').filter({ hasText:'Arayüz Test Kitabı' }).isVisible()); checks++;
    await member.goto(base+'/kitaplar');
    await member.locator('tr').filter({ hasText:'Arayüz Test Kitabı' }).getByRole('link', { name:'Rezerve et' }).click();
    await member.getByRole('button', { name:'Rezervasyonu kaydet', exact:true }).click();
    await member.waitForURL('**/rezervasyonlar');
    assert.ok(await member.locator('tr').filter({ hasText:'Arayüz Test Kitabı' }).getByText('Bekliyor', { exact:true }).isVisible()); checks++;
    await page.locator('tr').filter({ hasText:'Arayüz Test Kitabı' }).getByRole('link', { name:'İade al', exact:true }).click();
    await page.getByRole('button', { name:'İadeyi kaydet', exact:true }).click();
    await page.waitForURL('**/odunc?status=returned');
    assert.ok(await page.locator('tr').filter({ hasText:'Arayüz Test Kitabı' }).getByText('Kesin tutar', { exact:true }).isVisible()); checks++;
    await member.goto(base+'/bildirimler');
    const privateMessage = member.locator('.notification-card').filter({ hasText:'Arayüz Test Kitabı' }).filter({ hasText:'Kitap mevcut' });
    assert.ok(await privateMessage.isVisible()); checks++;
    assert.match(await privateMessage.innerText(), /48 saat ayrıldı/); checks++;
    await privateMessage.getByRole('button', { name:'Okundu işaretle', exact:true }).click();
    await member.waitForLoadState();
    assert.equal((await member.locator('.notification-count').innerText()).trim(), '1'); checks++;
    await member.getByRole('button', { name:'Tümünü okundu işaretle', exact:true }).click();
    await member.waitForLoadState();
    assert.equal((await member.locator('.notification-count').innerText()).trim(), '0'); checks++;
    await visit('/bildirimler');
    assert.equal(await page.locator('.notification-card').filter({ hasText:'Arayüz Test Kitabı' }).count(), 0); checks++;
    await member.goto(base+'/rezervasyonlar');
    await member.locator('tr').filter({ hasText:'Arayüz Test Kitabı' }).getByRole('button', { name:'Rezervasyonu iptal et', exact:true }).click();
    await member.getByRole('button', { name:'Evet, devam et', exact:true }).click();
    await member.waitForLoadState();
    await member.goto(base+'/rezervasyonlar?status=history');
    assert.ok(await member.locator('tr').filter({ hasText:'Arayüz Test Kitabı' }).getByText('İptal edildi', { exact:true }).isVisible()); checks++;
    const denied = await member.goto(base+'/uyeler');
    assert.equal(denied.status(), 403); checks++;
    await member.goto(base+'/panel');
    await member.getByRole('button', { name: 'Menüyü aç', exact:true }).click();
    await member.locator('.logout-button').click();
    await member.waitForURL('**/giris'); checks++;
    // Kaydedilmiş XSS girdisi hem katalogda hem faaliyet günlüğünde çalışmamalıdır.
    await visit('/kitaplar/ekle');
    const xssPayload = '<img src=x onerror="window.__xss=1">';
    await page.getByLabel('Kitap adı', { exact:true }).fill(xssPayload);
    await page.getByLabel('Yazar', { exact:true }).fill('XSS Denetimi');
    await page.getByLabel('Raf konumu').fill('SEC-01');
    await page.getByRole('button', { name:'Kitabı ekle', exact:true }).click();
    await page.waitForURL('**/kitaplar');
    assert.ok(await page.getByText(xssPayload, { exact:true }).isVisible()); checks++;
    assert.equal(await page.evaluate(() => window.__xss), undefined); checks++;
    assert.equal(await page.locator('.catalog img').count(),0); checks++;
    await visit('/panel');
    assert.equal(await page.evaluate(() => window.__xss), undefined); checks++;
    await memberContext.close();
    await context.close();
    const noJsContext = await browser.newContext({ viewport: { width: 390, height: 844 }, javaScriptEnabled: false });
    const noJsPage = await noJsContext.newPage();
    observe(noJsPage);
    await noJsPage.goto(base+'/giris');
    await noJsPage.getByLabel('Kullanıcı adı', { exact:true }).fill('demo_uye');
    await noJsPage.getByLabel('Parola', { exact:true }).fill('DemoUye!2026');
    await noJsPage.locator('.login-form button[type=submit]').click();
    await noJsPage.waitForURL('**/panel');
    assert.ok(await noJsPage.locator('#sidebar a').filter({ hasText: 'Kitaplar' }).isVisible()); checks++;
    assert.ok(await noJsPage.locator('.chart-data summary').isVisible()); checks++;
    await noJsContext.close();
    assert.deepEqual(failures, [], 'JavaScript veya CSP hatası');
    const report = { auditStage,status:'passed',checks, javascriptErrors: failures, expectedHttp, browserVersion:browser.version(), finishedAt:new Date().toISOString(), viewports: [1440,768,390], integratedWorkflow: ['borrow','reserve','return','private_notification','mark_read','cancel','stored_xss'], screenshots: ['giris.png','giris-hatasi.png','dashboard-acik.png','dashboard-koyu.png','tasarim-kaliplari.png','dashboard-mobil.png'] };
    fs.writeFileSync(reportPath, JSON.stringify(report, null, 2));
    console.log(JSON.stringify(report));
  } catch (error) {
    fs.writeFileSync(reportPath,JSON.stringify({auditStage,status:'failed',checks,javascriptErrors:failures,expectedHttp,error:error.message,finishedAt:new Date().toISOString()},null,2));
    throw error;
  } finally { await browser.close(); }
})().catch(error => {
  const report=fs.existsSync(reportPath)?JSON.parse(fs.readFileSync(reportPath,'utf8')):{};
  fs.writeFileSync(reportPath,JSON.stringify({...report,status:'failed',error:error.message},null,2));
  console.error(error); process.exitCode = 1;
});
