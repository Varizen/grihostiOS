// Shared helpers for the গৃহস্থী ওএস RFQ download gate.
// Lives under functions/ so Cloudflare Pages picks it up automatically.
// Files starting with "_" are not routed as endpoints.

export const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export const PACKAGES = [
  {
    id: "STFL-PRJ-2026-0001",
    name_en: "Storefront Ullon Road 828 SQFT",
    name_bn: "উলন রোড স্টোরফ্রন্ট ৮২৮ বর্গফুট",
    tag: "173 Ullon · 828 sq ft two-storey steel-frame retail · Dhaka",
    file: "STFL-PRJ-2026-0001_Storefront_Ullon_Road_828_SQFT.zip",
    cover: "STFL-PRJ-2026-0001.webp",
    due: "2026-12-31",
  },
  {
    id: "STFL-PRJ-2026-0002",
    name_en: "Kit House Purbachal 160 SQFT",
    name_bn: "কিট হাউস পূর্বাচল ১৬০ বর্গফুট",
    tag: "Site A · Plot 013, Road 107B, Sector 10, Purbachal New Town, Dhaka 1460",
    file: "STFL-PRJ-2026-0002_Kit_House_Purbachal_160_SQFT.zip",
    cover: "STFL-PRJ-2026-0002.webp",
    due: "2026-12-31",
  },
  {
    id: "STFL-PRJ-2026-0003",
    name_en: "Flatpack Offgrid Mawna 160 SQFT",
    name_bn: "ফ্ল্যাটপ্যাক অফগ্রিড মাওনা ১৬০ বর্গফুট",
    tag: "Site B · Barotopa Bazar, Mawna Union, Sreepur, Gazipur · 100% off-grid",
    file: "STFL-PRJ-2026-0003_Flatpack_Offgrid_Mawna_160_SQFT.zip",
    cover: "STFL-PRJ-2026-0003.webp",
    due: "2026-12-31",
  },
  {
    id: "STFL-PRJ-2026-0004",
    name_en: "গৃহস্থী ওএস Residential Rental Agentship 1278 SQFT",
    name_bn: "গৃহস্থী রেসিডেন্সিয়াল রেন্টাল এজেন্টশিপ ১২৭৮ বর্গফুট",
    tag: "STFL House, Dhaka · land with house · exclusive rental agency · First Right of Refusal",
    file: "STFL-PRJ-2026-0004_GrihostiOS_Residential_Rental_Agentship_1278_SQFT.zip",
    // -3 suffix: the cover is re-rendered from the workbook that now carries
    // the response deadline, and /assets/* is served with immutable
    // max-age=31536000 — the bare name would keep serving the old title band
    // from the edge cache.
    cover: "STFL-PRJ-2026-0004-3.webp",
    due: "2026-12-31",
  },
];

export function json(data, status = 200) {
  return new Response(JSON.stringify(data, null, 2), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
    },
  });
}

export function normEmail(v) {
  return String(v == null ? "" : v).trim().toLowerCase();
}

export function validEmail(v) {
  return EMAIL_RE.test(normEmail(v));
}

/**
 * When the Cloudflare API token is unavailable (expired, or the account is on
 * a plan that cannot call Email Routing), the gate can still release the
 * download link. Set RFQ_GATE_FALLBACK=1 on the Pages project to enable it.
 * This is deliberately explicit: it disables email verification, so it must
 * be a conscious operator choice, not a silent degradation.
 */
export function gateFallback(env) {
  return String(env.RFQ_GATE_FALLBACK || "").trim() === "1";
}

const GATE_MODE_KEY = "gate:mode";

/**
 * Which gate mode is active right now:
 *   "email"   — Cloudflare Email Routing sends a verification link
 *   "instant" — no email is sent; downloads unlock on register
 * The page reads this so its copy never promises an email that is not sent.
 * Probes the credential (cached in KV for 5 minutes) because a token can be
 * present yet dead.
 */
export async function gateMode(env) {
  if (gateFallback(env)) return "instant";
  if (!env.CF_ACCOUNT_ID) return "instant";
  if (!env.CF_API_TOKEN && !env.CF_OAUTH_REFRESH_TOKEN) return "instant";
  try {
    const cached = await env.RFQ_PACKAGES.get(GATE_MODE_KEY);
    if (cached === "email" || cached === "instant") return cached;
  } catch (_) {}
  const probe = await cfApi(env, "/email/routing/addresses?per_page=5", { method: "GET" });
  const mode = probe.ok ? "email" : "instant";
  try {
    await env.RFQ_PACKAGES.put(GATE_MODE_KEY, mode, { expirationTtl: 300 });
  } catch (_) {}
  return mode;
}

/**
 * True when the Cloudflare API rejected our credentials (expired or
 * under-scoped token) or could not be reached at all. The gate treats this
 * the same as fallback mode so a dead token can never take the download gate
 * offline.
 */
export function isAuthFailure(res) {
  return !!res && (res.status === 0 || res.status === 401 || res.status === 403);
}

