// GET /api/rfq/packages
//
// Public list of the packages (names + IDs only, no files, no links).
// The page renders the cards from this so the IDs live in one place.
// Sizes come from the small `package:<ID>:meta` entries written by
// push_packages_kv.py — we never pull a whole zip just to answer this.

import { PACKAGES, gateMode, json } from "./_lib.js";

export async function onRequestGet(context) {
  const { env } = context;
  const out = [];
  for (const p of PACKAGES) {
    let meta = null;
    try {
      meta = await env.RFQ_PACKAGES.get(`package:${p.id}:meta`, "json");
    } catch (_) {
      meta = null;
    }
    out.push({
      id: p.id,
      name_en: p.name_en,
      name_bn: p.name_bn,
      tag: p.tag,
      file: p.file,
      cover: p.cover || "",
      due: p.due || "",
      bytes: (meta && meta.bytes) || 0,
      available: !!(meta && meta.bytes),
    });
  }
  return json({ ok: true, gate: await gateMode(env), packages: out });
}
