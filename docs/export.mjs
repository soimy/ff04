// Run from the repository root. See the instructions in docs/README.md.
import { readFileSync, existsSync, statSync } from 'node:fs';
import { marked } from 'marked';
import { chromium } from 'playwright';

const repo = 'https://github.com/soimy/ff04';
const css = readFileSync('docs/print.css', 'utf8');
const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || undefined});

async function build(english) {
  const lang = english ? 'en' : 'zh-CN';
  const md = readFileSync(english ? 'README.en.md' : 'README.md', 'utf8');
  const chapters = md.trim().split(/\n(?=## )/);
  const headings = chapters.map(section => section.match(/^#+ (.+)/)[1]);
  const ids = headings.map(h => h.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu,'').replace(/ /g, '-'));
  const label = english ? 'BUILD GUIDE' : '装机手册';
  const number = n => String(n).padStart(2,'0');
  const title = english ? 'FF04 · Sizing and assembly' : 'FF04 · 尺寸调整与装机手册';
  const nav = headings.slice(1).map((h,i) =>
    `<a href="#page${i+2}"><b>${number(i+2)}</b>${h}</a>`).join('');
  const pages = chapters.map((md,i) => `
    <section id="page${i+1}">
      <header><b>FF04 <span>/</span> PRIME</b><span>${label}　·　${lang.toUpperCase()}</span></header>
      <main>
        ${marked.parse(md)}
        ${i ? '' : '<nav>'+nav+'</nav>'}
      </main>
      <footer><a href="${repo}">github.com/soimy/ff04</a><span>${number(i+1)}　/　${number(chapters.length)}</span></footer>
    </section>`).join('');
  const html = `<!doctype html><html lang="${lang}"><meta charset="utf-8"><title>${title}</title>
    <style>${css}</style><body>${pages}</body></html>`
    .replace(/<img src="([^"]+)"/g,(_,p) => {
      const type = p.endsWith('.svg') ? 'svg+xml' : 'png';
      return `<img src="data:image/${type};base64,${readFileSync(p).toString('base64')}"`;
    })
    .replace(/href="(?!https?:|#page\d)([^"]+)"/g,(_,href) => {
      if (href.startsWith('#')) {
        const ix = ids.indexOf(decodeURI(href.slice(1)));
        if (ix < 0) throw Error('Missing heading '+href);
        return `href="#page${ix+1}"`;
      }
      const path = decodeURI(href.split('#')[0]);
      if (path.startsWith('docs/FF04-Guide-')) return `href="${repo}/blob/main/${path}"`;
      if (!existsSync(path)) throw Error('Missing file '+path);
      const kind = statSync(path).isDirectory() ? 'tree' : 'blob';
      return `href="${repo}/${kind}/main/${encodeURI(decodeURI(href))}"`;
    });
  const page = await browser.newPage();
  await page.emulateMedia({media:'print'});
  await page.setContent(html);
  const fit = await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map(i => i.decode()));
    return [...document.querySelectorAll('main')].map((main,i) => {
      const room = main.nextElementSibling.getBoundingClientRect().top - main.getBoundingClientRect().top - 18;
      let pt = 11.8;
      const height = () => main.getBoundingClientRect().height;
      while (height() > room && pt > 9.25) {
        pt -= .1;
        main.style.fontSize = pt.toFixed(1)+'pt';
      }
      if (height() > room) throw Error('Content exceeds page '+(i+1));
      return [i+1, +pt.toFixed(1), Math.round(height()/room*100)];
    });
  });
  console.log(lang, 'page / pt / fill %', JSON.stringify(fit));
  await page.pdf({
    path:'docs/FF04-Guide-'+lang+'.pdf', printBackground:true, preferCSSPageSize:true,
    outline:true, tagged:true
  });
  await page.close();
}

try {
  await build(false);
  await build(true);
} finally {
  await browser.close();
}
