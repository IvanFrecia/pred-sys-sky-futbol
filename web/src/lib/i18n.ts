export type Lang = "en" | "es";
export type AudienceLevel = "kid" | "fan" | "analyst" | "scientist";

export const LANGS: { id: Lang; label: string; native: string }[] = [
  { id: "es", label: "Español", native: "ES" },
  { id: "en", label: "English", native: "EN" },
];

type Dict = Record<string, string>;

const en: Dict = {
  appTitle: "Pred_sys_sKy Host",
  appSubtitle: "WC2026 Final · Spain vs Argentina · local · Grok CLI",
  skipToMain: "Skip to main content",
  levelHelp: "How deep should the explanation go?",
  tabOverview: "Overview",
  tabDocs: "Docs",
  tabCli: "CLI",
  tabGrok: "Ask Grok",
  refresh: "Refresh data",
  loading: "Loading reports…",
  loadError: "Could not load data. Check that the API is running and reports exist.",
  retry: "Try again",
  liftTitle: "Chance to lift the trophy",
  spain: "Spain",
  argentina: "Argentina",
  draw: "Draw",
  ninety: "After 90 minutes",
  starsTitle: "Two superstars",
  messiYamalTitle: "Messi vs Yamal — final readiness",
  tokensTitle: "Most probable next tokens",
  commercialTitle: "Star $ / team commercial E",
  corrTitle: "Core_idea — sample correlations (illustrative)",
  teamRTitle: "Team readiness means",
  transparencyNote:
    "r and R weights are stylized from this final’s starter scores — not large-sample population parameters.",
  scientistHint:
    "Same-ish fitness (F) can yield different readiness (R) when experience, leadership, confidence and management differ. F is a residual state, not a proxy for experience.",
  kidStars:
    "Imagine two runners with almost the same energy left (fitness). One has played a hundred big games and stays calm (Messi). The other is younger and everyone is shouting their name (Yamal). Calm + practice can matter as much as energy — that is why their “ready for the final” scores can differ.",
  dataAsOf: "Data as-of",
  statusLabel: "status",
  docsHelp: "Choose a report to read. Tables parse for analysts and scientists.",
  docFinalContext: "Final context",
  docCoreIdea: "Core idea",
  docTokens: "Tokens",
  docStars: "Stars $",
  docLive: "Live report",
  cliTitle: "Pred_sys_sKy CLI (same as your shell)",
  cliHelp:
    "Runs python -m src.cli <cmd> in the project root. Use these buttons or type the same command in any terminal.",
  cliOutput: "Command output",
  cliEmpty: "Output appears here after you run a command…",
  cliShell: "Shell equivalent",
  cliRunning: "Running…",
  cliForbidden: "That command is not allowed (safety).",
  grokTitle: "Ask Grok (headless CLI)",
  grokHelp:
    "Sends your question with the current language and depth level. Same as: grok -p \"…\" --cwd Pred_sys_sKy --yolo",
  grokPlaceholder: "Ask about the final, fitness, odds, or Core_idea…",
  grokRun: "Run Grok",
  grokThinking: "Grok is thinking (often 30–120s)…",
  grokEmpty: "Answer appears here…",
  grokShell: "Shell",
  level_kid: "Simple",
  level_fan: "Fan",
  level_analyst: "Analyst",
  level_scientist: "Scientist",
  level_kid_hint: "≈ 8+",
  level_fan_hint: "sports fan",
  level_analyst_hint: "pro / media",
  level_scientist_hint: "data science",
  level_kid_desc: "Big numbers, stories, who is likely to win",
  level_fan_desc: "Matchup, stars, odds in plain language",
  level_analyst_desc: "Edges, tokens, revenue, pressure spectrum",
  level_scientist_desc: "Core_idea F⊥E, R equation, correlations, transparency",
  lang: "Language",
  tasksTitle: "What can I do here?",
  task1: "See who is more likely to win (Overview)",
  task2: "Change Simple → Scientist for more depth",
  task3: "Refresh forecasts with CLI (context / run)",
  task4: "Ask Grok in Spanish or English",
  fitness: "F fitness",
  experience: "E exp",
  leadership: "L lead",
  confidence: "C conf",
  manage: "M manage",
  ready: "R ready",
  favorite: "Slight favorite",
  underdog: "Underdog",
  pctChance: "chance",
  emptyReports: "No report file yet — run CLI “context” or “run” first.",
  a11yNav: "Main navigation",
  a11yLevels: "Explanation depth",
  a11yLang: "Choose language",
  successCli: "Command finished",
  failCli: "Command failed",
  quickActions: "Quick actions",
  openDocs: "Open docs",
  askAboutStars: "Ask about stars",
  showRawJson: "Show raw JSON (debug)",
  hideRawJson: "Hide raw JSON",
  humanReadableNote:
    "Numbers and labels are shown for people. Raw JSON is optional for debugging or export — not the default view.",
  tokenPath: "Most likely path",
  jointP: "Joint probability",
  revenuePath: "Revenue path index",
  revenueExpected: "Expected revenue index",
  depth: "Depth",
  token: "Token",
  commercialHeadline: "Commercial headlines",
  teamCommercial: "Expected team commercial ($M)",
  highestPressure: "Highest pressure spectrum",
  highestMass: "Highest pressure mass $",
  highestMv: "Highest transfer MV",
  highestUpside: "Highest final upside $",
  primaryPair: "Primary rival pair",
  downloadPdf: "Download PDF report",
  downloadingPdf: "Preparing PDF…",
  pdfHint: "Full human-readable report: odds, tokens, stars $, Core_idea F/E/L/C/M/R, teams, transparency",
  pdfError: "Could not download PDF. Try CLI: python -m src.cli pdf --lang en",
};

