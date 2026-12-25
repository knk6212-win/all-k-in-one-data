/* check.js의 시험. 앱의 check_test.dart에 있는 것과 같은 보기를 넣어, 앱과 홈페이지가 같은 답을 하는지 본다.
   사용: node site/check_test.mjs */
import { strict as assert } from 'node:assert';
import { readFileSync } from 'node:fs';

const here = new URL('.', import.meta.url);
const code = readFileSync(new URL('check.js', here), 'utf8')
  .replace('__SELLERS__', () => readFileSync(new URL('data/sellers.json', here), 'utf8'));
let kit = null;
globalThis.ALLK_TEST = (k) => { kit = k; };
(0, eval)(code);
const { check, ofArtist, DATA, SHOPS } = kit;

let n = 0;
const see = (text) => { n += 1; return check(text, DATA); };
const said = (v) => v.text.join('\n\n');

const SAME = [
  'boots.com', 'BOOTS.COM', 'www.boots.com', 'https://www.boots.com/cosrx-snail-mucin', 'http://boots.com/',
  'https://boots.com:443/x', 'https://boots.com./x', '(https://www.boots.com/x)', 'boots.com,', '"boots.com"',
  '(boots.com)', "'boots.com'", '\u201Cboots.com\u201D', '[boots.com].', 'yes,boots.com;', '*https://boots.com/x',
  'Look at this! https://www.boots.com/cosrx?x=1#top\nSent from my phone', 'Snail Essencehttps://www.boots.com/x.',
  'https://l.instagram.com/?u=https%3A%2F%2Fwww.boots.com%2Fcosrx&e=AT0',
  'https://www.google.com/url?q=https://boots.com/x&sa=D',
  'https://www.google.co.uk/url?sa=t&url=https%3A%2F%2Fwww.boots.com%2F',
  'https://www.youtube.com/redirect?q=https%3A%2F%2Fboots.com',
];

const TRICKS = [
  'https://boots.com.sale.example/x', 'https://boots.com@evil.example/x', 'boots.com@evil.example/x',
  'https://evil.example/boots.com', 'https://evil.example/?to=https://www.boots.com',
  'evil.example/?to=https://www.boots.com', 'https://evil.example#@boots.com', 'https://evil.example/@boots.com',
  'https://boots-com.shop', 'https://notboots.com', 'https://b\u043E\u043Ets.com', 'b\u043E\u043Ets.com',
  'https://xn--bts-5cda.com', 'https://boots\u3002com.evil.example', 'https://boots.com\u200B.evil.example',
  "https:\\\\boots.com", "https://boots.com\\@evil.example", "https://evil.example\\@boots.com",
  'https://boots.com%2eevil.example', 'https://boots.com%00.evil.example', 'https://boots.com;evil.example',
  'https://boots..com', 'https://www.tiktok.com/@cosrx_ukk', 'https://www.tiktok.com/@cosrx_uk_',
  'https://www.tiktok.com/@cosrx_uk/../@evil', 'https://www.tiktok.com/@cosrx_uk/%2e%2e/@evil',
  'https://www.tiktok.com/@cosrx_uk%2F..%2F@evil', 'https://www.tiktok.com//@cosrx_uk',
  'https://www.tiktok.com/?x=/@cosrx_uk', 'https://www.instagram.com/atomicaau_/',
  'https://www.instagram.com/p/atomicaau/', 'https://www.sephora.com/product/x?y=/ca',
  'https://www.sephora.com/cambodia', 'https://ca.sephora.com/x', 'https://www.amazon.co.uk/dp/B00PBX3L7K',
  'https://www.amazon.co.uk/stores/COSRX/page/00000000-0000-0000-0000-000000000000',
  'https://www.amazon.com/stores/COSRX/page/67C2B44D-9F05-4F5A-ABCD-ED180E21AD6A', 'ftp://boots.com/x',
  'intent://boots.com#Intent;scheme=https;end', 'file:///boots.com', 'http://127.0.0.1/boots.com',
  'http://2130706433/boots.com', 'https://[::1]/boots.com', 'https://boots.com:8443/x', 'https://boots', 'https://',
  'https://l.instagram.com/?u=https%3A%2F%2Fevil.example%2Fboots.com',
  'https://l.instagram.com/?u=javascript:boots.com', 'https://evil.example/url?q=https://boots.com',
  'https://google.evil.example/url?q=https://boots.com',
];

const COMMON = [
  'asus.com', 'books.com', 'roots.com', 'cowboyboots.com', 'ktown4u.com', 'example.com', 'reverse.com', 'myapp.fans',
  'fans.shop', 'gumtreegifts.com.au', 'www.dr.jart', 'dr.jart/shop', 'kpop.deals', 'concept.com', 'i-concept.com', 'huron.com',
];

