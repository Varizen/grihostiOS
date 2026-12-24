// POST /api/rfq/admin-upload?id=STFL-PRJ-2026-000N
//
// One-off maintenance endpoint: writes a package ZIP (and its meta entry)
// into the private RFQ_PACKAGES KV namespace. The Pages API token used by
// CI cannot write KV, but the Function itself holds the KV binding, so this
// is the only way to refresh the packages without a KV-scoped token.
//
// Protected by the RFQ_ADMIN_KEY secret. When that secret is unset the
// endpoint answers 404, so it is inert unless deliberately enabled.
//
// Body: the raw ZIP bytes (content-type: application/zip).
// Header: x-admin-key: <RFQ_ADMIN_KEY>

import { PACKAGES, json } from "./_lib.js";

export async function onRequestPost(context) {
  const { request, env } = context;

  const key = String(env.RFQ_ADMIN_KEY || "").trim();
  if (!key) return json({ ok: false, error: "Not found." }, 404);

  const given = String(request.headers.get("x-admin-key") || "").trim();
  if (given !== key) return json({ ok: false, error: "Forbidden." }, 403);

  const url = new URL(request.url);
  const id = (url.searchParams.get("id") || "").trim();
  const pkg = PACKAGES.find((p) => p.id === id);
  if (!pkg) return json({ ok: false, error: "Unknown package id." }, 400);

  const bytes = await request.arrayBuffer();
  if (!bytes || bytes.byteLength < 100) {
    return json({ ok: false, error: "Empty or invalid ZIP body." }, 400);
  }

  await env.RFQ_PACKAGES.put(`package:${pkg.id}`, bytes);
  await env.RFQ_PACKAGES.put(
    `package:${pkg.id}:meta`,
    JSON.stringify({
      id: pkg.id,
      name: pkg.name_en,
      file: pkg.file,
      bytes: bytes.byteLength,
    })
  );

  return json({
    ok: true,
    id: pkg.id,
    bytes: bytes.byteLength,
    file: pkg.file,
  });
}

export async function onRequestGet() {
  return json({ ok: false, error: "Use POST" }, 405);
}
