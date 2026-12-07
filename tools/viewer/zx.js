// Общее для просмотрщика статей «3BiT» (tools/viewer): символы журнала,
// загрузка content.json папки со статьями и файлов, на которые он ссылается.
// Формат content.json и просмотрщика — tools/FORMATS.md, раздел 4.1.
'use strict';
window.ZX = (() => {
  // Символ страницы для каждого байта 0..255: CP866, #7F — ©, #FF — U+00A0,
  // байты меньше #20 — значки CP437. У каждого байта свой символ.
  const CHARMAP = "\u2400\u263a\u263b\u2665\u2666\u2663\u2660\u2022\u25d8\u25cb\u25d9\u2642\u2640\u266a\u266b\u263c\u25ba\u25c4\u2195\u203c\u00b6\u00a7\u25ac\u21a8\u2191\u2193\u2192\u2190\u221f\u2194\u25b2\u25bc !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~\u00a9\u0410\u0411\u0412\u0413\u0414\u0415\u0416\u0417\u0418\u0419\u041a\u041b\u041c\u041d\u041e\u041f\u0420\u0421\u0422\u0423\u0424\u0425\u0426\u0427\u0428\u0429\u042a\u042b\u042c\u042d\u042e\u042f\u0430\u0431\u0432\u0433\u0434\u0435\u0436\u0437\u0438\u0439\u043a\u043b\u043c\u043d\u043e\u043f\u2591\u2592\u2593\u2502\u2524\u2561\u2562\u2556\u2555\u2563\u2551\u2557\u255d\u255c\u255b\u2510\u2514\u2534\u252c\u251c\u2500\u253c\u255e\u255f\u255a\u2554\u2569\u2566\u2560\u2550\u256c\u2567\u2568\u2564\u2565\u2559\u2558\u2552\u2553\u256b\u256a\u2518\u250c\u2588\u2584\u258c\u2590\u2580\u0440\u0441\u0442\u0443\u0444\u0445\u0446\u0447\u0448\u0449\u044a\u044b\u044c\u044d\u044e\u044f\u0401\u0451\u0404\u0454\u0407\u0457\u040e\u045e\u00b0\u2219\u00b7\u221a\u2116\u00a4\u25a0\u00a0";
  const CODE = new Map(Array.from(CHARMAP, (ch, i) => [ch, i]));

  // Корень сайта (репозитория): просмотрщик лежит в tools/viewer/.
  const ROOT = new URL('../../', document.currentScript.src);

  async function bytes(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error(decodeURI(url) + ': ' + r.status + ' ' + r.statusText);
    return new Uint8Array(await r.arrayBuffer());
  }

  // Папка со статьями: c — путь от корня сайта (assets/e-zine1/released).
  // Пути в content.json — от его папки.
  async function content(c) {
    const folder = new URL(String(c || '').replace(/^\/+|\/+$/g, '') + '/', ROOT);
    const url = new URL('content.json', folder);
    const r = await fetch(url);
    if (!r.ok) throw new Error(decodeURI(url) + ': ' + r.status + ' ' + r.statusText);
    const data = await r.json();
    return {
      data, url, folder,
      href: p => new URL(p, folder).href,
      bytes: p => bytes(new URL(p, folder)),
    };
  }

  // Атрибут ZX: число или строка "#46" / "0x46".
  const attr = v => typeof v === 'number' ? v : parseInt(String(v).replace(/^(#|0x)/i, ''), 16);

  function fail(err) {
    const box = document.createElement('div');
    box.style.cssText = 'position:fixed;inset:0;z-index:9;padding:24px;background:#000;color:#d7d7d7;' +
      'font:15px/1.5 system-ui,sans-serif;white-space:pre-wrap';
    box.textContent = 'Не удалось открыть статью.\n\n' + (err && err.message || err) +
      (location.protocol === 'file:'
        ? '\n\nПросмотрщик загружает файлы статей, а браузер не даёт делать это странице, ' +
          'открытой с диска. Откройте сайт на GitHub Pages или запустите site.bat в корне репозитория.'
        : '');
    document.body.append(box);
  }

  return { CHARMAP, CODE, ROOT, bytes, content, attr, fail };
})();
