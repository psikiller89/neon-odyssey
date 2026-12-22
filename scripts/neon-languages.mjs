/* Neon Odyssey invented scripts: one font per language, used by Polyglot and the journal editor. */
export const NEON_SCRIPTS = {
  common: ["Neon Common", 100], sign: ["Neon Sign", 100], smugglersslang: ["Neon Smugglers Slang", 110],
  hadalic: ["Neon Hadalic", 110], sideric: ["Neon Sideric", 105], pixlish: ["Neon Pixlish", 100],
  dissonant: ["Neon Dissonant", 105], ryliath: ["Neon Ryliath", 110], lyric: ["Neon Lyric", 110],
  signal: ["Neon SIGNAL", 100], clysmic: ["Neon Clysmic", 105], promean: ["Neon Promean", 100],
  astronian: ["Neon Astronian", 110], boru: ["Neon Boru", 105], magmari: ["Neon Magmari", 105],
  typhan: ["Neon Typhan", 110], selash: ["Neon Selash", 105], zoic: ["Neon Zoic", 110],
  rosidian: ["Neon Rosidian", 110], morlith: ["Neon Morlith", 105], chroma: ["Neon Chroma", 105],
  phytoss: ["Neon Phytoss", 110], shensi: ["Neon Shensi", 105], sleemese: ["Neon Sleemese", 105],
  nimboo: ["Neon Nimboo", 105], khora: ["Neon Khora", 100], ossik: ["Neon Ossik", 105]
};

const fontFile = family => `modules/neon-odyssey/fonts/${family.replace(/^Neon /, "Neon").replace(/\s+/g, "")}.ttf`;

Hooks.once("init", () => {
  for ( const [family] of Object.values(NEON_SCRIPTS) ) {
    CONFIG.fontDefinitions[family] = { editor: true, fonts: [{ urls: [fontFile(family)] }] };
  }
});

/* Polyglot: add the fonts as alphabets and give each Neon language its own script. */
Hooks.once("polyglot.init", () => {
  for ( const provider of Object.values(game.polyglot?.providers ?? {}) ) {
    const defaults = provider.languages ??= {};
    for ( const [key, [family]] of Object.entries(NEON_SCRIPTS) ) defaults[key] = { ...(defaults[key] ?? {}), font: family };

    const loadFonts = provider.loadFonts.bind(provider);
    provider.loadFonts = function() {
      loadFonts();
      const saved = game.settings.get("polyglot", "Alphabets") ?? {};
      for ( const [family, size] of Object.values(NEON_SCRIPTS) ) {
        if ( saved[family] ) this.fonts[family] = saved[family];
        else this.addFont(family, size);
      }
    };

    const getLanguages = provider.getLanguages.bind(provider);
    provider.getLanguages = async function() {
      await getLanguages();
      const saved = game.settings.get("polyglot", "Languages") ?? {};
      for ( const [key, [family]] of Object.entries(NEON_SCRIPTS) ) {
        const lang = this.languages?.[key];
        if ( !lang ) continue;
        const font = saved[key]?.font;
        if ( !font || (font === this.defaultFont) ) lang.font = family;
      }
    };
  }
});
