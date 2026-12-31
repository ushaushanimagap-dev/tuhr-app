// App Store nusxasi uchun www/index.html ni moslash.
// App Store qoidasiga ko'ra ilova o'zini tashqaridan yangilashni (APK yuklab olish) taklif qilmasligi kerak:
// «Янги версия чиқди» xabari va «Янгиланишни текшириш» tugmasi o'chiriladi (Play nusxasidagi bilan bir xil).
// Ishlatish: node ios-patch.mjs www/index.html
import { readFileSync, writeFileSync } from 'node:fs';

const f = process.argv[2] || 'www/index.html';
let h = readFileSync(f, 'utf8');

// Majburiy almashtirishlar: topilmasa, yig'ish to'xtaydi.
const required = [
  ["const REPO='ushaushanimagap-dev/tuhr-app';", ''],
  ['window.TuhrNative={askExit,', 'window.TuhrNative={'],
  ['card(); lockNow(); backBtn(); reschedule();', 'card(); lockNow(); reschedule();'],
  ['if(NATIVE) setTimeout(()=>checkUpdate(false),2500);', ''],
  [' SB.setBackgroundColor({color:bg});', ''],
  ["${/^\\d/.test(TUHR_VERSION)?'<div class=\"tzbtns\"><button class=\"btn\" type=\"button\" id=\"tzUpd\">Янгиланишни текшириш</button></div>':''}", ''],
];
// Keep Android-only actions out of the iOS app entirely.
function cut(start, end) {
  const a = h.indexOf(start);
  const b = h.indexOf(end, a);
  if (a < 0 || b < 0) throw new Error('Missing iOS boundary: ' + start);
  h = h.slice(0, a) + h.slice(b);
}
cut('const vnum=s=>', '/* ---------- Созламалар: янги карточка');
cut("  const u=$('#tzUpd');", '\n}\n\n/* ---------- «Иловадан');
cut('function askExit(){', 'window.TuhrNative=');

for (const [a, b] of required) {
  if (!h.includes(a)) { console.error("::error::iOS uchun o'zgartiriladigan joy topilmadi: " + a.slice(0, 60)); process.exit(1); }
  h = h.split(a).join(b);
}
// «Савол» sahifasidagi «Веб-версияда сўраш» kartasi (tashqi claude.ai havolasi) iOS nusxasidan butunlay olib tashlanadi.
// Karta <div class="card oqweb"> ... </div> bitta blok; undan keyin shablon qatori (`;) davom etadi.
const webCard = /\n[ \t]*<div class="card oqweb">[\s\S]*?<\/a><\/div>(?=`;)/;
if (!webCard.test(h)) { console.error("::error::iOS uchun «Веб-версияда сўраш» kartasi topilmadi"); process.exit(1); }
h = h.replace(webCard, '');

if (/api\.github\.com|checkUpdate\(|\.exitApp\(|id="tzUpd"|\.setBackgroundColor\(/.test(h)) {
  throw new Error('Unexpected Android code in iOS app');
}

// Tekshiruv: foydalanuvchiga ko'rinadigan matnlarda Android / Google Play / APK so'zlari qolmasligi kerak.
// Izohlar (/* */ va //) va kod ichidagi o'zgaruvchi nomlari hisobga olinmaydi — faqat qo'shtirnoq ichidagi matnlar.
const noComments = h.replace(/\/\*[\s\S]*?\*\//g, '').replace(/<!--[\s\S]*?-->/g, '');
const strings = noComments.match(/(['"`])(?:\\.|(?!\1)[^\\\n])*\1/g) || [];
const bad = strings.filter(s => /Android|Андроид|Google Play|Play Market|Плей ?маркет|\bAPK\b/i.test(s) && !/^['"`]data:/.test(s));
if (bad.length) {
  console.error('::error::iOS nusxasida Android/Play/APK haqidagi matn qoldi:');
  bad.slice(0, 10).forEach(s => console.error('  ' + s.slice(0, 160)));
  process.exit(1);
}

// Tekshiruv: claude.ai havolasi va «Веб-версияда сўраш» matni qolmasligi kerak.
const leftovers = [];
if (/https?:\/\/(?:[\w-]+\.)*claude\.ai/i.test(h)) leftovers.push('claude.ai havolasi');
if (/Веб-версияда сўраш|Veb-versiyada so['ʻ‘’`]?rash/i.test(h)) leftovers.push('«Веб-версияда сўраш» matni');
if (leftovers.length) { console.error('::error::iOS nusxasida qoldi: ' + leftovers.join(', ')); process.exit(1); }

writeFileSync(f, h);
console.log("iOS nusxasi tayyor: yangilanish xabari o'chirildi, Android/Play matnlari yo'q.");