const AMAZON = [
  'https://www.amazon.co.uk/dp/B00PBX3L7K', 'https://amzn.to/3xYz', 'amazon', 'Is it on Amazon UK',
];

const SOCIAL = [
  ['https://www.instagram.com/cosrx/', 'Instagram'], ['https://docs.google.com/forms/d/e/1x/viewform', 'Google'],
  ['https://forms.gle/x', 'Google'], ['https://some-group-order.carrd.co', 'Carrd'],
];

const ONWARD = [
  'https://bit.ly/3x', 'https://linktr.ee/cosrx', 'https://www.google.com/search?q=cosrx', 'https://x.app.link/abc',
  'https://share.google/x1Y', 'https://search.app/x1Y',
];

const NAMES = [
  ['Boots', 'boots.com'], ['look fantastic', 'lookfantastic.com'], ['M&S', 'marksandspencer.com'],
  ['marks and spencer', 'marksandspencer.com'], ['T & T', 'tntsupermarket.com'], ['holt renfrew', 'holtrenfrew.com'],
  ['is Olive Young ok?', 'global.oliveyoung.com'], ['Miin Cosmetic', 'miin-cosmetics.com'], ['kiokii', 'kiokii.com'],
];

const NOTHING = [
  'some shop', '???', '가게', 'https', 'Dr.Jart', 'Dr.Althea cream', 'St.Ives', 'v1.2',
];

const AGENCY = [
  ['weverse shop', 'Weverse Shop'], ['HYBE', 'Weverse Shop'], ['JYP SHOP', 'FANS SHOP'], ['fans shop', 'FANS SHOP'],
  ['SMTOWN &STORE', 'SMTOWN &STORE'], ['smtown and store', 'SMTOWN &STORE'], ['SM Entertainment', 'SMTOWN &STORE'],
  ['yg select', 'YG SELECT'], ['cubee', 'CUBEE'], ['FNC store', 'FNC STORE'],
];

const CLOSED = [
  'https://global.shop.smtown.com/products/x', 'smglobalshop.com', 'SMTOWN GLOBAL SHOP',
];

const NOT_SHOP = [
  ['https://weverse.io/enhypen/notice/1', 'shop.weverse.io'], ['https://app.fans/terms', 'app.fans/shop'],
  ['https://www.smtown.com/', 'smtownandstore.com'], ['https://www.ygfamily.com/en', 'ygselect.com'],
];

const COPIES = [
  ['weverse-shop.store', 'We know Weverse Shop as shop.weverse.io.'], ['weversshop.com', 'Weverse'],
  ['weverse.shop', 'We know Weverse Shop as shop.weverse.io.'],
  ['ygselct.com', 'We know YG SELECT as ygselect.com.'], ['ygselect.shop', 'We know YG SELECT as ygselect.com.'],
  ['smtownshop.com', 'We know SMTOWN &STORE as smtownandstore.com.'],
  ['smtown-store.com', 'We know SMTOWN &STORE as smtownandstore.com.'],
  ['thejypshop.store', 'We know FANS SHOP as app.fans/shop.'], ['cubee.shop', 'We know CUBEE as cubee.co.kr.'],
  ['https://shop.weverse.io.sale.example/x', 'We know Weverse Shop'],
];

const NOT_FANS = [
  'https://evil.example/app.fans/shop', 'https://app.fans.evil.example/shop', 'https://app.fans/shopping',
];

const GROUPS = [
  ['Stray Kids', 'Stray Kids', 'app.fans/shop'], ['skz', 'Stray Kids', 'app.fans/shop'],
  ['BTS', 'BTS', 'shop.weverse.io'], ['txt', 'TOMORROW X TOGETHER', 'shop.weverse.io'],
  ['aespa', 'aespa', 'smtownandstore.com and shop.weverse.io'],
  ['NCT 127', 'NCT 127', 'smtownandstore.com and shop.weverse.io'], ['nct', 'NCT', 'smtownandstore.com'],
  ['(G)I-DLE', 'i-dle', 'cubee.co.kr and shop.weverse.io'], ['g idle', 'i-dle', 'cubee.co.kr and shop.weverse.io'],
  ['&TEAM', '&TEAM', 'shop.weverse.io'],
  ["Girls' Generation", "Girls' Generation", 'smtownandstore.com and shop.weverse.io'],
  ['TWICE', 'TWICE', 'app.fans/shop'], ['twice', 'TWICE', 'app.fans/shop'],
  ['where to buy twice albums', 'TWICE', 'app.fans/shop'],
  ['P1Harmony', 'P1Harmony', 'fncstore.com and shop.weverse.io'],
  ['BLACKPINK', 'BLACKPINK', 'ygselect.com and shop.weverse.io'],
];

