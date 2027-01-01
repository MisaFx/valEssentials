const $ = (id) => document.getElementById(id),
  key = new URLSearchParams(location.search).get("key");
function el(t, c, ...k) {
  const e = document.createElement(t);
  if (c) e.className = c;
  e.append(...k.filter((x) => x != null));
  return e;
}
function img(s) {
  const i = el("img");
  i.alt = "";
  i.loading = "lazy";
  if (s) i.src = s;
  else i.style.visibility = "hidden";
  return i;
}
function btn(t, on, fn) {
  const b = el("button", on ? "on" : "", t);
  b.onclick = fn;
  return b;
}
const cell = (l, v, c = "") => el("div", "cell " + c, el("small", "", l), el("b", "", String(v)));
const keys =
  "matches trends agent map weapons live shop collection settings daily acc night bundles language theme".split(
    " ",
  );
const langs = {
  English:
    "Match history|Trends|Agents|Maps|Weapons|Live match|Store|Collection|Settings|Store|Accessories|Night market|Bundles|Language|Colour theme",
  Deutsch:
    "Matchverlauf|Trends|Agenten|Karten|Waffen|Live-Match|Shop|Sammlung|Einstellungen|Shop|Zubehör|Nachtmarkt|Pakete|Sprache|Farbschema",
  Español:
    "Historial|Tendencias|Agentes|Mapas|Armas|En vivo|Tienda|Colección|Ajustes|Tienda|Accesorios|Mercado nocturno|Lotes|Idioma|Tema de color",
  Français:
    "Historique|Tendances|Agents|Cartes|Armes|En direct|Boutique|Collection|Paramètres|Boutique|Accessoires|Marché nocturne|Packs|Langue|Thème",
  Italiano:
    "Cronologia|Andamento|Agenti|Mappe|Armi|In diretta|Negozio|Collezione|Impostazioni|Negozio|Accessori|Mercato notturno|Pacchetti|Lingua|Tema colore",
  Nederlands:
    "Wedstrijden|Trends|Agents|Kaarten|Wapens|Live|Winkel|Collectie|Instellingen|Winkel|Accessoires|Nachtmarkt|Bundels|Taal|Kleurthema",
  Polski:
    "Historia meczów|Trendy|Agenci|Mapy|Broń|Na żywo|Sklep|Kolekcja|Ustawienia|Sklep|Akcesoria|Nocny targ|Zestawy|Język|Motyw",
  "Português (Brasil)":
    "Histórico|Tendências|Agentes|Mapas|Armas|Ao vivo|Loja|Coleção|Configurações|Loja|Acessórios|Mercado noturno|Pacotes|Idioma|Tema de cor",
  Türkçe:
    "Maç geçmişi|Eğilimler|Ajanlar|Haritalar|Silahlar|Canlı maç|Mağaza|Koleksiyon|Ayarlar|Mağaza|Aksesuarlar|Gece pazarı|Paketler|Dil|Renk teması",
  Русский:
    "История матчей|Динамика|Агенты|Карты|Оружие|Текущий матч|Магазин|Коллекция|Настройки|Магазин|Аксессуары|Ночной рынок|Наборы|Язык|Тема",
  Filipino:
    "Mga laban|Takbo|Mga agent|Mga mapa|Mga armas|Live na laban|Tindahan|Koleksyon|Mga setting|Tindahan|Mga accessory|Night market|Mga bundle|Wika|Kulay",
  简体中文: "比赛记录|趋势|特工|地图|武器|实时对局|商店|收藏|设置|商店|配件|夜市|捆绑包|语言|颜色主题",
  日本語:
    "戦績|推移|エージェント|マップ|武器|試合中|ストア|コレクション|設定|ストア|アクセサリー|ナイトマーケット|バンドル|言語|カラーテーマ",
  한국어: "전적|추세|요원|맵|무기|실시간 경기|상점|컬렉션|설정|상점|액세서리|야시장|번들|언어|색상 테마",
};
let S = {
  theme: "colour",
  h: 270,
  blur: 24,
  lang: "English",
  compact: false,
  still: false,
  start: "matches",
};
try {
  Object.assign(S, JSON.parse(localStorage.prefs || "{}"));
} catch (e) {}
const T = (k) => (langs[S.lang] || langs.English).split("|")[keys.indexOf(k)];
function apply() {
  const r = document.documentElement;
  r.dataset.theme = S.theme;
  r.style.setProperty("--h", S.h);
  r.style.setProperty("--blur", S.blur + "px");
  document.body.classList.toggle("compact", S.compact);
  document.body.classList.toggle("still", S.still);
  try {
    localStorage.prefs = JSON.stringify(S);
  } catch (e) {}
}
let tab,
  data,
  store,
  coll,
  queue = "All",
  shelf = "daily",
  kind = "Skins";
