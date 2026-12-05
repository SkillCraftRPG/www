import fs from "fs";
import path from "path";
import nspell from "nspell";
import { createRequire } from "module";

const require = createRequire(import.meta.url);
const dict = require("dictionary-fr");
const spell = nspell(dict);

const PLAIN = path.resolve("../dynamic_data/_plain_text");
const OUT = path.resolve("../dynamic_data/_heuristic_candidates.json");

// Domain / proper-ish whitelist (lowercase)
const whitelist = new Set(
  `
skillcraft puissance vitalité énergie esquive stratagème occultisme élémentarisme
astrologie animisme astromancie élémentariste mort-vivant morts-vivants humanoïde
humanoïdes féérique féériques célestiel célestiels nécrotique nécrotiques
contondant contondants tranchant tranchants perforant perforants
d10 d12 d20 d4 d6 d8 2d10 1d10 1d12 1d4 1d6 1d8 3d6 3d8 4d12 8d6 8d8 7d12 3d12 2d4
deniers denier espoir damnation
abjuration divination invocation envoutement envoûtement transmutation
pentacle shillelagh mythral mithral adamantium
kroumien kadjesi aztarvan saromagne ixaravie zoudra orrixe kaldaya labgis
amphydre arboryn ashtavrin célestin centaure
nakkarit hobgobelin nemedien némédien infernon
tiers tier
`
    .split(/\s+/)
    .filter(Boolean)
    .map((w) => w.toLowerCase()),
);

const englishWords =
  /\b(example|examples|escape|with|the|and|from|that|this|are|was|were|will|would|should|could|have|has|been|into|about|after|before|without|through|damage|damages|spell|spells|level|levels|character|characters|player|players|creature|creatures|attack|attacks|temporary|please|click|here|more|info|download|upload|default|settings|success|failure|error|errors|warning|optional|required|true|false|null|undefined|string|number|boolean|array|object|function|return|class|public|private|static|void|int|float|double|const|let|var|import|export|from|as|new|this|super|extends|implements|interface|type|enum|namespace|module|package|using|namespace|async|await|promise|callback|event|listener|handler|component|props|state|hook|hooks|react|vue|nuxt|typescript|javascript)\b/gi;

const commonTypos = [
  [/\bdégats\b/gi, "dégâts"],
  [/\bentres\b/gi, "entre"],
  [/\bexample\b/gi, "exemple"],
  [/\bescape\b/gi, "espace"],
  [/\bInitiave\b/g, "Initiative"],
  [/\bconverver\b/gi, "conserver"],
  [/\battributer\b/gi, "attribuer"],
  [/\béchouement\b/gi, "échouent"],
  [/\ben-dehors\b/gi, "en dehors"],
  [/\beux-même\b/gi, "eux-mêmes"],
  [/\ble plupart\b/gi, "la plupart"],
  [/\bun attaque\b/gi, "une attaque"],
  [/\bune attaques\b/gi, "une attaque"],
  [/\bun pénalité\b/gi, "une pénalité"],
  [/\btout action\b/gi, "toute action"],
  [/\baucun action\b/gi, "aucune action"],
  [/\bun monture\b/gi, "une monture"],
  [/\bun armure\b/gi, "une armure"],
  [/\ble glace\b/gi, "la glace"],
  [/\ble taille\b/gi, "la taille"],
  [/\bcette argent\b/gi, "cet argent"],
  [/\bou choix\b/gi, "au choix"],
  [/\bpuis que\b/gi, "puisque"],
  [/\bquoi que\b/gi, "quoique"],
  [/\butilisés pas\b/gi, "utilisés par"],
  [/\batteindre pas\b/gi, "atteindre par"],
  [/\bde toute pièce\b/gi, "de toutes pièces"],
  [/\bentre-eux\b/gi, "entre eux"],
  [/\bnon joueur\b/gi, "non-joueur"],
  [/\bnon joueurs\b/gi, "non-joueurs"],
  [/\bpoints de Vitalité temporaires?\b/gi, "points temporaires de Vitalité"],
  [/\bpoints temporaire\b/gi, "points temporaires"],
  [/\bpoint temporaires\b/gi, "point temporaire"],
];

