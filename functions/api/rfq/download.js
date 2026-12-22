// GET /api/rfq/download?token=<token>&id=<STFL-PRJ-2026-000N>
//
// The ONLY way to reach a package. Checks the single-use token in KV,
// then streams the .zip out of the private RFQ_PACKAGES namespace.
// The zips are NOT in the public repo, so they cannot be fetched directly.

import { PACKAGES, json, tokKey } from "./_lib.js";

export async function onRequestGet(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  const token = (url.searchParams.get("token") || "").trim();
  const id = (url.searchParams.get("id") || "").trim();

  if (!token) return json({ ok: false, error: "Missing token." }, 401);

  const raw = await env.RFQ_PACKAGES.get(tokKey(token));
  if (!raw) {
    return json(
      { ok: false, error: "Link expired or invalid. Verify your email again." },
      403
    );
  }

  const pkg = PACKAGES.find((p) => p.id === id) || PACKAGES[0];
  const bytes = await env.RFQ_PACKAGES.get(`package:${pkg.id}`, {
    type: "arrayBuffer",
  });
  if (!bytes) {
    return json({ ok: false, error: "Package not found." }, 404);
  }

  return new Response(bytes, {
    status: 200,
    headers: {
      "content-type": "application/zip",
      "content-disposition": `attachment; filename="${pkg.file}"`,
      "content-length": String(bytes.byteLength),
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
    },
  });
}