async function api(p) {
  const d = await (
    await fetch("/api/" + p + (p.includes("?") ? "&" : "?") + "key=" + encodeURIComponent(key))
  ).json();
  if (d.error) throw Error(d.error);
  $("saved").textContent = d.saved ? "Saved data from " + d.saved : "";
  return d;
}
function nav() {
  document
    .querySelector("nav")
    .replaceChildren(...keys.slice(0, 9).map((k) => btn(T(k), tab === k, () => show(k))));
}
const sum = (a, f) => a.reduce((t, x) => t + f(x), 0),
  kd = (a) =>
    (
      sum(a, (m) => m.k) /
      Math.max(
        1,
        sum(a, (m) => m.d),
      )
    ).toFixed(2),
  hs = (a) =>
    Math.round(
      (100 * sum(a, (m) => m.head)) /
        Math.max(
          1,
          sum(a, (m) => m.shots),
        ),
    ) + "%",
  per = (a, f) =>
    Math.round(
      sum(a, f) /
        Math.max(
          1,
          sum(a, (m) => m.rounds),
        ),
    ),
  win = (a) => Math.round((100 * a.filter((m) => m.won).length) / Math.max(1, a.length)) + "%";
const modes = {
  All: "All modes",
  Competitive: "Competitive",
  Unrated: "Unrated",
  Swiftplay: "Swiftplay",
  Spikerush: "Spike Rush",
  Deathmatch: "Deathmatch",
  Hurm: "Team Deathmatch",
  Ggteam: "Escalation",
  Onefa: "Replication",
  Premier: "Premier",
  Custom: "Custom",
};
function dropdown() {
  const box = el("div", "drop"),
    b = btn((modes[queue] || queue) + " ▾", false, () => {
      const m = box.querySelector(".menu");
      if (m) return m.remove();
      box.append(
        el(
          "div",
          "menu glass",
          ...[...new Set([...Object.keys(modes), ...data.matches.map((m) => m.queue)])].map((q) =>
            btn(modes[q] || q, q === queue, () => {
              queue = q;
              statsView();
            }),
          ),
        ),
      );
    });
  box.append(b);
  return box;
}
function statsView() {
  const a = data.matches.filter((m) => queue === "All" || m.queue === queue),
    out = [
      dropdown(),
      el(
        "div",
        "sum glass",
        ...[
          ["Matches", a.length],
          ["K/D", kd(a)],
          ["HS %", hs(a)],
          ["Win %", win(a)],
          ["ADR", per(a, (m) => m.dmg)],
          ["ACS", per(a, (m) => m.score)],
        ].map(([l, v]) => el("div", "", el("small", "", l), el("b", "big", String(v)))),
      ),
    ];
  if (tab === "matches")
    for (const m of a)
      out.push(
        el(
          "div",
          "row" + (m.won ? " ally" : ""),
          img(m.icon),
          el("div", "who", el("b", "", m.map), el("small", "", m.when + ", " + m.agent)),
          cell("Score", m.result),
          cell("K/D/A", m.k + "/" + m.d + "/" + m.a),
          cell("K/D", kd([m])),
          cell("HS %", hs([m]), "extra"),
          cell(
            "ADR",
            per([m], (x) => x.dmg),
            "extra",
          ),
          cell(
            "ACS",
            per([m], (x) => x.score),
            "extra",
          ),
        ),
      );
  if (tab === "map") {
    const g = {};
    for (const m of a) (g[m.map] ??= []).push(m);
    out.push(
      el(
        "div",
        "maps",
        ...Object.entries(g).map(([n, l]) => {
          const r = el(
            "div",
            "row ally",
            el("div", "who", el("b", "big", n)),
            cell("Matches", l.length),
            cell("Win %", win(l)),
            cell("K/D", kd(l)),
          );
          if (l[0].art) r.style.backgroundImage = "linear-gradient(#0008,#0008),url(" + l[0].art + ")";
          return r;
        }),
      ),
    );
  }
  if (tab === "agent") {
    const g = {};
    for (const m of a) (g[m[tab]] ??= []).push(m);
    for (const [n, l] of Object.entries(g).sort((x, y) => y[1].length - x[1].length))
      out.push(
        el(
          "div",
          "row ally",
          tab === "agent" ? img(l[0].icon) : null,
          el("div", "who", el("b", "", n)),
          cell("Matches", l.length),
          cell("Win %", win(l)),
          cell("K/D", kd(l)),
          cell("HS %", hs(l)),
          cell(
            "ACS",
            per(l, (m) => m.score),
            "extra",
          ),
        ),
      );
  }
  if (tab === "weapons") {
    const w = {};
    for (const m of a)
      for (const [n, v] of Object.entries(m.weapons)) {
        const t = (w[n] ??= { k: 0, d: 0, icon: v.icon });
        t.k += v.k;
        t.d += v.d;
      }
    for (const [n, v] of Object.entries(w).sort((x, y) => y[1].k - x[1].k)) {
      const i = img(v.icon);
      i.style.width = "120px";
      out.push(
        el("div", "row ally", i, el("div", "who", el("b", "", n)), cell("Kills", v.k), cell("Died by", v.d)),
      );
    }
  }
  if (tab === "trends") out.push(trends(a));
  $("view").replaceChildren(...out);
}
let metric = "K/D",
  days = 0;