/** 32 hex chars — good enough for a single-use download token. */
export function newToken(bytes = 16) {
  const b = new Uint8Array(bytes);
  crypto.getRandomValues(b);
  return Array.from(b, (x) => x.toString(16).padStart(2, "0")).join("");
}

const OAUTH_CLIENT_ID = "54d11594-84e4-41aa-b438-e81b8fa78ee7";
const OAUTH_TOKEN_URL = "https://dash.cloudflare.com/oauth2/token";
const OAUTH_CACHE_KEY = "oauth:access";
const OAUTH_REFRESH_KEY = "oauth:refresh";

/**
 * Mint a short-lived Cloudflare access token from the OAuth refresh token.
 *
 * Cloudflare rotates the refresh token on every use, so the rotated value is
 * persisted in KV and preferred over the CF_OAUTH_REFRESH_TOKEN env seed on
 * the next call. Without that, the first refresh would invalidate the seed
 * and every later call would fail with invalid_grant.
 */
async function oauthAccessToken(env, force = false) {
  if (!force) {
    try {
      const cached = await env.RFQ_PACKAGES.get(OAUTH_CACHE_KEY);
      if (cached) return cached;
    } catch (_) {}
  }
  let rt = null;
  try {
    rt = await env.RFQ_PACKAGES.get(OAUTH_REFRESH_KEY);
  } catch (_) {}
  if (!rt) rt = env.CF_OAUTH_REFRESH_TOKEN;
  if (!rt) return null;
  let r;
  try {
    r = await fetch(OAUTH_TOKEN_URL, {
      method: "POST",
      headers: { "content-type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        grant_type: "refresh_token",
        refresh_token: rt,
        client_id: OAUTH_CLIENT_ID,
      }).toString(),
    });
  } catch (_) {
    return null;
  }
  if (!r.ok) return null;
  let j = null;
  try {
    j = await r.json();
  } catch (_) {
    return null;
  }
  const at = j && j.access_token;
  if (!at) return null;
  try {
    await env.RFQ_PACKAGES.put(OAUTH_CACHE_KEY, at, { expirationTtl: 3000 });
    if (j.refresh_token) {
      await env.RFQ_PACKAGES.put(OAUTH_REFRESH_KEY, j.refresh_token);
    }
  } catch (_) {}
  return at;
}

async function cfFetch(acct, token, path, init) {
  const url = `https://api.cloudflare.com/client/v4/accounts/${acct}${path}`;
  const headers = Object.assign(
    { authorization: `Bearer ${token}`, "content-type": "application/json" },
    init.headers || {}
  );
  let r;
  try {
    r = await fetch(url, Object.assign({}, init, { headers }));
  } catch (e) {
    return { ok: false, status: 0, body: { errors: [{ message: String(e) }] } };
  }
  let body = null;
  try {
    body = await r.json();
  } catch (_) {
    body = null;
  }
  return { ok: r.ok && body && body.success !== false, status: r.status, body };
}

/**
 * Call the Cloudflare API. Returns { ok, status, body } and never throws.
 * Prefers CF_API_TOKEN; if that is missing or rejected, falls back to an
 * access token minted from CF_OAUTH_REFRESH_TOKEN.
 */
export async function cfApi(env, path, init = {}) {
  const acct = env.CF_ACCOUNT_ID;
  if (!acct) {
    return { ok: false, status: 0, body: { errors: [{ message: "CF_ACCOUNT_ID not configured" }] } };
  }
  let res = null;
  if (env.CF_API_TOKEN) {
    res = await cfFetch(acct, env.CF_API_TOKEN, path, init);
    if (res.ok) return res;
    if (res.status !== 401 && res.status !== 403) return res;
  }
  if (env.CF_OAUTH_REFRESH_TOKEN) {
    let at = await oauthAccessToken(env);
    if (at) {
      const res2 = await cfFetch(acct, at, path, init);
      if (res2.ok || res2.status !== 401) return res2;
      // cached access token may be stale — refresh once more
      at = await oauthAccessToken(env, true);
      if (at) return cfFetch(acct, at, path, init);
    }
  }
  return res || { ok: false, status: 0, body: { errors: [{ message: "CF_API_TOKEN / CF_OAUTH_REFRESH_TOKEN not configured" }] } };
}

/** Read the account's destination-address list and find one email. */
export async function findAddress(env, email) {
  const res = await cfApi(env, "/email/routing/addresses?per_page=100", { method: "GET" });
  if (!res.ok) return { ok: false, status: res.status, body: res.body, address: null };
  const list = (res.body && res.body.result) || [];
  const hit = list.find((a) => normEmail(a.email) === normEmail(email));
  return { ok: true, status: 200, body: res.body, address: hit || null };
}

/**
 * KV key layout (namespace RFQ_PACKAGES):
 *   package:<ID>        the .zip bytes
 *   reg:<email>         { email, created, status }
 *   tok:<token>         { email, created }
 */
export function regKey(email) {
  return `reg:${normEmail(email)}`;
}
export function tokKey(token) {
  return `tok:${token}`;
}