const NOT_GROUPS = [
  'wash it twice a day', 'a treasure for mum', 'my name is Jun',
];

const NO_FAKE = [
  'boots.com', 'b00ts.com', 'cosrx.shop', 'cosrx-sale.shop', 'example.com', 'amazon.com', 'bit.ly/x', 'cokodive.com',
  'https://a@b.com', 'http://1.2.3.4', 'sephora.com', 'instagram.com', 'cosrx', 'x', 'weverse.shop',
  'smglobalshop.com', 'thejypshop.com', 'weverse.io', 'Stray Kids', 'shop.weverse.io',
];

/* 브랜드가 적어 둔 곳: 목록의 모든 가게 */
for (const b of DATA.brands) {
  assert.equal(see(`https://www.${b.site}/products/x`).title, `${b.name}'s own website`);
  for (const s of b.shops) {
    if (s.url) {
      const v = see(s.url);
      assert.equal(v.mark, 'named', s.url);
      assert.ok(v.title.includes(b.name), s.url);
      assert.ok(v.ways.some(([t, u]) => u === s.url && t === `${b.name} ${s.own ? 'on' : 'at'} ${s.name}`), s.url);
      assert.ok(said(v).includes(s.in ? { uk: 'in the UK', canada: 'in Canada', australia: 'in Australia' }[s.in] : 'for international orders'), s.url);
    }
    for (const at of s.at || []) assert.equal(see(`https://${at.replaceAll('*', 'COSRX')}`).mark, 'named', at);
  }
}

/* 같은 주소를 어떻게 적어도 알아본다 */
for (const text of SAME) {
  const v = see(text);
  assert.equal(v.title, 'Named by COSRX, SKIN1004 and AXIS-Y', text);
  assert.equal(v.address, 'boots.com', text);
}
assert.equal(see('https://m.boots.com/x').address, 'm.boots.com');
{
  const v = see('boots.com');
  assert.ok(said(v).startsWith('COSRX lists Boots as an authorised seller in the UK. SKIN1004 also lists it as one of its stores.'));
  assert.ok(said(v).includes('AXIS-Y also lists it as an authorised retail partner.'));
  assert.deepEqual(v.sources.map(([t]) => t), ["COSRX's list, read on 24 Dec 2026", "SKIN1004's list, read on 24 Dec 2026", "AXIS-Y's list, read on 25 Dec 2026"]);
  assert.equal(see('fenwick.co.uk').title, 'Named by SKIN1004');
  assert.ok(said(see('https://uk.iherb.com/pr/x')).includes('as an authorised seller for international orders.'));
  const tiktok = see('https://www.tiktok.com/@cosrx_uk/video/7123?lang=en');
  assert.equal(tiktok.title, "COSRX's own store on TikTok");
  assert.equal(tiktok.address, 'tiktok.com/@cosrx_uk');
  assert.equal(see('https://www.amazon.co.uk/stores/page/67C2B44D-9F05-4F5A-ABCD-ED180E21AD6A?ref=x').title, "COSRX's own store on Amazon");
  assert.equal(see('https://www.sephora.com/ca/en/product/x').address, 'sephora.com/ca');
  assert.equal(see('https://www.instagram.com/atomicaau?igsh=x').title, 'Named by COSRX');
}

/* 속이려고 만든 주소를 목록에 있다고 하지 않는다 */
for (const text of TRICKS) {
  const v = see(text);
  assert.ok(v.mark !== 'named' && v.mark !== 'linked', `${text} -> ${v.title}`);
}
assert.equal(see('https://boots.com@evil.example/x').title, 'The name in front is not the shop');
assert.equal(see('https://b\u043E\u043Ets.com').title, 'Unusual letters in this address');
assert.equal(see('http://192.168.0.1/x').title, 'This address looks unusual');

