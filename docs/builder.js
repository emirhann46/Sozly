'use strict';
(() => {
  const get = id => document.getElementById(id);
  const source = get('source'), target = get('target'), both = get('both');
  const copy = get('copy'), command = get('command'), platform = get('platform');
  const pairs = new Map(), names = new Map();
  const safe = code => typeof code === 'string' && /^[a-z]{2,3}$/.test(code);
  for (const [a, nameA, b, nameB] of pairCatalog) {
    if (!safe(a) || !safe(b) || a === b) continue;
    if (!pairs.has(a)) pairs.set(a, new Set());
    pairs.get(a).add(b);
    names.set(a, nameA);
    names.set(b, nameB);
  }
  const en = {
    heading: 'Choose translation languages',
    intro: 'The first two languages set your default direction. Add more to translate between several languages.',
    extra: 'Add another language', dry: 'Preview without downloading',
    pick: 'Setup options', system: 'Operating system', from: 'Source language',
    to: 'Target language', both: 'Download the reverse direction too',
    install: 'Setup command', copy: 'Copy command', after: 'Launch after setup',
    guide: 'First-time setup', languages: 'Guides in 50 languages',
    before: 'Install the Python packages and Tesseract first. Run this command from the project folder with your virtual environment active.'
  };
  const elements = [...document.querySelectorAll('[data-i]')];
  const tr = Object.fromEntries(elements.map(el => [el.dataset.i, el.textContent]));
  let turkish = true;
  const t = (trText, enText) => turkish ? trText : enText;
  const display = code => {
    if (!turkish) return names.get(code);
    return ({pb: 'Portekizce (Brezilya)', zt: 'Çince (Geleneksel)', nb: 'Norveççe'})[code]
      || translations?.of(code) || names.get(code);
  };
  const translations = Intl.DisplayNames && new Intl.DisplayNames(['tr'], {type: 'language', fallback: 'none'});
  function list(field, codes, selected) {
    const options = [...codes].sort((a,b) => display(a).localeCompare(display(b), turkish ? 'tr' : 'en'));
    field.replaceChildren(...options.map(code => new Option(display(code), code)));
    if (options.includes(selected)) field.value = selected;
  }
  const extra = new Set(), more = get('more'), dry = get('dry');
  const direct = (a,b) => Boolean(pairs.get(a)?.has(b));
  const via = (a,b) => a !== b && (direct(a,b) || (direct(a,'en') && direct('en',b)));
  const hub = code => code === 'en' || (direct(code,'en') && direct('en',code));
  function extras() {
    const a = source.value, b = target.value;
    extra.delete(a);
    extra.delete(b);
    const free = [...names.keys()].filter(c => hub(c) && !extra.has(c) && c !== a && c !== b);
    list(more,free,'');
    more.disabled = !free.length || !hub(a) || !hub(b);
    more.prepend(new Option(more.disabled ? t('Başka dil yok','No more languages') : t('Dil seç…','Choose a language…'),''));
    more.value = '';
    get('chips').replaceChildren(...[...extra].map(code => {
      const chip = document.createElement('button');
      chip.textContent = display(code) + '   ×';
      chip.setAttribute('aria-label',t('Kaldır','Remove') + ' ' + display(code));
      chip.onclick = () => { extra.delete(code); extras(); update(); more.focus(); };
      return chip;
    }));
  }
  function update() {
    const a = source.value, b = target.value;
    const codes = [a,b,...extra];
    const multi = codes.length > 2;
    const enabled = codes.every(c => safe(c) && names.has(c)) && new Set(codes).size === codes.length &&
      (multi ? codes.every(hub) : via(a,b));
    const reversible = enabled && via(b,a);
    get('swap').disabled = !reversible;
    both.disabled = !reversible || multi;
    get('bothLabel').hidden = multi;
    if (!reversible) both.checked = false;
    get('copied').textContent = command.textContent = get('launch').textContent = '';
    copy.disabled = !enabled;
    if (!enabled) return;
    const windows = platform.value === 'windows', linux = platform.value === 'linux';
    const cli = windows ? 'python sozly.py' : 'python3 sozly.py';
    const pivot = !direct(a,b) || (both.checked && !direct(b,a));
    const count = multi ? 2 * codes.filter(c => c !== 'en').length
      : (direct(a,b) ? 1 : 2) + (both.checked ? (direct(b,a) ? 1 : 2) : 0);
    get('pair').textContent = (multi ? codes.length + t(' dil',' languages')
      : (a + (both.checked ? ' ↔ ' : ' → ') + b).toUpperCase());
    get('count').textContent = count + t(' model + OCR', count === 1 ? ' model + OCR' : ' models + OCR');
    get('reverse').textContent = multi
      ? t('Her dil ile İngilizce arasındaki iki yön kurulur. Diğer dil çiftleri İngilizce üzerinden çevrilir. Bu, çeviri kalitesini etkileyebilir.',
          'Two directions are set up between each language and English. Other pairs translate through English, which can affect quality.')
      : pivot ? t('Doğrudan model yok. İngilizce ara dil olarak kullanılacak.',
                    'No direct model. Translation will go through English.')
      : t('Her yön için ayrı model ve kaynak dilin OCR verisi gerekir.',
          'Each direction needs its own model and source OCR data.');
    const args = multi ? '--languages ' + codes.join(',') : '--pair ' + a + '-' + b + (both.checked ? ' --both' : '');
    command.textContent = cli + ' setup ' + args + (dry.checked ? ' --dry-run' : '');
    get('launch').textContent = cli + (linux ? ' run --ui gtk' : ' run --ui portable');
    get('guide').href = linux ? '../INSTALL.md' : '../PORTABLE.md';
  }
  function targets(selected) {
    const a = source.value;
    const choices = [...names.keys()].filter(b => via(a,b));
    list(target, choices, choices.includes(selected) ? selected : a === 'en' ? 'tr' : 'en');
    extras();
    update();
  }
  function localize(lang) {
    const a = source.value || 'en', b = target.value || 'tr';
    turkish = lang === 'tr';
    document.documentElement.lang = lang;
    document.title = 'Sozly · ' + t('Kurulum', 'Setup');
    for (const el of elements) el.textContent = (turkish ? tr : en)[el.dataset.i];
    for (const code of ['tr','en']) get(code).setAttribute('aria-pressed', String(lang === code));
    const swap = t('Dilleri değiştir','Swap languages');
    get('swap').setAttribute('aria-label', swap);
    get('swap').title = swap;
    get('readme').href = 'https://github.com/emirhann46/Sozly/blob/main/' + t('README.tr.md','README.md');
    const count = [...pairs.values()].reduce((n, to) => n + to.size, 0);
    get('summary').textContent = names.size + t(' dil · ', ' languages · ') + count + t(' doğrudan yön', ' direct pairs');
    list(source, pairs.keys(), a);
    targets(b);
  }
  source.onchange = () => targets(target.value);
  target.onchange = () => {extras(); update();};
  both.onchange = dry.onchange = platform.onchange = update;
  more.onchange = () => {
    const code = more.value;
    if (!safe(code) || !names.has(code) || !hub(code)) return;
    extra.add(code);
    extras();
    update();
  };
  get('swap').onclick = () => {
    const a = source.value, b = target.value;
    if (!via(b,a)) return;
    source.value = b;
    targets(a);
  };
  get('tr').onclick = () => localize('tr');
  get('en').onclick = () => localize('en');
  copy.onclick = async () => {
    update();
    const text = command.textContent;
    if (!text) return;
    let copied = false;
    try {
      await navigator.clipboard.writeText(text);
      copied = true;
    } catch {
      const range = document.createRange(), selection = window.getSelection();
      range.selectNodeContents(command);
      selection.removeAllRanges();
      selection.addRange(range);
      try { copied = document.execCommand('copy'); } catch {}
      if (copied) selection.removeAllRanges();
    }
    if (command.textContent === text) get('copied').textContent = copied
      ? t('Kopyalandı.', 'Copied.')
      : t('Komut seçildi. Ctrl+C veya ⌘C kullan.', 'Selected. Press Ctrl+C or ⌘C.');
  };
  platform.value = /Win/i.test(navigator.platform) ? 'windows' : /Mac/i.test(navigator.platform) ? 'mac' : 'linux';
  localize(navigator.language.startsWith('tr') ? 'tr' : 'en');
})();