const metrics = {
  "K/D": (m) => +kd([m]),
  "HS %": (m) => parseInt(hs([m])),
  ADR: (m) => per([m], (x) => x.dmg),
  ACS: (m) => per([m], (x) => x.score),
  Kills: (m) => m.k,
};
const day = (t) => new Date(t).toLocaleDateString([], { day: "numeric", month: "short" });
function svg(t, a, text) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", t);
  for (const k in a) e.setAttribute(k, a[k]);
  if (text != null) e.textContent = text;
  return e;
}
function trends(all) {
  const a = all.filter((m) => !days || m.ts > Date.now() - days * 864e5).reverse(),
    v = a.map(metrics[metric]),
    top = Math.max(1, ...v),
    info = el("b", "big", a.length ? "Point at or tap a match" : "No matches in this period");
  const g = svg("svg", { viewBox: "0 0 800 280" }),
    x = (i) => 40 + (i * 740) / Math.max(1, a.length - 1),
    y = (n) => 240 - (n / top) * 220;
  for (const f of [0, 0.5, 1])
    g.append(
      svg("line", { x1: 40, x2: 780, y1: y(top * f), y2: y(top * f), stroke: "var(--line)" }),
      svg("text", { x: 0, y: y(top * f) + 4, fill: "var(--text)", "font-size": 12 }, +(top * f).toFixed(1)),
    );
  g.append(
    svg("polyline", {
      fill: "none",
      stroke: "var(--accent)",
      "stroke-width": 3,
      points: v.map((n, i) => x(i) + "," + y(n)).join(" "),
    }),
  );
  const step = Math.ceil(a.length / 6) || 1;
  a.forEach((m, i) => {
    const c = svg("circle", { cx: x(i), cy: y(v[i]), r: 7, fill: m.won ? "#3ddc97" : "#ff5d73" });
    c.onpointerenter = c.onclick = () =>
      (info.textContent = m.when + ", " + m.map + ", " + m.agent + ": " + metric + " " + v[i]);
    g.append(c);
    if (i % step === 0)
      g.append(
        svg(
          "text",
          { x: x(i), y: 268, fill: "var(--text)", "font-size": 12, "text-anchor": "middle" },
          day(m.ts),
        ),
      );
  });
  return el(
    "div",
    "panel glass",
    el(
      "div",
      "pills",
      ...Object.keys(metrics).map((k) =>
        btn(k, k === metric, () => {
          metric = k;
          statsView();
        }),
      ),
    ),
    el(
      "div",
      "pills",
      ...[
        [7, "7 days"],
        [30, "30 days"],
        [0, "All time"],
      ].map(([d, l]) =>
        btn(l, d === days, () => {
          days = d;
          statsView();
        }),
      ),
    ),
    info,
    g,
  );
}
async function detail(id) {
  const box = el("div", "modal"),
    inner = el("div", "panel menu-box", "Loading");
  box.append(inner);
  box.onclick = (e) => {
    if (e.target === box) box.remove();
  };
  document.body.append(box);
  try {
    const d = await api("skin?id=" + id);
    let lv = [...d.levels].reverse().find((l) => l.owned) || d.levels[0],
      ch = d.chromas[0];
    const draw = (shown) => {
      const media = shown.video ? el("video") : img(shown.icon || d.levels[0].icon);
      if (shown.video) {
        media.src = shown.video;
        media.controls = media.autoplay = true;
      }
      const pick = (list, cur, set) =>
        el(
          "div",
          "pills",
          ...list.map((p, i) =>
            btn(
              (p.name.match(/Variant \d+ ([^)]+)/)?.[1] ||
                p.name.match(/Level \d+/)?.[0] ||
                (i ? "Option " + (i + 1) : "Base")) + (p.owned ? " ✓" : ""),
              p === cur,
              () => {
                set(p);
                draw(p);
              },
            ),
          ),
        );
      const eq =
        d.mine && lv.owned && ch.owned
          ? btn("Equip for next match", false, async () => {
              eq.textContent = "Equipping";
              const r = await (
                await fetch("/api/equip?" + new URLSearchParams({ key, id, level: lv.id, chroma: ch.id }), {
                  method: "POST",
                })
              ).json();
              eq.textContent = r.error || "Equipped";
            })
          : null;
      inner.replaceChildren(
        btn("Close", false, () => box.remove()),
        el("h2", "", d.name),
        media,
        el("small", "", "Upgrades"),
        pick(d.levels, lv, (p) => (lv = p)),
        el("small", "", "Variants"),
        pick(d.chromas, ch, (p) => (ch = p)),
        eq || el("small", "", "Select versions marked ✓ to equip."),
      );
    };
    draw(ch);
  } catch (e) {
    inner.textContent = e.message;
  }
}
async function installUpdate(label) {
  label.textContent = "Updating, the app will restart";
  const error = await window.pywebview.api.update();
  if (error) label.textContent = error;
}
let reminded = "";
async function checkUpdate() {
  const u = await (await fetch("/api/update?key=" + encodeURIComponent(key))).json();
  if (!u.version || u.version === reminded || location.hostname !== "127.0.0.1") return;
  reminded = u.version;
  $("upd")?.remove();
  const b = btn("Update " + u.version, true, () => installUpdate(b));
  b.id = "upd";
  document.querySelector("header b").after(b);
  const box = el("div", "modal");
  const now = btn("Update now", true, () => installUpdate(now));
  box.append(
    el(
      "div",
      "panel menu-box",
      el("h2", "", "Update available"),
      el("p", "", "valEssentials " + u.version + " is ready to install."),
      el("div", "pills", now, btn("Later", false, () => box.remove())),
    ),
  );
  document.body.append(box);
}
checkUpdate();
setInterval(checkUpdate, 900000);
const card = (x) => {
  const c = el(
    "div",
    "card",
    el("small", "", x.tier || ""),
    el("b", "", x.name),
    img(x.icon),
    x.price != null ? el("b", "big", x.price + " " + x.cur) : null,
    x.off ? el("small", "", x.off + "% off") : null,
  );
  if (x.color) c.style.setProperty("--tier", x.color);
  if (x.id) {
    c.style.cursor = "pointer";
    c.onclick = () => detail(x.id);
  }
  return c;
};
const time = (s) =>
  Math.floor(s / 86400) + "d " + Math.floor((s % 86400) / 3600) + "h " + Math.floor((s % 3600) / 60) + "m";
