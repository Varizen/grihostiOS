// POST /api/rfq/test-send-email
// Diagnostic endpoint to test if Cloudflare Email Sending API works with CF_API_TOKEN

import { cfApi, json } from "./_lib.js";

export async function onRequestPost(context) {
  const { request, env } = context;
  let body;
  try {
    body = await request.json();
  } catch (_) {
    return json({ ok: false, error: "Invalid JSON" }, 400);
  }

  const to = body.to || "shoeb.tahseen@varizen.co";
  const from = env.RFQ_FROM || "hi@grihosti.xyz";

  // Test 1: Cloudflare Email Routing / Sending API endpoint
  // POST /accounts/{account_id}/email/routing/send or /email/sending/send or email routing rules
  const res1 = await cfApi(env, "/email/routing/addresses", { method: "GET" });

  return json({
    ok: true,
    cfAccount: !!env.CF_ACCOUNT_ID,
    cfToken: !!env.CF_API_TOKEN,
    routingAddresses: res1
  });
}