/* 아는 주소와 헷갈리는 주소 */
for (const [text, known, how] of [
  ['b00ts.com', 'We know Boots as boots.com.', 'spelled differently'],
  ['lookfantastlc.com', 'We know LOOKFANTASTIC as lookfantastic.com.', 'spelled differently'],
  ['look-fantastic.com', 'We know LOOKFANTASTIC as lookfantastic.com.', 'spelled differently'],
  ['yestyle.com', 'We know YesStyle as yesstyle.com.', 'spelled differently'],
  ['yessytle.com', 'We know YesStyle as yesstyle.com.', 'spelled differently'],
  ['cosrxx.com', "COSRX's own website is cosrx.com.", 'spelled differently'],
  ['cokodlve.com', 'We know COKODIVE as cokodive.com.', 'spelled differently'],
  ['arnazon.co.uk', 'We know Amazon as amazon.com.', 'spelled differently'],
  ['cosrx.shop', "COSRX's own website is cosrx.com.", 'ends differently'],
  ['https://www.boots.ie/x', 'We know Boots as boots.com.', 'ends differently'],
  ['oliveyoung.co.kr', 'We know OLIVE YOUNG Global as global.oliveyoung.com.', 'ends differently'],
  ['cosrx-official.shop', "COSRX's own website is cosrx.com.", 'has the name in it'],
  ['skin1004sale.com', "SKIN1004's own website is skin1004.com.", 'has the name in it'],
  ['oliveyoungoutlet.com', 'We know OLIVE YOUNG Global as global.oliveyoung.com.', 'has the name in it'],
  ['https://boots.com.sale.example/x', 'We know Boots as boots.com.', 'has the name in it'],
  ['amazon-uk-sale.shop', 'We know Amazon as amazon.com.', 'has the name in it'],
  ['hurom.shop', 'We know Hurom Canada as hurom.ca.', 'ends differently'],
  ['hurorn.com', 'We know Hurom Canada as hurom.ca.', 'spelled differently'],
  ['hurom-sale.com', 'We know Hurom Canada as hurom.ca.', 'has the name in it'],
  ['w-concept.com', 'We know W Concept as wconcept.com.', 'spelled differently'],
  ['wconceptoutlet.com', 'We know W Concept as wconcept.com.', 'has the name in it'],
  ['thesusumu.shop', 'We know SUSUMU as thesusumu.com.', 'ends differently'],
  ['beautyofjoseon.shop', "Beauty of Joseon's own website is beautyofjoseon.com.", 'ends differently'],
  ['beautyofjosoen.com', "Beauty of Joseon's own website is beautyofjoseon.com.", 'spelled differently'],
]) {
  const v = see(text);
  assert.deepEqual([v.mark, v.title], ['careful', 'Not the address we know'], text);
  assert.ok(said(v).startsWith(known) && said(v).includes(how), text);
}
for (const text of COMMON) {
  const v = see(text);
  assert.deepEqual([v.mark, v.title], ['unsure', "We can't confirm this shop"], text);
  assert.ok(said(v).includes('does not mean something is wrong'), text);
}

/* 여러 사람이 파는 곳, 이어 주기만 하는 주소 */
for (const text of AMAZON) {
  const v = see(text);
  assert.deepEqual([v.mark, v.title], ['unsure', 'Many sellers use Amazon'], text);
  assert.ok(said(v).includes('COSRX has its official mall there in the UK.'));
  assert.equal(v.ways[0][0], 'COSRX on Amazon, UK');
}
for (const [text, name] of SOCIAL) assert.equal(see(text).title, `Anyone can make a page on ${name}`, text);
for (const text of ONWARD) assert.equal(see(text).title, 'This link hides the shop', text);

/* 이 홈페이지가 이어 주는 가게 */
assert.equal(see('https://cokodive.com/products/x').mark, 'linked');
assert.equal(see('https://www.haruharuwonder.com/').title, "haruharu wonder's own shop");
for (const host of Object.values(SHOPS)) assert.notEqual(see(host).mark, 'careful');
{
  const v = see('https://www.wconcept.com/product/x/1.html');
  assert.equal(v.mark, 'linked');
  assert.ok(said(v).startsWith('Most of the clothes on this site open at W Concept. We chose it ourselves'));
  for (const text of ['https://hurom.ca/products/x', 'Hurom', 'hurom canada']) {
    assert.deepEqual([see(text).title, see(text).address], ["Hurom's own shop for Canada", 'hurom.ca'], text);
  }
  assert.equal(see('is W Concept ok?').address, 'wconcept.com');
}
/* 브랜드의 본사가 직접 하는 가게 */
for (const [text, title, address] of [
  ['https://thesusumu.com/products/x', "SUSUMU's own shop", 'thesusumu.com'], ['susumu', "SUSUMU's own shop", 'thesusumu.com'],
  ['https://ca.beautyofjoseon.com/products/x', "Beauty of Joseon's own website", 'ca.beautyofjoseon.com'],
  ['Beauty of Joseon', "Beauty of Joseon's own shop", 'beautyofjoseon.com'], ['boj', "Beauty of Joseon's own website is beautyofjoseon.com", 'beautyofjoseon.com'],
]) {
  assert.deepEqual([see(text).mark, see(text).title, see(text).address], ['named', title, address], text);
}
/* 같은 회사의 다른 나라 가게는 이상한 주소라고 하지 않는다 */
for (const [text, title] of [['https://www.hurom.com/x', "Hurom's own shop for the US"], ['hurom.co.kr', "Hurom's own shop in Korea"], ['www.wconcept.co.kr', "W Concept's shop for Korea"], ['https://susumuservice.com/index.html', "SUSUMU's own shop in Korea"]]) {
  assert.equal(see(text).title, title);
}
assert.equal(see('https://www.sephora.com/product/x').title, 'Not the page on the list');