const es: Dict = {
  appTitle: "Host Pred_sys_sKy",
  appSubtitle: "Final WC2026 · España vs Argentina · local · Grok CLI",
  skipToMain: "Saltar al contenido principal",
  levelHelp: "¿Qué tan profunda quieres la explicación?",
  tabOverview: "Resumen",
  tabDocs: "Docs",
  tabCli: "CLI",
  tabGrok: "Preguntar a Grok",
  refresh: "Actualizar datos",
  loading: "Cargando informes…",
  loadError: "No se pudieron cargar los datos. Revisa que la API esté activa y existan informes.",
  retry: "Reintentar",
  liftTitle: "Probabilidad de alzar la copa",
  spain: "España",
  argentina: "Argentina",
  draw: "Empate",
  ninety: "Tras 90 minutos",
  starsTitle: "Dos superestrellas",
  messiYamalTitle: "Messi vs Yamal — preparación para la final",
  tokensTitle: "Tokens más probables (siguiente paso)",
  commercialTitle: "Ingresos $ estrellas / E comercial del equipo",
  corrTitle: "Core_idea — correlaciones de muestra (ilustrativas)",
  teamRTitle: "Medias de preparación del equipo",
  transparencyNote:
    "Las r y los pesos de R son priors estilizados de esta final — no parámetros de una muestra grande.",
  scientistHint:
    "Una F (forma física en vivo) similar puede dar una R (preparación) muy distinta si cambian experiencia, liderazgo, confianza y gestión. F es un residual, no un sustituto de la experiencia.",
  kidStars:
    "Imagina dos corredores con casi la misma energía (forma física). Uno jugó cien partidos grandes y se mantiene calmado (Messi). El otro es más joven y todos gritan su nombre (Yamal). La calma y la experiencia pueden importar tanto como la energía: por eso su “listo para la final” puede ser distinto.",
  dataAsOf: "Datos a",
  statusLabel: "estado",
  docsHelp: "Elige un informe. Las tablas se leen bien en Analista y Científico.",
  docFinalContext: "Contexto final",
  docCoreIdea: "Idea central",
  docTokens: "Tokens",
  docStars: "Estrellas $",
  docLive: "Informe en vivo",
  cliTitle: "CLI Pred_sys_sKy (igual que tu terminal)",
  cliHelp:
    "Ejecuta python -m src.cli <cmd> en la raíz del proyecto. Usa estos botones o el mismo comando en cualquier terminal.",
  cliOutput: "Salida del comando",
  cliEmpty: "La salida aparece aquí después de ejecutar un comando…",
  cliShell: "Equivalente en terminal",
  cliRunning: "Ejecutando…",
  cliForbidden: "Ese comando no está permitido (seguridad).",
  grokTitle: "Preguntar a Grok (CLI headless)",
  grokHelp:
    "Envía tu pregunta con el idioma y el nivel actuales. Igual que: grok -p \"…\" --cwd Pred_sys_sKy --yolo",
  grokPlaceholder: "Pregunta por la final, forma física, cuotas o Core_idea…",
  grokRun: "Ejecutar Grok",
  grokThinking: "Grok está pensando (suele tardar 30–120 s)…",
  grokEmpty: "La respuesta aparece aquí…",
  grokShell: "Terminal",
  level_kid: "Simple",
  level_fan: "Hincha",
  level_analyst: "Analista",
  level_scientist: "Científico",
  level_kid_hint: "≈ 8+",
  level_fan_hint: "aficionado",
  level_analyst_hint: "pro / medios",
  level_scientist_hint: "ciencia de datos",
  level_kid_desc: "Números grandes, historias, quién puede ganar",
  level_fan_desc: "Cara a cara, estrellas, cuotas en lenguaje claro",
  level_analyst_desc: "Edges, tokens, ingresos, espectro de presión",
  level_scientist_desc: "Core_idea F⊥E, ecuación R, correlaciones, transparencia",
  lang: "Idioma",
  tasksTitle: "¿Qué puedo hacer aquí?",
  task1: "Ver quién tiene más chances (Resumen)",
  task2: "Pasar de Simple → Científico para más profundidad",
  task3: "Actualizar pronósticos con CLI (context / run)",
  task4: "Preguntar a Grok en español o inglés",
  fitness: "F física",
  experience: "E exp",
  leadership: "L líder",
  confidence: "C conf",
  manage: "M gestión",
  ready: "R listo",
  favorite: "Favorito leve",
  underdog: "Underdog",
  pctChance: "de chances",
  emptyReports: "Aún no hay informe — ejecuta CLI “context” o “run” primero.",
  a11yNav: "Navegación principal",
  a11yLevels: "Profundidad de explicación",
  a11yLang: "Elegir idioma",
  successCli: "Comando terminado",
  failCli: "Comando falló",
  quickActions: "Acciones rápidas",
  openDocs: "Abrir docs",
  askAboutStars: "Preguntar por estrellas",
  showRawJson: "Mostrar JSON crudo (debug)",
  hideRawJson: "Ocultar JSON crudo",
  humanReadableNote:
    "Los números y etiquetas se muestran para personas. El JSON crudo es opcional para depurar o exportar — no es la vista por defecto.",
  tokenPath: "Camino más probable",
  jointP: "Probabilidad conjunta",
  revenuePath: "Índice de ingresos del camino",
  revenueExpected: "Ingresos esperados (índice)",
  depth: "Profundidad",
  token: "Token",
  commercialHeadline: "Titulares comerciales",
  teamCommercial: "Comercial esperado del equipo ($M)",
  highestPressure: "Mayor espectro de presión",
  highestMass: "Mayor masa de presión $",
  highestMv: "Mayor MV de transferencia",
  highestUpside: "Mayor upside de final $",
  primaryPair: "Par rival principal",
  downloadPdf: "Descargar informe PDF",
  downloadingPdf: "Preparando PDF…",
  pdfHint: "Informe completo legible: cuotas, tokens, estrellas $, Core_idea F/E/L/C/M/R, equipos, transparencia",
  pdfError: "No se pudo descargar el PDF. Prueba CLI: python -m src.cli pdf --lang es",
};

