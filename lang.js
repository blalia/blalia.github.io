(function () {
  "use strict";

  var LANGS = [["","it","Italiano","ltr","Lingua","Leggi questa pagina in italiano","Chiudi"],["eng","en","English","ltr","Language","Read this page in English","Close"],["fra","fr","Français","ltr","Langue","Lire cette page en français","Fermer"],["deu","de","Deutsch","ltr","Sprache","Lies diese Seite auf Deutsch","Schließen"],["spa","es","Español","ltr","Idioma","Lee esta página en español","Cerrar"],["por","pt-PT","Português","ltr","Idioma","Ler esta página em português","Fechar"],["pol","pl","Polski","ltr","Język","Przeczytaj tę stronę po polsku","Zamknij"],["ron","ro","Română","ltr","Limbă","Citește această pagină în română","Închide"],["nld","nl","Nederlands","ltr","Taal","Lees deze pagina in het Nederlands","Sluiten"],["ell","el","Ελληνικά","ltr","Γλώσσα","Διαβάστε αυτή τη σελίδα στα ελληνικά","Κλείσιμο"],["hun","hu","Magyar","ltr","Nyelv","Olvasd el ezt az oldalt magyarul","Bezárás"],["ces","cs","Čeština","ltr","Jazyk","Číst tuto stránku česky","Zavřít"],["swe","sv","Svenska","ltr","Språk","Läs den här sidan på svenska","Stäng"],["bul","bg","Български","ltr","Език","Прочети тази страница на български","Затвори"],["dan","da","Dansk","ltr","Sprog","Læs denne side på dansk","Luk"],["fin","fi","Suomi","ltr","Kieli","Lue tämä sivu suomeksi","Sulje"],["slk","sk","Slovenčina","ltr","Jazyk","Čítať túto stránku po slovensky","Zavrieť"],["hrv","hr","Hrvatski","ltr","Jezik","Pročitaj ovu stranicu na hrvatskom","Zatvori"],["lit","lt","Lietuvių","ltr","Kalba","Skaityti šį puslapį lietuviškai","Uždaryti"],["slv","sl","Slovenščina","ltr","Jezik","Preberite to stran v slovenščini","Zapri"],["lav","lv","Latviešu","ltr","Valoda","Lasīt šo lapu latviešu valodā","Aizvērt"],["est","et","Eesti","ltr","Keel","Loe seda lehte eesti keeles","Sulge"],["mlt","mt","Malti","ltr","Lingwa","Aqra din il-paġna bil-Malti","Agħlaq"],["gle","ga","Gaeilge","ltr","Teanga","Léigh an leathanach seo as Gaeilge","Dún"],["rus","ru","Русский","ltr","Язык","Читать эту страницу на русском","Закрыть"],["tur","tr","Türkçe","ltr","Dil","Bu sayfayı Türkçe oku","Kapat"],["ukr","uk","Українська","ltr","Мова","Читати цю сторінку українською","Закрити"],["srp","sr-Latn","Srpski","ltr","Jezik","Pročitajte ovu stranicu na srpskom","Zatvori"],["sqi","sq","Shqip","ltr","Gjuha","Lexo këtë faqe në shqip","Mbyll"],["bos","bs","Bosanski","ltr","Jezik","Pročitajte ovu stranicu na bosanskom","Zatvori"],["bel","be","Беларуская","ltr","Мова","Чытаць гэтую старонку па-беларуску","Закрыць"],["mkd","mk","Македонски","ltr","Јазик","Прочитајте ја оваа страница на македонски","Затвори"],["nor","no","Norsk (Bokmål)","ltr","Språk","Les denne siden på norsk","Lukk"],["kat","ka","ქართული","ltr","ენა","წაიკითხეთ ეს გვერდი ქართულად","დახურვა"],["hye","hy","Հայերեն","ltr","Լեզու","Կարդալ այս էջը հայերեն","Փակել"],["cnr","cnr-Latn","Crnogorski","ltr","Jezik","Pročitajte ovu stranicu na crnogorskom","Zatvori"],["isl","is","Íslenska","ltr","Tungumál","Lestu þessa síðu á íslensku","Loka"],["zho","zh-Hans","简体中文","ltr","语言","用简体中文阅读此页面","关闭"],["hin","hi","हिन्दी","ltr","भाषा","यह पेज हिन्दी में पढ़ें","बंद करें"],["ara","ar","العربية","rtl","اللغة","اقرأ هذه الصفحة بالعربية","إغلاق"],["zht","zh-Hant","繁體中文","ltr","語言","以繁體中文閱讀此頁面","關閉"],["ptb","pt-BR","Português (Brasil)","ltr","Idioma","Leia esta página em português","Fechar"],["ind","id","Bahasa Indonesia","ltr","Bahasa","Baca halaman ini dalam bahasa Indonesia","Tutup"],["urd","ur","اردو","rtl","زبان","یہ صفحہ اردو میں پڑھیں","بند کریں"],["ben","bn","বাংলা","ltr","ভাষা","এই পৃষ্ঠাটি বাংলায় পড়ুন","বন্ধ করুন"],["yue","yue","粵語","ltr","語言","用粵語睇呢頁","關閉"],["jpn","ja","日本語","ltr","言語","このページを日本語で読む","閉じる"],["pan","pa","ਪੰਜਾਬੀ","ltr","ਭਾਸ਼ਾ","ਇਹ ਪੰਨਾ ਪੰਜਾਬੀ ਵਿੱਚ ਪੜ੍ਹੋ","ਬੰਦ ਕਰੋ"],["msa","ms","Bahasa Melayu","ltr","Bahasa","Baca halaman ini dalam Bahasa Melayu","Tutup"],["vie","vi","Tiếng Việt","ltr","Ngôn ngữ","Đọc trang này bằng tiếng Việt","Đóng"],["kor","ko","한국어","ltr","언어","이 페이지를 한국어로 읽어 보세요","닫기"],["tam","ta","தமிழ்","ltr","மொழி","இந்தப் பக்கத்தைத் தமிழில் படிக்கவும்","மூடு"],["fas","fa","فارسی","rtl","زبان","این صفحه را به فارسی بخوانید","بستن"],["amh","am","አማርኛ","ltr","ቋንቋ","ይህን ገጽ በአማርኛ ያንብቡ","ዝጋ"],["swa","sw","Kiswahili","ltr","Lugha","Soma ukurasa huu kwa Kiswahili","Funga"],["fil","fil","Filipino","ltr","Wika","Basahin ang pahinang ito sa Filipino","Isara"],["tha","th","ไทย","ltr","ภาษา","อ่านหน้านี้เป็นภาษาไทย","ปิด"],["heb","he","עברית","rtl","שפה","קראו את הדף הזה בעברית","סגירה"],["hau","ha","Hausa","ltr","Harshe","Karanta wannan shafin da Hausa","Rufe"],["yor","yo","Yorùbá","ltr","Èdè","Ka ojú-ìwé yìí ní èdè Yorùbá","Tì"],["ibo","ig","Igbo","ltr","Asụsụ","Gụọ ibe a n’asụsụ Igbo","Mechie"],["tir","ti","ትግርኛ","ltr","ቋንቋ","ነዚ ገጽ ብትግርኛ ኣንብቡ","ዕጾ"],["nep","ne","नेपाली","ltr","भाषा","यो पृष्ठ नेपालीमा पढ्नुहोस्","बन्द गर्नुहोस्"],["sin","si","සිංහල","ltr","භාෂාව","මෙම පිටුව සිංහලෙන් කියවන්න","වසන්න"],["wol","wo","Wolof","ltr","Làkk","Jàng xët wii ci Wolof","Tëj"],["cat","ca","Català","ltr","Idioma","Llegeix aquesta pàgina en català","Tanca"],["glg","gl","Galego","ltr","Idioma","Le esta páxina en galego","Pechar"],["eus","eu","Euskara","ltr","Hizkuntza","Irakurri orri hau euskaraz","Itxi"],["ltz","lb","Lëtzebuergesch","ltr","Sprooch","Dës Säit op Lëtzebuergesch liesen","Zoumaachen"],["cym","cy","Cymraeg","ltr","Iaith","Darllenwch y dudalen hon yn Gymraeg","Cau"],["nno","nn","Norsk (Nynorsk)","ltr","Språk","Les denne sida på nynorsk","Lukk"],["roh","rm","Rumantsch","ltr","Lingua","Leger questa pagina per rumantsch","Serrar"],["mar","mr","मराठी","ltr","भाषा","हे पान मराठीत वाचा","बंद करा"],["tel","te","తెలుగు","ltr","భాష","ఈ పేజీని తెలుగులో చదవండి","మూసివేయండి"],["guj","gu","ગુજરાતી","ltr","ભાષા","આ પેજ ગુજરાતીમાં વાંચો","બંધ કરો"],["kan","kn","ಕನ್ನಡ","ltr","ಭಾಷೆ","ಈ ಪುಟವನ್ನು ಕನ್ನಡದಲ್ಲಿ ಓದಿ","ಮುಚ್ಚಿ"],["mal","ml","മലയാളം","ltr","ഭാഷ","ഈ പേജ് മലയാളത്തിൽ വായിക്കുക","അടയ്ക്കുക"],["uzb","uz","O‘zbek tili","ltr","Til","Bu sahifani o‘zbek tilida o‘qing","Yopish"],["aze","az","Azərbaycan dili","ltr","Dil","Bu səhifəni Azərbaycan dilində oxuyun","Bağla"],["pus","ps","پښتو","rtl","ژبه","دا پاڼه په پښتو کې ولولئ","وتړئ"],["ceb","ceb","Sinugboanon","ltr","Pinulongan","Basaha kining panid sa Sinugboanon","Isira"],["kaz","kk-Latn","Qazaq tili","ltr","Til","Osy betti qazaq tilinde oqyñyz","Jabu"],["que","qu","Runasimi","ltr","Simi","Kay p’anqata Runasimipi ñawinchay","Wichq’ay"],["mya","my","မြန်မာစာ","ltr","ဘာသာစကား","ဤစာမျက်နှာကို မြန်မာဘာသာဖြင့် ဖတ်ရှုပါ","ပိတ်ပါ"],["zul","zu","isiZulu","ltr","Ulimi","Funda leli khasi ngesiZulu","Vala"],["xho","xh","isiXhosa","ltr","Ulwimi","Funda eli phepha ngesiXhosa","Vala"],["snd","sd","سنڌي","rtl","ٻولي","هي صفحو سنڌيءَ ۾ پڙهو","بند ڪريو"],["khm","km","ខ្មែរ","ltr","ភាសា","អានទំព័រនេះជាភាសាខ្មែរ","បិទ"],["grn","gn","Avañe’ẽ","ltr","Ñe’ẽ","Emoñe’ẽ ko kuatiarogue avañe’ẽme","Mboty"],["lin","ln","Lingála","ltr","Lokótá","Tángá lokasa oyo na Lingála","Kanga"],["kir","ky","Кыргызча","ltr","Тил","Бул баракты кыргызча окуңуз","Жабуу"],["tgk","tg","Тоҷикӣ","ltr","Забон","Ин саҳифаро ба забони тоҷикӣ хонед","Пӯшидан"],["lao","lo","ລາວ","ltr","ພາສາ","ອ່ານໜ້ານີ້ເປັນພາສາລາວ","ປິດ"],["tuk","tk","Türkmençe","ltr","Dil","Bu sahypany türkmençe okaň","Ýap"],["mon","mn","Монгол хэл","ltr","Хэл","Энэ хуудсыг монгол хэлээр унших","Хаах"],["lug","lg","Luganda","ltr","Olulimi","Soma omuko guno mu Luganda","Ggalawo"],["kin","rw","Ikinyarwanda","ltr","Ururimi","Soma uru rupapuro mu Kinyarwanda","Funga"],["mlg","mg","Malagasy","ltr","Fiteny","Vakio amin’ny teny malagasy ity pejy ity","Akatony"],["sot","st","Sesotho","ltr","Puo","Bala leqephe lena ka Sesotho","Kwala"],["nso","nso","Sepedi","ltr","Polelo","Bala letlakala le ka Sepedi","Tswalela"],["tsn","tn","Setswana","ltr","Puo","Bala tsebe e ka Setswana","Tswala"],["twi","tw","Twi","ltr","Kasa","Kenkan kratafa yi wɔ Twi mu","To mu"],["afr","af","Afrikaans","ltr","Taal","Lees hierdie bladsy in Afrikaans","Maak toe"]];
  var STORAGE_KEY = "blalia_lang_chosen";
  var docEl = document.documentElement;
  var currentLang = (docEl.lang || "it").toLowerCase();
  var rootPrefix = docEl.getAttribute("data-root");
  if (rootPrefix === null) rootPrefix = currentLang === "it" ? "" : "../";
  var pageSlug = docEl.getAttribute("data-page") || "";
  var isFile = location.protocol === "file:";

  var byBcp = Object.create(null);
  for (var i = 0; i < LANGS.length; i++) {
    byBcp[LANGS[i][1].toLowerCase()] = LANGS[i];
  }

  function urlFor(iso, keepState) {
    var path = rootPrefix + (iso ? iso + "/" : "") + pageSlug;
    if (!path) path = "./";
    var base = isFile ? path + "index.html" : path;
    if (keepState && rootPrefix !== "/") {
      return base + (location.search || "") + (location.hash || "");
    }
    return base;
  }

  function markChosen() {
    try { sessionStorage.setItem(STORAGE_KEY, "1"); } catch (e) {}
  }

  function wasChosen() {
    try { return sessionStorage.getItem(STORAGE_KEY) === "1"; } catch (e) { return false; }
  }

  function cameFromSameSite() {
    if (!document.referrer) return false;
    try {
      var ref = new URL(document.referrer);
      return ref.origin === location.origin && ref.pathname !== location.pathname;
    } catch (e) {
      return false;
    }
  }

  function matchLang(raw) {
    if (!raw) return null;
    var tag = raw.toLowerCase().replace(/_/g, "-");
    if (byBcp[tag]) return byBcp[tag];
    if (tag === "nb" || tag.indexOf("nb-") === 0) return byBcp["no"];
    if (tag === "nn" || tag.indexOf("nn-") === 0) return byBcp["nn"];
    if (tag === "pt-br" || tag.indexOf("pt-br-") === 0) return byBcp["pt-br"];
    if (tag === "pt" || tag.indexOf("pt-") === 0) return byBcp["pt-pt"];
    if (tag === "yue" || tag.indexOf("yue-") === 0 || tag === "zh-yue") return byBcp["yue"];
    if (tag.indexOf("zh-hant") === 0 || tag === "zh-tw" || tag === "zh-hk" || tag === "zh-mo") return byBcp["zh-hant"];
    if (tag === "zh" || tag.indexOf("zh-") === 0) return byBcp["zh-hans"];
    if (tag === "sr" || tag.indexOf("sr-") === 0) return byBcp["sr-latn"];
    if (tag === "cnr" || tag.indexOf("cnr-") === 0) return byBcp["cnr-latn"];
    if (tag === "kk" || tag.indexOf("kk-") === 0) return byBcp["kk-latn"];
    if (tag === "tl" || tag.indexOf("tl-") === 0) return byBcp["fil"];
    if (tag === "iw" || tag.indexOf("iw-") === 0) return byBcp["he"];
    if (tag === "in" || tag.indexOf("in-") === 0) return byBcp["id"];
    if (tag === "mo" || tag.indexOf("mo-") === 0) return byBcp["ro"];
    var base = tag.split("-")[0];
    return byBcp[base] || null;
  }

  // 1. Populate language selector in the topbar
  var select = document.getElementById("lang-select");
  if (select) {
    var frag = document.createDocumentFragment();
    for (var j = 0; j < LANGS.length; j++) {
      var item = LANGS[j];
      var opt = document.createElement("option");
      opt.value = item[0];
      opt.textContent = item[2];
      if (item[1].toLowerCase() === currentLang) opt.selected = true;
      frag.appendChild(opt);
    }
    select.textContent = "";
    select.appendChild(frag);
    select.addEventListener("change", function () {
      markChosen();
      location.href = urlFor(select.value, true);
    });
  }

  // 2. Respect explicit clicks on the AI-note link to the Italian original
  var aiLink = document.querySelector(".ai-note a");
  if (aiLink) {
    aiLink.addEventListener("click", markChosen);
  }

  // 3. Discreet language suggestion banner based on navigator.languages
  var banner = document.getElementById("lang-banner");
  if (!banner || wasChosen() || cameFromSameSite()) return;

  var prefs = navigator.languages && navigator.languages.length
    ? navigator.languages
    : (navigator.language ? [navigator.language] : []);

  var suggested = null;
  for (var k = 0; k < prefs.length; k++) {
    var m = matchLang(prefs[k]);
    if (m) {
      suggested = m;
      break;
    }
  }

  if (!suggested || suggested[1].toLowerCase() === currentLang) return;

  banner.lang = suggested[1];
  banner.dir = suggested[3];
  banner.setAttribute("aria-label", suggested[4]);

  var inner = document.createElement("div");
  inner.className = "lang-banner__inner";

  var link = document.createElement("a");
  link.className = "lang-banner__link";
  link.href = urlFor(suggested[0], true);
  link.hreflang = suggested[1];
  link.addEventListener("click", markChosen);

  var text = document.createElement("span");
  text.textContent = suggested[5];
  var arrow = document.createElement("span");
  arrow.setAttribute("aria-hidden", "true");
  arrow.textContent = suggested[3] === "rtl" ? "\u2190" : "\u2192";
  link.appendChild(text);
  link.appendChild(arrow);

  var closeBtn = document.createElement("button");
  closeBtn.type = "button";
  closeBtn.className = "lang-banner__close";
  closeBtn.setAttribute("aria-label", suggested[6]);
  closeBtn.textContent = "\u00d7";
  closeBtn.addEventListener("click", function () {
    markChosen();
    banner.hidden = true;
  });

  inner.appendChild(link);
  inner.appendChild(closeBtn);
  banner.textContent = "";
  banner.appendChild(inner);
  banner.hidden = false;
})();
