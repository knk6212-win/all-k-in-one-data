/* All K in One: is this shop official?
   Everything here runs in your browser. It compares the words you type with a list and sends nothing anywhere.
   앱의 check.dart를 옮긴 것이다. 한쪽을 고치면 다른 쪽도 고치고 check_test.mjs를 돌린다. */
(function () {
  'use strict';

  /* 만들 때 data/sellers.json이 들어온다 */
  const DATA = __SELLERS__;

  const COUNTRY = {
    uk: { title: 'UK', where: 'in the UK' },
    canada: { title: 'Canada', where: 'in Canada' },
    australia: { title: 'Australia', where: 'in Australia' },
  };

  /* 이 홈페이지의 상품이 이어지는 판매처와, 브랜드가 직접 하는 것을 확인한 가게 */
  const SHOPS = {
    'COKODIVE': 'cokodive.com',
    'haruharu wonder': 'haruharuwonder.com',
    'OLIVE YOUNG Global': 'global.oliveyoung.com',
    'Hurom Canada': 'hurom.ca',
    'W Concept': 'wconcept.com',
    'Beauty of Joseon': 'beautyofjoseon.com',
    'SUSUMU': 'thesusumu.com',
  };
  const ALSO = { 'Hurom Canada': ['Hurom'] };

  /* 브랜드가 직접 하는 가게: 제목과 글 */
  const OWN = {
    'haruharu wonder': ['haruharu wonder\'s own shop', 'The brand runs this shop itself. Our haruharu wonder items open at OLIVE YOUNG Global.'],
    'Hurom Canada': ['Hurom\'s own shop for Canada', 'This is the brand\'s official shop for Canada. Our list has no juicers now.'],
    'Beauty of Joseon': ['Beauty of Joseon\'s own shop', 'The brand runs this shop itself. Our Beauty of Joseon items open here.'],
    'SUSUMU': ['SUSUMU\'s own shop', 'The brand runs this shop itself, for customers outside Korea. Our SUSUMU items open here.'],
  };

  /* 우리가 고른 가게: 이 홈페이지의 무엇이 열리는지, 아직 모르는 것은 무엇인지 */
  const CHOSEN = {
    'COKODIVE': ['The light sticks, season\'s greetings and Korean gifts', 'it is not one of the agencies\' own shops'],
    'OLIVE YOUNG Global': ['The K-pop albums and some of the beauty items', 'we have no list from their agencies or brands yet'],
    'W Concept': ['Most of the clothes', 'we have not asked their brands whether they supply it'],
  };

  /* 같은 회사의 다른 나라 가게 */
  const SISTERS = {
    'hurom.com': ['named', 'Hurom\'s own shop for the US', 'It belongs to the same company as hurom.ca, its shop for Canada.'],
    'hurom.co.kr': ['named', 'Hurom\'s own shop in Korea', 'It belongs to the same company as hurom.ca, its shop for Canada.'],
    'susumuservice.com': ['named', 'SUSUMU\'s own shop in Korea', 'It belongs to the same brand as thesusumu.com, its shop for other countries.'],
    'wconcept.co.kr': ['unsure', 'W Concept\'s shop for Korea', 'It sends only within Korea. Our clothes open at wconcept.com, its shop for other countries.'],
  };

  const where = (s) => (s.in ? COUNTRY[s.in].where : 'for international orders');
  const under = (host, owner) => host === owner || host.endsWith('.' + owner);
  const placeText = (at) => (at.includes('*') ? at.split('/')[0] : at);
  const and = (all) => (all.length < 2 ? all.join('') : all.slice(0, -1).join(', ') + ' and ' + all[all.length - 1]);
  const unique = (all) => [...new Set(all)];
  const day = (iso) => {
    const [y, m, d] = iso.split('-').map(Number);
    return d + ' ' + ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m - 1] + ' ' + y;
  };

  const NEED_ADDRESS = {
    mark: 'unsure',
    title: 'We need the shop\'s address',
    text: ['Copy the address from your browser and paste it here. Anyone can use a name, so the address is what counts.'],
  };

  function check(text, data) {
    const t = text.length > 2000 ? text.slice(0, 2000) : text;
    if (!t.trim()) return null;
    const link = findLink(t);
    return link !== null ? ofLink(link, data) : ofName(t, data) || NEED_ADDRESS;
  }

  /* ───────── 글에서 주소 찾기 ───────── */

  const BARE = /^(?:[^\s/?#\\]+@)?(?:[\w.%-]|[^\x00-\x7F])+\.[a-z]{2,}\.?(?::\d+)?(?:[/?#\\].*)?$/i;
  const SURELY = /^(?:www\.|[^/?#]+[/?#:@]|[^/?#.]+\.[^/?#.]+\.)/i;
  const ENDINGS = /\.(?:[a-z]{2}|com|net|org|info|biz|shop|store|site|online|shopping|sale|deals|beauty|skin|app|xyz|top|vip|club|live|world|global|asia|link|page|fans|fun|icu|cfd|sbs)$/i;

  const trim = (s) => s
    .replace(/^[([{'\u201C\u2018\u300C*]+/, '')
    .replace(/[.,;:!?)\]}>"'\u2026\u201D\u2019]+$/, '');

  const pieces = (word) => (word.includes('://')
    ? []
    : word.split(/['(){}[\],;|\u201C\u201D\u2018\u2019\u300C\u300D]+/).map(trim));

  function findLink(text) {
    for (const word of text.split(/[\s<>"]+/)) {
      for (const w of [trim(word), ...pieces(word)]) {
        if (BARE.test(w) && (SURELY.test(w) || ENDINGS.test(w))) return w;
      }
      const full = /([a-z][a-z0-9+.-]*):[\\/]{2}.+/i.exec(word);
      if (full) {
        const http = /https?$/i.exec(full[1]);
        return trim(word.slice(full.index + (http ? http.index : 0)));
      }
    }
    return null;
  }

  const decode = (s) => {
    try {
      return decodeURIComponent(s);
    } catch (_) {
      return s;
    }
  };

  /* 주소를 읽는다. 브라우저마다 다르게 읽을 수 있는 것은 읽지 않고 이상한 주소로 본다. */
  function readLink(raw) {
    let s = raw;
    const scheme = /^([a-z][a-z0-9+.-]*):[\\/]{2,}/i.exec(s);
    if (scheme) {
      const name = scheme[1].toLowerCase();
      if (name !== 'https' && name !== 'http') return { odd: 'other' };
      s = s.slice(scheme[0].length);
    }
    s = s.split('#')[0];
    if (raw.split(/[?#]/)[0].includes('\\')) return { odd: 'other' };
    const ask = s.indexOf('?');
    const place = (ask < 0 ? s : s.slice(0, ask)).split('/');

    let host = place[0];
    if (host.includes('@')) return { odd: 'sign' };
    if (/[^\x00-\x7F]/.test(host)) return { odd: 'letters' };
    host = host.toLowerCase().replace(/:(?:80|443)?$/, '').replace(/\.$/, '');
    if (host.split('.').some((part) => part.startsWith('xn--'))) return { odd: 'letters' };
    if (!/^[a-z0-9_-]+(\.[a-z0-9_-]+)*\.[a-z]{2,}$/.test(host)) return { odd: 'other' };

    const path = [];
    for (const part of place.slice(1)) {
      const p = decode(part).toLowerCase();
      if (p === '.' || p === '..') return { odd: 'other' };
      path.push(p);
    }
    const query = ask < 0 ? new URLSearchParams() : new URLSearchParams(s.slice(ask + 1));
    return { host, path, query, shown: host.startsWith('www.') ? host.slice(4) : host };
  }

  const isGoogle = (host) => /^(?:www\.)?google\.(?:com|(?:com?\.)?[a-z]{2})$/.test(host);

  /* 다른 앱이 링크를 감싸 보낸 것이면 그 안의 주소 */
  function wrapped(link) {
    let keys = [];
    if (['l.instagram.com', 'l.facebook.com', 'lm.facebook.com'].includes(link.host)) keys = ['u'];
    else if (link.path.length === 1 && link.path[0] === 'url' && isGoogle(link.host)) keys = ['q', 'url'];
    else if (link.path.length === 1 && link.path[0] === 'redirect' && under(link.host, 'youtube.com')) keys = ['q'];
    for (const k of keys) {
      const to = link.query.get(k);
      if (to && /^https?:\/\//i.test(to)) return to;
    }
    return null;
  }

  /* ───────── 주소를 보고 답하기 ───────── */

  function ofLink(raw, data) {
    let link = readLink(raw);
    for (let i = 0; i < 3 && !link.odd; i++) {
      const inside = wrapped(link);
      if (inside === null) break;
      link = readLink(inside);
    }
    if (link.odd) return STRANGE[link.odd];
    return inLists(link, data) || official(link, data) || ours(link.host) || onward(link) || crowd(link, data) ||
      otherPart(link, data) || alike(link, data) || unknown(link, data);
  }

  const STRANGE = {
    letters: {
      mark: 'careful',
      title: 'Unusual letters in this address',
      text: ['Some letters look like others and can hide the real name. Do not enter a password or card there unless you are sure whose page it is.'],
    },
    sign: {
      mark: 'careful',
      title: 'The name in front is not the shop',
      text: ['This address has an @ sign in it. What comes before the @ is not where the page is. Do not enter a password or card there.'],
    },
    other: {
      mark: 'careful',
      title: 'This address looks unusual',
      text: ['Shop addresses do not normally look like this. Do not enter a password or card there unless you are sure whose page it is.'],
    },
  };

  function isAt(link, at) {
    const parts = at.split('/');
    if (!under(link.host, parts[0]) || link.path.length < parts.length - 1) return false;
    for (let i = 1; i < parts.length; i++) {
      if (parts[i] !== '*' && parts[i] !== link.path[i - 1]) return false;
    }
    return true;
  }

  function inLists(link, data) {
    const by = [];
    let place = null;
    for (const b of data.brands) {
      if (under(link.host, b.site)) {
        return {
          mark: 'named',
          title: b.name + '\'s own website',
          text: ['This website belongs to ' + b.name + ' itself.'],
          address: link.shown,
          ways: [['Open ' + b.site, 'https://' + b.site]],
          sources: lists([b]),
        };
      }
      for (const s of b.shops) {
        const at = (s.at || []).find((a) => isAt(link, a));
        if (at === undefined) continue;
        if (place === null) place = at.includes('/') ? placeText(at) : link.shown;
        by.push([b, s]);
      }
    }
    return by.length ? ofShop(by, place) : null;
  }

  function ofShop(by, address) {
    const [brand, seller] = by[0];
    const ways = by.filter(([, s]) => s.url).map(([b, s]) => [b.name + (s.own ? ' on ' : ' at ') + s.name, s.url]);
    const brands = unique(by.map(([b]) => b));
    if (seller.own) {
      return {
        mark: 'named',
        title: brand.name + '\'s own store on ' + seller.name,
        text: [brand.name + ' lists it as its official mall ' + where(seller) + '.'],
        address,
        ways,
        sources: lists(brands),
      };
    }
    return {
      mark: 'named',
      title: 'Named by ' + and(brands.map((b) => b.name)),
      text: [sentences(by), 'Some shops also host other sellers, so check who sells the item before you pay.'],
      address,
      ways,
      sources: lists(brands),
    };
  }

  const lists = (brands) => brands.map((b) => [b.name + '\'s list, read on ' + day(b.checked), b.page]);

  /* COSRX lists Boots as an authorised seller in the UK. SKIN1004 also lists it as one of its stores. */
  function sentences(by) {
    const all = [];
    for (const name of unique(by.map(([, s]) => s.name))) {
      let first = null;
      for (const b of unique(by.filter(([, s]) => s.name === name).map(([x]) => x))) {
        const place = and(by.filter(([x, s]) => x === b && s.name === name).map(([, s]) => where(s)));
        all.push(first === null
          ? b.name + ' lists ' + name + ' as ' + b.says + ' ' + place + '.'
          : b.name + ' also lists it as ' + b.says + (place === first ? '' : ' ' + place) + '.');
        if (first === null) first = place;
      }
    }
    return all.join(' ');
  }

  const open = (o) => (o.url ? [['Open ' + o.name, o.url]] : []);
  const basis = (o) => [['Where ' + o.by + ' says so, read on ' + day(o.checked), o.page]];

  function official(link, data) {
    for (const o of data.official) {
      if (o.at.some((a) => isAt(link, a))) return ofOfficial(o, data, link.shown, false);
    }
    for (const o of data.official) {
      if (!(o.old || []).some((a) => isAt(link, a))) continue;
      return {
        mark: 'named',
        title: 'An old address of ' + o.name,
        text: [o.by + '\'s official shop is at ' + o.at[0] + ' now. Check that you land there before you pay.'],
        address: link.shown,
        ways: open(o),
        sources: basis(o),
      };
    }
    for (const o of data.official) {
      if (!(o.sites || []).some((s) => under(link.host, s))) continue;
      return {
        mark: 'unsure',
        title: 'Not the shop itself',
        text: ['This website belongs to the company behind ' + o.name + '. The shop is at ' + o.at[0] + '.'],
        address: link.shown,
        ways: open(o),
        sources: basis(o),
      };
    }
    return null;
  }

  const names = (artist) => artist.split('|');
  const some = (all) => (all.length <= 9 ? and(all) : all.slice(0, 8).join(', ') + ' and more');

  function ofOfficial(o, data, address, typedName) {
    if (o.closed) {
      const next = data.official.find((x) => x.name === o.instead);
      return {
        mark: 'careful',
        title: 'Closed to new orders',
        text: [o.about, ...(next ? [next.by + '\'s other official shop is ' + next.name + ', at ' + next.at[0] + '.'] : [])],
        address: address || o.at[0],
        ways: next ? open(next) : [],
        sources: basis(o),
      };
    }
    const text = [o.about];
    if (typedName) text.push('The address is ' + o.at[0] + '. Check that your page has the same one before you pay.');
    if (o.artists && o.artists.length) text.push('Artists there include ' + some(o.artists.map((a) => names(a)[0])) + '.');
    return {
      mark: 'named',
      title: o.by + '\'s official K-pop shop',
      text,
      address: address || o.at[0],
      ways: open(o),
      sources: basis(o),
    };
  }

  /* 이름이 흔한 영어 낱말이기도 한 그룹 */
  const PLAIN_WORDS = ['twice', 'treasure', 'winner'];

  function ofArtist(text, data) {
    const said = saidIn(text);
    if (wordsOf(text).length > 1 && !/album|stick|merch|goods|official|shop|store|k-?pop|\bcds?\b/i.test(text)) {
      for (const w of PLAIN_WORDS) if (!text.includes(w.toUpperCase())) said.delete(w);
    }
    let name = null;
    let longest = 0;
    let found = [];
    for (const o of data.official) {
      if (o.closed) continue;
      for (const a of o.artists || []) {
        const all = names(a);
        const n = longestIn(all, said);
        if (n === 0 || n < longest || (n === longest && all[0] !== name)) continue;
        if (n > longest) found = [];
        longest = n;
        name = all[0];
        found.push(o);
      }
    }
    if (name === null) return null;
    /* 여러 소속사의 것을 함께 파는 가게는 뒤로 보낸다 */
    found = found.map((o, i) => [o, i]).sort((a, b) => a[0].artists.length - b[0].artists.length || a[1] - b[1]).map(([o]) => o);
    const [first, ...others] = found;
    return {
      mark: 'named',
      title: (found.length === 1 ? 'Official shop for ' : 'Official shops for ') + name,
      text: [first.name + ': ' + first.about,
        ...others.map((o) => o.name + ', run by ' + o.by + '\'s company, sells ' + name + ' goods too.')],
      address: and(found.map((o) => o.at[0])),
      ways: found.flatMap(open),
      sources: found.flatMap(basis),
      artist: name,
    };
  }

  function ours(host, typedName) {
    for (const [name, at] of Object.entries(SHOPS)) {
      if (!under(host, at)) continue;
      const same = typedName ? ' Check that your page has this address.' : '';
      if (OWN[name]) return { mark: 'named', title: OWN[name][0], text: [OWN[name][1] + same], address: at };
      const [what, but] = CHOSEN[name];
      return {
        mark: 'linked',
        title: 'A shop this site links to',
        text: [what + ' on this site open at ' + name + '. We chose it ourselves: ' + but + '.' + same],
        address: at,
      };
    }
    for (const [at, [mark, title, text]] of Object.entries(SISTERS)) {
      if (under(host, at)) return { mark, title, text: [text], address: at };
    }
    return null;
  }

  const LEADS_ON = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'is.gd', 'ow.ly', 'buff.ly', 'rebrand.ly', 'cutt.ly', 'rb.gy', 't.ly',
    'shorturl.at', 'linktr.ee', 'beacons.ai', 'lnk.bio', 'bio.link', 'linkin.bio', 'msha.ke', 'solo.to', 'bio.site',
    'lnk.to', 'onelink.me', 'app.link', 'page.link', 'liketk.it', 'rstyle.me', 'share.google', 'search.app', 'g.co',
    'bing.com', 'duckduckgo.com', 'naver.me'];

  const onward = (link) => (isGoogle(link.host) || LEADS_ON.some((h) => under(link.host, h))
    ? {
      mark: 'unsure',
      title: 'This link hides the shop',
      text: ['It only leads on to another page. If you trust who sent it, open it, then copy the address you land on and check that.'],
      address: link.shown,
    }
    : null);

  const MARKETS = {
    'Amazon': ['amazon.com', 'amazon.co.uk', 'amazon.ca', 'amazon.com.au', 'amazon.ie', 'amazon.co.jp', 'amazon.de', 'amazon.fr',
      'amazon.it', 'amazon.es', 'amazon.nl', 'amazon.se', 'amazon.pl', 'amazon.com.be', 'amazon.sg', 'amazon.ae',
      'amazon.in', 'amazon.com.mx', 'amazon.com.br', 'amzn.to', 'amzn.eu', 'amzn.asia', 'a.co'],
    'eBay': ['ebay.com', 'ebay.co.uk', 'ebay.ca', 'ebay.com.au', 'ebay.ie', 'ebay.de', 'ebay.fr', 'ebay.it', 'ebay.es', 'ebay.us'],
    'AliExpress': ['aliexpress.com', 'aliexpress.us'],
    'Temu': ['temu.com', 'temu.to'],
    'Etsy': ['etsy.com', 'etsy.me'],
    'Walmart': ['walmart.com', 'walmart.ca'],
    'SHEIN': ['shein.com', 'shein.co.uk', 'shein.com.au'],
    'TikTok': ['tiktok.com'],
    'Coupang': ['coupang.com'],
    'Naver Smart Store': ['smartstore.naver.com', 'brand.naver.com', 'shopping.naver.com'],
    'Gmarket': ['gmarket.co.kr'],
    'Bunjang': ['bunjang.co.kr', 'globalbunjang.com'],
    'Pocamarket': ['pocamarket.com'],
    'Shopee': ['shopee.sg', 'shopee.com.my', 'shopee.ph', 'shopee.co.id', 'shopee.co.th', 'shopee.vn', 'shopee.tw', 'shopee.com.br'],
    'Lazada': ['lazada.sg', 'lazada.com.my', 'lazada.com.ph', 'lazada.co.id', 'lazada.co.th', 'lazada.vn'],
    'Carousell': ['carousell.com', 'carousell.sg', 'carousell.com.my', 'carousell.ph', 'carousell.com.hk'],
    'Depop': ['depop.com'],
    'Vinted': ['vinted.co.uk', 'vinted.com', 'vinted.ie', 'vinted.fr', 'vinted.de'],
    'Mercari': ['mercari.com'],
    'Gumtree': ['gumtree.com', 'gumtree.com.au'],
    'Kijiji': ['kijiji.ca'],
    'Poshmark': ['poshmark.com', 'poshmark.ca'],
    'OnBuy': ['onbuy.com'],
    'Shop': ['shop.app'],
  };
  const OFTEN_COPIED = ['Amazon', 'eBay', 'AliExpress', 'Temu', 'Walmart', 'TikTok', 'Coupang'];
  const SOCIAL = {
    'Instagram': ['instagram.com', 'instagr.am'],
    'Threads': ['threads.net', 'threads.com'],
    'Facebook': ['facebook.com', 'fb.com', 'fb.me'],
    'YouTube': ['youtube.com', 'youtu.be'],
    'Pinterest': ['pinterest.com', 'pinterest.co.uk', 'pinterest.ca', 'pinterest.com.au', 'pin.it'],
    'X': ['x.com', 'twitter.com'],
    'Reddit': ['reddit.com', 'redd.it'],
    'Google': ['docs.google.com', 'forms.gle', 'sites.google.com', 'drive.google.com'],
    'Carrd': ['carrd.co'],
  };
  const CROWDS = Object.assign({}, MARKETS, SOCIAL);

  function crowd(link, data) {
    for (const [name, at] of Object.entries(CROWDS)) {
      if (at.some((a) => under(link.host, a))) return ofCrowd(name, data, link.shown);
    }
    return null;
  }

  function ofCrowd(name, data, address) {
    const own = data.brands.flatMap((b) => b.shops.filter((s) => s.own && s.name === name).map((s) => [b, s]));
    const social = Object.prototype.hasOwnProperty.call(SOCIAL, name);
    return {
      mark: 'unsure',
      title: social ? 'Anyone can make a page on ' + name : 'Many sellers use ' + name,
      text: [social
        ? 'A page there does not show that a shop is official. Look for the shop\'s own address and check that.'
        : 'The address alone does not tell us who sells the item. Look for the seller\'s name on the page.',
      ...(own.length ? [own.map(([b, s]) => b.name + ' has its official mall there ' + where(s) + '.').join(' ')] : [])],
      address,
      ways: own.filter(([, s]) => s.url).map(([b, s]) => [b.name + ' on ' + s.name + (s.in ? ', ' + COUNTRY[s.in].title : ''), s.url]),
      sources: lists(unique(own.map(([b]) => b))),
    };
  }

  /* 목록에 있는 누리집이지만 목록이 가리키는 칸은 아닌 곳 */
  function otherPart(link, data) {
    for (const b of data.brands) {
      for (const s of b.shops) {
        for (const a of s.at || []) {
          const host = a.split('/')[0];
          if (label(link.host) !== label(host) || (!under(link.host, host) && !under(host, link.shown))) continue;
          return {
            mark: 'unsure',
            title: 'Not the page on the list',
            text: [b.name + ' gives ' + a + ' for ' + s.name + '. This is another part of the same website.'],
            address: link.shown,
            ways: s.url ? [[b.name + ' at ' + s.name, s.url]] : [],
            sources: lists([b]),
          };
        }
      }
    }
    return null;
  }

  function unknown(link, data) {
    const have = [];
    if (data.official.length) have.push('For K-pop we know the shops run by ' + and(unique(data.official.map((o) => o.by))) + '.');
    have.push(data.brands.length
      ? 'For beauty we have the lists of ' + and(data.brands.map((b) => b.name)) + ' for the UK, Canada, Australia and international orders.'
      : 'We have no lists from brands right now.');
    return {
      mark: 'unsure',
      title: 'We can\'t confirm this shop',
      text: ['It is not on the lists we have. That alone does not mean something is wrong with it.', have.join(' ')],
      address: link.shown,
    };
  }

  /* ───────── 아는 주소와 헷갈리는 주소 ───────── */

  function label(host) {
    const parts = host.split('.');
    const n = parts.length;
    const two = n > 2 && parts[n - 1].length === 2 && ['co', 'com', 'org', 'net', 'or', 'ne'].includes(parts[n - 2]);
    return parts[n - (two ? 3 : 2)];
  }

  const isCrowd = (at) => Object.values(CROWDS).some((all) => all.some((a) => under(at.split('/')[0], a)));

  function namesakes(o) {
    const own = unique([...o.at, ...(o.old || [])].map((a) => a.split('/')[0])).filter((h) => label(h).length >= 5);
    return own.concat((o.sites || []).filter((s) => label(s).length >= 5 && own.some((h) => label(h).startsWith(label(s)))));
  }

  const fold = (s) => s.replaceAll('rn', 'm').replaceAll('vv', 'w').replaceAll('0', 'o').replace(/[1i]/g, 'l')
    .replaceAll('5', 's').replaceAll('3', 'e');

  function oneOff(a, b) {
    if (a.length > b.length) return oneOff(b, a);
    if (b.length - a.length > 1) return false;
    let i = 0;
    while (i < a.length && a[i] === b[i]) i++;
    if (a.length < b.length) return a.slice(i) === b.slice(i + 1);
    if (i === a.length) return false;
    return a.slice(i + 1) === b.slice(i + 1) ||
      (i + 1 < a.length && a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2));
  }

  function alike(link, data) {
    const know = (says, host, more) => Object.assign({ says, host, label: label(host), rare: false, url: null, open: null }, more);
    const known = [
      ...data.brands.map((b) => know(b.name + '\'s own website is ' + b.site + '.', b.site, { rare: true })),
      ...data.brands.flatMap((b) => b.shops.filter((s) => !s.own).flatMap((s) => (s.at || []).filter((a) => !isCrowd(a))
        .map((a) => know('We know ' + s.name + ' as ' + a + '.', a.split('/')[0], { url: s.url })))),
      ...data.official.filter((o) => !o.closed).flatMap((o) => namesakes(o)
        .map((host) => know('We know ' + o.name + ' as ' + o.at[0] + '.', host, { rare: label(host).length >= 6, url: o.url, open: o.name }))),
      ...Object.entries(SHOPS).map(([name, at]) => know('We know ' + name + ' as ' + at + '.', at)),
      ...OFTEN_COPIED.map((name) => know('We know ' + name + ' as ' + MARKETS[name][0] + '.', MARKETS[name][0])),
    ];
    const main = label(link.host);
    const plain = main.replaceAll('-', '');
    /* 우리가 아는 이름과 한 글자 다른 흔한 낱말 */
    if (/^(?:reverse|[a-vx-z]?-?concept)$/.test(main)) return null;
    const parts = link.host.split('.').slice(0, -1);
    const words = new Set(parts.flatMap((p) => p.split('-')));
    const say = (k, how) => ({
      mark: 'careful',
      title: 'Not the address we know',
      text: [k.says + ' ' + how],
      address: link.shown,
      ways: [['Open ' + (k.open || k.host), k.url || 'https://' + k.host]],
    });
    for (const k of known) {
      if (main === k.label) {
        return say(k, 'This one ends differently. It may be their page for another country, or belong to someone else. Check before you pay.');
      }
    }
    for (const k of known) {
      const long = k.rare || k.label.length >= 8;
      if (plain === k.label.replaceAll('-', '') || fold(plain) === fold(k.label) || (long && oneOff(plain, k.label))) {
        return say(k, 'This one is spelled differently. Check every letter before you pay.');
      }
    }
    for (const k of known) {
      const long = k.rare || k.label.length >= 7;
      if (words.has(k.label) || (long && parts.some((p) => p.includes(k.label)))) {
        return say(k, 'This one has the name in it. It may be another page of theirs, or belong to someone else. Check before you pay.');
      }
    }
    return null;
  }

  /* ───────── 이름을 보고 답하기 ───────── */

  const wordsOf = (s) => s.toLowerCase().replaceAll('&', ' and ').match(/[a-z0-9]+/g) || [];

  function saidIn(text) {
    const words = wordsOf(text);
    const said = new Set();
    for (let i = 0; i < words.length; i++) {
      for (let j = i + 1; j <= words.length && j <= i + 5; j++) said.add(words.slice(i, j).join(''));
    }
    return said;
  }

  const longestIn = (all, said) => all.map((n) => wordsOf(n).join('')).filter((n) => said.has(n))
    .reduce((longest, n) => Math.max(longest, n.length), 0);

  function ofName(text, data) {
    const said = saidIn(text);
    let best = 0;
    let by = [];
    for (const b of data.brands) {
      for (const s of b.shops) {
        if (s.own) continue;
        const n = longestIn([s.name, ...(s.also || [])], said);
        if (n === 0 || n < best) continue;
        if (n > best) by = [];
        best = n;
        by.push([b, s]);
      }
    }
    let other = null;
    let most = best;
    const consider = (all, say) => {
      const n = longestIn(all, said);
      if (n > most) [most, other] = [n, say];
    };
    for (const o of data.official) consider([o.name, ...(o.also || [])], () => ofOfficial(o, data, null, true));
    for (const [name, at] of Object.entries(SHOPS)) consider([name, ...(ALSO[name] || [])], () => ours(at, true));
    for (const name of Object.keys(CROWDS)) {
      if (name.length > 3 && name !== 'Shop') consider([name], () => ofCrowd(name, data));
    }
    if (other) return other();
    if (by.length) return ofNames(by);
    for (const b of data.brands) {
      if (longestIn([b.name, ...(b.also || [])], said) === 0) continue;
      return {
        mark: 'named',
        title: b.name + '\'s own website is ' + b.site,
        text: [b.name + ' also names the shops that sell it, country by country. You can see them on our Official shops page.'],
        address: b.site,
        ways: [['Open ' + b.site, 'https://' + b.site]],
        sources: lists([b]),
      };
    }
    return ofArtist(text, data);
  }

  function ofNames(by) {
    const found = ofShop(by, null);
    const at = unique(by.filter(([, s]) => (s.at || []).length).map(([, s]) => s.at[0]));
    const address = at.length === 0
      ? 'The list gives no web address for it.'
      : at.length === 1
        ? 'The address is ' + at[0] + '. Check that your page has the same one before you pay.'
        : 'The addresses are ' + and(at) + '. Check that your page has one of them before you pay.';
    return Object.assign({}, found, { text: [sentences(by), address], address: at.length === 1 ? at[0] : null });
  }

  /* ───────── 화면 ───────── */

  /* 새 탭에서 열린다는 그림. build.py의 OUT과 같다 */
  function newTab() {
    const at = (tag, all) => {
      const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
      for (const [k, v] of Object.entries(all)) e.setAttribute(k, v);
      return e;
    };
    const svg = at('svg', { class: 'out', viewBox: '0 0 16 16', width: 16, height: 16, role: 'img', 'aria-label': '(opens in a new tab)' });
    svg.append(at('path', { d: 'M6 3H3v10h10v-3M9 2.8h4.2V7M13 3 7 9', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.7, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
    return svg;
  }

  function put(box, verdict) {
    const make = (tag, cls, text) => {
      const e = document.createElement(tag);
      if (cls) e.className = cls;
      if (text) e.textContent = text.replace(/(\w)'(?=\w|\s|[.,;:)]|$)/g, '$1\u2019');
      return e;
    };
    const card = make('div', 'verdict ' + verdict.mark);
    card.append(make('h3', '', verdict.title));
    if (verdict.address) card.append(make('p', 'address', verdict.address));
    for (const t of verdict.text) card.append(make('p', '', t));
    const link = (cls, [text, url]) => {
      const a = make('a', cls, text);
      a.href = url;
      a.target = '_blank';
      a.rel = 'noopener';
      a.append(newTab());
      return a;
    };
    if ((verdict.ways || []).length) {
      const row = make('p', 'ways');
      for (const w of verdict.ways) row.append(link('button light', w), ' ');
      card.append(row);
    }
    for (const s of verdict.sources || []) {
      const p = make('p', 'source');
      p.append(link('', s));
      card.append(p);
    }
    box.replaceChildren(card);
  }

  if (typeof document !== 'undefined') {
    const form = document.getElementById('check');
    if (form) {
      const box = document.getElementById('answer');
      const field = form.elements.shop;
      form.hidden = false;
      form.addEventListener('submit', (e) => {
        e.preventDefault();
        const verdict = check(field.value, DATA);
        if (verdict) {
          put(box, verdict);
        } else {
          box.replaceChildren();
          field.focus();
        }
      });
      for (const b of form.querySelectorAll('button[data-try]')) {
        b.addEventListener('click', () => {
          field.value = b.dataset.try;
          put(box, check(field.value, DATA));
        });
      }
    }
  }

  /* 시험할 때만 쓴다(check_test.mjs) */
  if (typeof globalThis !== 'undefined' && globalThis.ALLK_TEST) globalThis.ALLK_TEST({ check, findLink, ofArtist, DATA, SHOPS });
})();