const catalogs: Record<Lang, Dict> = { en, es };

export function t(lang: Lang, key: string): string {
  return catalogs[lang][key] ?? catalogs.en[key] ?? key;
}

export function levelMeta(lang: Lang) {
  return (["kid", "fan", "analyst", "scientist"] as AudienceLevel[]).map((id) => ({
    id,
    label: t(lang, `level_${id}`),
    ageHint: t(lang, `level_${id}_hint`),
    description: t(lang, `level_${id}_desc`),
  }));
}

export function defaultGrokQuestion(lang: Lang): string {
  return lang === "es"
    ? "¿Por qué Messi y Yamal pueden tener una forma física similar pero una preparación muy distinta para la final?"
    : "Why can Messi and Yamal have similar fitness but very different readiness for the final?";
}

export function kidCopy(
  lang: Lang,
  opts: {
    espFav: boolean;
    favPct: string;
    dogPct: string;
    messiR?: number;
    yamalR?: number;
  },
) {
  const fav = opts.espFav
    ? lang === "es"
      ? "España"
      : "Spain"
    : lang === "es"
      ? "Argentina"
      : "Argentina";
  const dog = opts.espFav
    ? lang === "es"
      ? "Argentina"
      : "Argentina"
    : lang === "es"
      ? "España"
      : "Spain";

  if (lang === "es") {
    return {
      title: "Final del Mundial — España vs Argentina",
      favorite: fav,
      favorite_pct: opts.favPct,
      underdog: dog,
      underdog_pct: opts.dogPct,
      story: opts.espFav
        ? "Nuestro modelo cree que España tiene un poco más de chances de alzar la copa — pero Argentina (Messi) todavía puede ganar, sobre todo si el partido se alarga."
        : "Nuestro modelo se inclina por Argentina — la defensa fuerte de España hace que siga muy parejo.",
      star_tip:
        opts.messiR != null && opts.yamalR != null
          ? `Preparación Messi R≈${opts.messiR}% · Yamal R≈${opts.yamalR}% (forma física parecida; experiencia y calma bajo presión distintas).`
          : "Las estrellas importan: la forma física no es lo mismo que la experiencia o la calma en el ruido de una final.",
    };
  }
  return {
    title: "World Cup Final — Spain vs Argentina",
    favorite: fav,
    favorite_pct: opts.favPct,
    underdog: dog,
    underdog_pct: opts.dogPct,
    story: opts.espFav
      ? "Our model thinks Spain are a little more likely to lift the cup — but Argentina (Messi) can still win, especially if the game goes long."
      : "Our model leans Argentina — Spain’s strong defense still makes this very close.",
    star_tip:
      opts.messiR != null && opts.yamalR != null
        ? `Messi readiness R≈${opts.messiR}% · Yamal R≈${opts.yamalR}% (same-ish fitness, different experience & calm under pressure).`
        : "Stars matter: fitness is not the same as experience or calm under the final’s noise.",
  };
}
