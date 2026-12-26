// GET /api/rfq/status?email=...
//
// Polled by the page after register. Re-checks the address against the
// Cloudflare destination-address list: the moment it reads `verified`,
// the gate opens and a single-use download token is minted.

import {
  cfApi, findAddress, gateFallback, isAuthFailure, json, newToken, normEmail, regKey,
  tokKey, validEmail,
} from "./_lib.js";

export async function onRequestGet(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  const email = normEmail(url.searchParams.get("email"));

  if (!validEmail(email)) {
    return json({ ok: false, error: "Enter a valid email address." }, 400);
  }

  const hit = await findAddress(env, email);
  if (!hit.ok) {
    // Fallback mode: the Cloudflare API token is unavailable. If the address
    // already registered, release a fresh download token instead of failing.
    if (gateFallback(env) || isAuthFailure(hit)) {
      const existing = await env.RFQ_PACKAGES.get(regKey(email));
      if (existing) {
        const token = newToken();
        await env.RFQ_PACKAGES.put(
          tokKey(token),
          JSON.stringify({ email, created: Date.now() }),
          { expirationTtl: 60 * 60 * 24 }
        );
        return json({ ok: true, status: "verified", token, fallback: true });
      }
      return json({ ok: true, status: "pending" });
    }
    return json({ ok: false, error: "Verification service unavailable." }, 502);
  }

  const verified = !!(hit.address && hit.address.status === "verified");

  if (verified) {
    await env.RFQ_PACKAGES.put(
      regKey(email),
      JSON.stringify({ email, created: Date.now(), status: "verified" }),
      { expirationTtl: 60 * 60 * 24 * 30 }
    );
    const token = newToken();
    await env.RFQ_PACKAGES.put(
      tokKey(token),
      JSON.stringify({ email, created: Date.now() }),
      { expirationTtl: 60 * 60 * 24 }
    );
    return json({ ok: true, status: "verified", token });
  }

  return json({ ok: true, status: "pending" });
}
