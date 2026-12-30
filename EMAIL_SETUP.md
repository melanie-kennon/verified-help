# Verified Aid log-in email — sender setup

Status on Dec 17, 2026: the code is built and tested with fake local
data (34 checks pass). Melanie completed the sender setup the same
day: Resend account created, `mail.verifiedaid.org` verified, a
Sending-access API key created, and `RESEND_API_KEY`,
`VERIFIED_AID_EMAIL_FROM`, and `VERIFIED_AID_EMAIL_REPLY_TO` set in
the Render dashboard. Real sending is still **disabled** on purpose:
`VERIFIED_AID_FOLLOWUP_EMAIL_ENABLED` is not set. Melanie sets it to
`1` in Render as the final switch when she is ready. No real
professional was emailed while testing.

## Why Resend HTTPS, not iCloud/Gmail SMTP

Verified Aid is on a free Render web service. Render blocks outbound
SMTP ports 25, 465 and 587 on free web services, so ordinary SMTP
settings would time out live even if the password were right:
https://render.com/changelog/free-web-services-will-no-longer-allow-outbound-traffic-to-smtp-ports

The code therefore uses Resend's HTTPS email API. When checked on
Dec 16, 2026, Resend listed a free plan at 3,000 emails/month and
100/day: https://resend.com/pricing

## The one setup job, when Melanie chooses it

1. Melanie creates her own Resend account. Do not put her password or
   API key in chat, code, or a file.
2. In Resend, add the sending domain `mail.verifiedaid.org`.
3. Add the exact DKIM/SPF/return-path DNS records Resend shows to the
   `verifiedaid.org` DNS at Porkbun. Do not guess those values. Wait
   until Resend shows the domain as verified.
4. In Resend, create an API key with **Sending access** only, scoped
   to `mail.verifiedaid.org` if Resend offers that choice.
5. In the Render dashboard for the `verified-aid` service, under
   Environment, set these fields:

   - `RESEND_API_KEY` — the sending key, pasted only into Render
   - `VERIFIED_AID_EMAIL_FROM` —
     `Verified Aid <hello@mail.verifiedaid.org>`
   - `VERIFIED_AID_EMAIL_REPLY_TO` — the real inbox Melanie monitors,
     because the email tells people they can reply for help
   - `VERIFIED_AID_FOLLOWUP_EMAIL_ENABLED` — `1`, set last, only after
     the domain shows verified

6. Let Render redeploy. Before the first real account is activated,
   check the domain and key status. Do not create a fake professional
   to test it. A separate one-message provider check to an address
   Melanie chooses needs her go-ahead at that time; otherwise watch
   the Admin message and Resend log on the first real activation.

## What the code will and will not do

- Sends Melanie's approved wording only when an Admin action
  newly approves an account. Approval starts the account's 7
  free days, so the email goes out at approval, paid or not;
  marking the account paid later never sends a second one.
- Never backfills accounts that were already approved, never emails the
  known test account or reserved test/example addresses, and never
  includes a password.
- Claims a permanent database marker before the network call. Sent,
  failed, uncertain, disabled and existing markers all block automatic
  duplicates on later edits, retries, restarts or unpaid/paid toggles.
- While sending is disabled, Admin says plainly that no email went out
  and Melanie needs to let that person know by hand. That account is
  not queued for a surprise email when settings appear later.
- If the provider result is uncertain, Admin says so and the site does
  not send a duplicate.