function shopView() {
  const w = store.wallet,
    s = store[shelf],
    out = [
      el(
        "div",
        "sum glass",
        ...[
          ["Valorant Points", w.vp],
          ["Kingdom Credits", w.kc],
          ["Radianite", w.rad],
        ].map(([l, v]) => el("div", "", el("small", "", l), el("b", "big", String(v)))),
      ),
      el(
        "div",
        "pills",
        ...["daily", "acc", "night", "bundles"].map((k) =>
          btn(T(k), shelf === k, () => {
            shelf = k;
            shopView();
          }),
        ),
      ),
    ];
  if (shelf === "bundles")
    for (const b of s)
      out.push(
        el(
          "div",
          "panel glass",
          el("b", "big", b.name + ", " + b.price + " VP"),
          el("small", "", time(b.seconds)),
          el("div", "shelf", ...b.items.map(card)),
        ),
      );
  else
    out.push(
      el(
        "small",
        "",
        shelf === "daily" ? time(store.seconds) : shelf === "acc" ? time(store.accSeconds) : "",
      ),
      s.length
        ? el("div", "shelf", ...s.map(card))
        : el("div", "panel glass", "Night market is not available right now."),
    );
  $("view").replaceChildren(...out);
}
function collView() {
  $("view").replaceChildren(
    el(
      "div",
      "pills",
      ...Object.keys(coll.groups).map((k) =>
        btn(k + " (" + coll.groups[k].length + ")", kind === k, () => {
          kind = k;
          collView();
        }),
      ),
    ),
    el("div", "grid", ...coll.groups[kind].map(card)),
  );
}
function settings() {
  const panel = (t, ...k) => el("div", "panel glass", el("b", "big", t), ...k),
    set = (k, v) => {
      S[k] = v;
      apply();
      nav();
      settings();
    };
  const slider = (k, min, max, id) => {
    const i = el("input");
    i.type = "range";
    i.id = id;
    i.min = min;
    i.max = max;
    i.value = S[k];
    i.style.width = "100%";
    i.oninput = () => {
      S[k] = +i.value;
      apply();
    };
    return i;
  };
  const toggle = (k, l) => btn(l + (S[k] ? " ✓" : ""), S[k], () => set(k, !S[k]));
  const out = [
    panel(
      T("theme"),
      el(
        "div",
        "pills",
        ...["black", "white", "colour"].map((t) =>
          btn(t[0].toUpperCase() + t.slice(1), S.theme === t, () => set("theme", t)),
        ),
      ),
      el("small", "", "Hue"),
      slider("h", 0, 360, "hue"),
      el("small", "", "Glass blur"),
      slider("blur", 0, 48, ""),
    ),
    panel(
      T("language"),
      el("div", "grid", ...Object.keys(langs).map((l) => btn(l, S.lang === l, () => set("lang", l)))),
    ),
    panel("Display", el("div", "pills", toggle("compact", "Compact rows"), toggle("still", "Reduce motion"))),
    panel(
      "Start page",
      el(
        "div",
        "pills",
        ...["matches", "live", "shop", "collection"].map((k) =>
          btn(T(k), S.start === k, () => set("start", k)),
        ),
      ),
    ),
  ];
  if (location.hostname === "127.0.0.1")
    out.push(panel("Phone", el("p", "", "Open on the same Wi-Fi and keep private: __PHONE__")));
  $("view").replaceChildren(...out);
}
async function load() {
  const now = tab,
    v = $("view"),
    stale = () => tab !== now;
  try {
    if (now === "settings") return settings();
    if (now === "live") {
      const d = await api("live");
      if (stale()) return;
      v.replaceChildren(
        el("h2", "", d.state),
        ...d.players
          .sort((a, b) => b.ally - a.ally)
          .map((p) =>
            el(
              "div",
              "row" + (p.ally ? " ally" : ""),
              img(p.icon),
              el(
                "div",
                "who",
                el("b", "", p.name + (p.me ? " (you)" : "")),
                el("small", "", p.agent + (p.seen ? ", was in your previous match" : "")),
              ),
              el("div", "", p.rank + (p.icon && p.rr != null ? ", " + p.rr + " RR" : "")),
            ),
          ),
      );
    } else if (now === "shop") {
      store = await api("shop");
      if (!stale()) shopView();
    } else if (now === "collection") {
      coll ??= await api("collection");
      if (!stale()) collView();
    } else {
      if (!data) {
        data = await api("stats");
        const p = data.profile,
          r = (l, x) => el("p", "", img(x.icon), el("b", "big", x.rank), el("small", "", l));
        $("me").replaceChildren(
          img(p.card),
          el("h2", "", p.name),
          r("Current", p.current),
          r("Peak", p.peak),
        );
      }
      if (!stale()) statsView();
    }
  } catch (e) {
    if (!stale()) v.textContent = e.message;
  }
}
function show(t) {
  tab = t;
  nav();
  $("view").textContent = "…";
  load();
}
document.querySelectorAll("[data-w]").forEach((b) => (b.onclick = () => window.pywebview.api[b.dataset.w]()));
apply();
show(innerWidth < 700 ? "shop" : S.start);
setInterval(() => {
  if (tab === "live") load();
}, 15000);