const doubleWord = /\b([A-Za-zÀ-ÖØ-öø-ÿ’']{2,})\s+\1\b/gi;
const doubleArticle = /\b(le|la|les|un|une|des|du|de)\s+\1\b/gi;
const unL = /\b(un|une|le|la|les|du|des)\s+l[’'][A-Za-zÀ-ÖØ-öø-ÿ]/gi;

const results = {
  typos: [],
  doubles: [],
  english: [],
  nspellUnknown: [],
  terminology: [],
};

function tokenize(text) {
  return text.match(/[A-Za-zÀ-ÖØ-öø-ÿ’']+/g) || [];
}

const rawFiles = fs.readdirSync(PLAIN).filter((f) => f.endsWith(".txt") && !f.startsWith("_"));
for (const file of rawFiles) {
  const content = fs.readFileSync(path.join(PLAIN, file), "utf8");
  const parts = content.split(/<<<SOURCE /).slice(1);
  for (const part of parts) {
    const nl = part.indexOf(">>>");
    if (nl < 0) continue;
    const source = part.slice(0, nl).trim();
    const text = part.slice(nl + 3).trim();
    if (!text) continue;

    for (const [re, fix] of commonTypos) {
      re.lastIndex = 0;
      let m;
      while ((m = re.exec(text))) {
        results.typos.push({ source, match: m[0], suggest: fix, index: m.index });
      }
    }

    for (const re of [doubleWord, doubleArticle, unL]) {
      re.lastIndex = 0;
      let m;
      while ((m = re.exec(text))) {
        // skip intentional "vous vous", "de de" in math? keep for review
        const w = m[1]?.toLowerCase?.() || m[0].toLowerCase();
        if (["vous", "nous", "se", "s’", "s'"].includes(w)) continue;
        results.doubles.push({ source, match: m[0], index: m.index });
      }
    }

    englishWords.lastIndex = 0;
    let em;
    while ((em = englishWords.exec(text))) {
      // skip if likely French cognate already correct context - still report
      results.english.push({ source, match: em[0], index: em.index });
    }

    if (/\bnon joueur/i.test(text) || /\bnon-joueur\b/i.test(text)) {
      if (/\bnon joueur/i.test(text)) {
        results.terminology.push({ source, match: "non joueur", suggest: "non-joueur" });
      }
    }
    if (/\bpoints de Vitalité temporaires?\b/i.test(text)) {
      results.terminology.push({
        source,
        match: "points de Vitalité temporaire(s)",
        suggest: "points temporaires de Vitalité",
      });
    }

    // nspell sample: only unknown words length>=5 to reduce noise
    for (const tok of tokenize(text)) {
      const clean = tok.replace(/’/g, "'");
      const low = clean.toLowerCase();
      if (low.length < 5) continue;
      if (whitelist.has(low)) continue;
      if (/^\d/.test(low)) continue;
      if (spell.correct(clean) || spell.correct(low)) continue;
      // ignore CamelCase keys leftover
      if (/[A-Z].*[A-Z]/.test(clean) && !/[àâäéèêëïîôùûüç]/i.test(clean)) continue;
      results.nspellUnknown.push({ source, word: clean });
    }
  }
}

// dedupe nspell words per source
const seenSpell = new Set();
results.nspellUnknown = results.nspellUnknown.filter((x) => {
  const k = `${x.source}|${x.word.toLowerCase()}`;
  if (seenSpell.has(k)) return false;
  seenSpell.add(k);
  return true;
});

const summary = Object.fromEntries(Object.entries(results).map(([k, v]) => [k, v.length]));
fs.writeFileSync(OUT, JSON.stringify({ summary, ...results }, null, 2), "utf8");
console.log(JSON.stringify(summary, null, 2));