/* 이름만 쓴 것 */
for (const [text, address] of NAMES) {
  const v = see(text);
  assert.equal(v.mark, 'named', text);
  assert.equal(v.address, address, text);
  assert.ok(said(v).includes(`The address is ${address}. Check that your page has the same one`), text);
}
{
  const v = see('Sephora');
  assert.equal(v.address, null);
  assert.ok(said(v).includes('The addresses are sephora.co.uk and sephora.com/ca.'));
  assert.ok(said(see('h mart')).includes('The addresses are hmart.com and hmart.ca.'));
  assert.ok(said(see('Miniso')).includes('The list gives no web address for it.'));
  assert.equal(see('TK Maxx').address, 'tkmaxx.com/uk');
  assert.equal(see('cosrx').title, "COSRX's own website is cosrx.com");
  assert.equal(see('purito').title, "Purito Seoul's own website is purito.com");
  assert.equal(see('axis-y').title, "AXIS-Y's own website is axis-y.com");
  assert.equal(see('jolse').title, 'Named by COSRX, SKIN1004, Purito Seoul and AXIS-Y');
}
for (const text of NOTHING) assert.equal(see(text).title, "We need the shop's address", text);

/* K팝 소속사의 공식 가게 */
const shop = (name) => DATA.official.find((o) => o.name === name);
const live = DATA.official.filter((o) => !o.closed);
assert.deepEqual(live.map((o) => o.by), ['HYBE', 'SM', 'JYP', 'YG', 'CUBE', 'FNC']);
for (const o of live) {
  for (const text of [o.url, ...o.at.map((a) => `https://www.${a}/x?y=1`)]) {
    const v = see(text);
    assert.deepEqual([v.mark, v.title], ['named', `${o.by}'s official K-pop shop`], text);
    assert.deepEqual(v.ways, [[`Open ${o.name}`, o.url]]);
  }
}
for (const [text, name] of AGENCY) {
  const v = see(text);
  assert.equal(v.mark, 'named', text);
  assert.equal(v.address, shop(name).at[0], text);
}
for (const text of CLOSED) {
  const v = see(text);
  assert.deepEqual([v.mark, v.title], ['careful', 'Closed to new orders'], text);
  assert.ok(said(v).includes('SMTOWN &STORE, at smtownandstore.com.'));
}
assert.equal(see('https://en.thejypshop.com/product/x/1/').title, 'An old address of FANS SHOP');
for (const [text, at] of NOT_SHOP) {
  const v = see(text);
  assert.deepEqual([v.mark, v.title], ['unsure', 'Not the shop itself'], text);
  assert.ok(said(v).includes(`The shop is at ${at}.`), text);
}
for (const [text, known] of COPIES) {
  const v = see(text);
  if (text === 'weversshop.com') {
    assert.notEqual(v.mark, 'named');
    continue;
  }
  assert.deepEqual([v.mark, v.title], ['careful', 'Not the address we know'], text);
  assert.ok(said(v).startsWith(known), text);
}
for (const text of NOT_FANS) assert.notEqual(see(text).mark, 'named', text);
for (const [text, name, at] of GROUPS) {
  const v = see(text);
  assert.deepEqual([v.artist, v.address], [name, at], text);
}
for (const text of NOT_GROUPS) assert.equal(ofArtist(text, DATA), null, text);

/* 빈 글, 긴 글, 쓰지 않는 말 */
assert.equal(check('', DATA), null);
assert.equal(check(' \n ', DATA), null);
assert.equal(see(`${'word '.repeat(300)}https://boots.com ${'x'.repeat(100000)}`).address, 'boots.com');
for (const text of NO_FAKE) {
  const v = see(text);
  assert.doesNotMatch(`${v.title} ${said(v)}`.toLowerCase(), /fake|counterfeit|scam|fraud|illegal/, text);
}
console.log(`맞습니다. 보기 ${n}개`);
