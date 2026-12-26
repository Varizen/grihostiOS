// POST /api/rfq/admin-reg?email=<address>
//
// Maintenance endpoint: removes a registration record (and any download
// tokens minted for it) from the private RFQ_PACKAGES KV namespace, so the
// address can register again from scratch.
//
// Protected by the RFQ_ADMIN_KEY secret. When that secret is unset the
// endpoint answers 404, so it is inert unless deliberately enabled.
//
// Header: x-admin-key: <RFQ_ADMIN_KEY>

import { json, normEmail, regKey, validEmail } from "./_lib.js";

export async function onRequestPost(context) {
  const { request, env } = context;

  const key = String(env.RFQ_ADMIN_KEY || "").trim();
  if (!key) return json({ ok: false, error: "Not found." }, 404);

  const given = String(request.headers.get("x-admin-key") || "").trim();
  if (given !== key) return json({ ok: false, error: "Forbidden." }, 403);

  const url = new URL(request.url);
  const email = normEmail(url.searchParams.get("email"));
  if (!validEmail(email)) {
    return json({ ok: false, error: "Enter a valid email address." }, 400);
  }

  const removed = { reg: false, tokens: 0 };

  const existing = await env.RFQ_PACKAGES.get(regKey(email));
  if (existing) {
    await env.RFQ_PACKAGES.delete(regKey(email));
    removed.reg = true;
  }

  // Drop every download token minted for this address.
  let cursor = undefined;
  for (;;) {
    const page = await env.RFQ_PACKAGES.list({ prefix: "tok:", cursor });
    for (const k of page.keys) {
      const raw = await env.RFQ_PACKAGES.get(k.name);
      if (!raw) continue;
      let rec = null;
      try {
        rec = JSON.parse(raw);
      } catch (_) {
        rec = null;
      }
      if (rec && normEmail(rec.email) === email) {
        await env.RFQ_PACKAGES.delete(k.name);
        removed.tokens += 1;
      }
    }
    if (page.list_complete) break;
    cursor = page.cursor;
  }

  return json({ ok: true, email, removed });
}

export async function onRequestGet() {
  return json({ ok: false, error: "Use POST" }, 405);
}
