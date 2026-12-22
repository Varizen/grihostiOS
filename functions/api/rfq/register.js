// POST /api/rfq/register  { email, name?, company? }
//
// The gate is: the visitor must own a working mailbox before any download
// link is released. We do NOT send the verification mail ourselves — the
// Cloudflare account is on the Workers Free plan, which can only send to
// verified destination addresses. Instead we use Cloudflare's own
// destination-address flow: adding the address makes Cloudflare email the
// mailbox owner a "Verify email address" link (free, unlimited, no sender
// needed). Once the address flips to `verified`, the gate opens for it.
//
// The account must also set env vars:
//   CF_API_TOKEN   — token with Email Routing: Edit + Workers KV: Edit
//   CF_ACCOUNT_ID  — ffdc985581a586cce38fc03d38bd1e61
// under Pages > grihosti-xyz > Settings > Environment variables.

import {
  cfApi, findAddress, json, newToken, normEmail, regKey, tokKey, validEmail,
} from "./_lib.js";

export async function onRequestPost(context) {
  const { request, env } = context;

  let body;
  try {
    body = await request.json();
  } catch (_) {
    return json({ ok: false, error: "Invalid JSON body" }, 400);
  }

  const email = normEmail(body && body.email);
  if (!validEmail(email)) {
    return json({ ok: false, error: "Enter a valid email address." }, 400);
  }

  const existing = await env.RFQ_PACKAGES.get(regKey(email));
  if (existing) {
    const reg = JSON.parse(existing);
    if (reg.status === "verified") {
      // already cleared — mint a fresh token and let them straight through
      const token = newToken();
      await env.RFQ_PACKAGES.put(
        tokKey(token),
        JSON.stringify({ email, created: Date.now() }),
        { expirationTtl: 60 * 60 * 24 }
      );
      return json({ ok: true, status: "verified", token, message: "Email already verified." });
    }
    return json({
      ok: true,
      status: "pending",
      message:
        "We already emailed you a verification link. Open it, then press Continue.",
    });
  }

  // Ask Cloudflare to add the address. This makes Cloudflare send the
  // verification email to the mailbox owner — we never see or store it.
  const add = await cfApi(env, "/email/routing/addresses", {
    method: "POST",
    body: JSON.stringify({ email }),
  });

  if (!add.ok) {
    const msg =
      (add.body && add.body.errors && add.body.errors[0] && add.body.errors[0].message) ||
      "Could not start verification.";
    return json({ ok: false, error: msg, status: add.status }, 502);
  }

  const status = (add.body.result && add.body.result.status) || "unverified";

  await env.RFQ_PACKAGES.put(
    regKey(email),
    JSON.stringify({ email, created: Date.now(), status }),
    { expirationTtl: 60 * 60 * 24 * 30 }
  );

  if (status === "verified") {
    // address was already verified on the account (e.g. an owner address)
    const token = newToken();
    await env.RFQ_PACKAGES.put(
      tokKey(token),
      JSON.stringify({ email, created: Date.now() }),
      { expirationTtl: 60 * 60 * 24 }
    );
    return json({ ok: true, status: "verified", token, message: "Email verified." });
  }

  return json({
    ok: true,
    status: "pending",
    message:
      "Check your inbox — Cloudflare sent a verification link. Open it, then press Continue.",
  });
}

export async function onRequestGet() {
  return json({ ok: false, error: "Use POST" }, 405);
}
