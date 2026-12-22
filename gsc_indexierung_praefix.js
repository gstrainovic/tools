// Search Console: «Indexierung beantragen» für eine URL, auch für URL-Präfix-Properties, im aktuellen Tab der Session.
// __URL__ und __PROPERTY__ (https://<domain>/ oder sc-domain:<domain>) in einer Kopie ersetzen, dann
// chrome-anhaengen --zeigen (nur nach Gorans Ja) und playwright-cli -s=gchrome run-code --filename <kopie>.
async page => {
  const url = '__URL__';
  const log = [];
  const text = async () => (await page.locator('body').innerText());
  const zustand = async () => ((await text()).match(/Indexierung (wurde )?beantragt[^\n]*|Es wird getestet[^\n]*|[^\n]*Kontingent[^\n]*|URL ist (nicht )?auf Google[^\n]*|[^\n]*(Problem|Fehler) (ist )?aufgetreten[^\n]*/gi) || []).join(' | ');
  await page.goto('https://search.google.com/search-console?resource_id=' + encodeURIComponent('__PROPERTY__') + '&hl=de', { waitUntil: 'load' });
  await page.waitForTimeout(4000);
  if (!page.url().startsWith('https://search.google.com/')) return { url, ergebnis: 'nicht angemeldet', seite: page.url().slice(0, 80) };
  await page.bringToFront();
  const feld = page.locator('input[aria-label^="Jede URL"]').first();
  if (!await feld.count()) return { url, ergebnis: 'Suchfeld fehlt', text: (await text()).slice(0, 500) };
  await feld.click({ force: true });
  await feld.fill(url, { force: true });
  await feld.press('Enter');
  try { await page.waitForURL(/inspect\?.*id=/, { timeout: 60000 }); }
  catch (e) { return { url, ergebnis: 'Prüfung startet nicht', text: (await text()).slice(0, 500) }; }
  let p = null;
  for (let i = 0; i < 20 && !p; i++) {
    await page.waitForTimeout(2000);
    p = await page.evaluate(() => {
      const e = [...document.querySelectorAll('span')].find(x => /^indexierung beantragen$/i.test(x.textContent.trim()) && x.getBoundingClientRect().width > 0);
      if (!e) return null;
      const r = e.getBoundingClientRect();
      return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
    });
  }
  if (!p) return { url, ergebnis: 'Knopf nicht gefunden', text: (await text()).slice(0, 500) };
  log.push('vor Klick: ' + await zustand());
  await page.mouse.click(p.x, p.y);
  for (let s = 0; s < 240; s += 3) {
    await page.waitForTimeout(3000);
    const z = await zustand();
    if (/wurde beantragt|Kontingent|aufgetreten/i.test(z)) return { url, ergebnis: z, sekunden: s, log };
  }
  return { url, ergebnis: 'keine Bestätigung nach 240 s', log, text: (await text()).slice(0, 500) };
}
