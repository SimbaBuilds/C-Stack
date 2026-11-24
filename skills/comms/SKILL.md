---
name: comms
description: Every outside-world channel for {{PLATFORM_NAME}}: {{SMS_PROVIDER}} business-phone SMS/calls, {{EMAIL_PROVIDER}} for {{TECH_OWNER_EMAIL}} and the AI assistant {{AI_ASSISTANT_NAME}} ({{AI_ASSISTANT_EMAIL}}), {{PUSH_PROVIDER}} push notifications via {{PUSH_BOT_NAME}}, and {{DOCS_PROVIDER}} file/spreadsheet reads. Use when asked to check/read/reply to a text or email, email as {{AI_ASSISTANT_NAME}} or the AI assistant, "address the latest message from <person>", notify or alert {{TECH_OWNER_NAME}} on {{PUSH_PROVIDER}}, or read a {{DOCS_PROVIDER}} file or spreadsheet. Read the contact map here before replying to anyone.
---
<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Comms

One skill per channel would duplicate the contact map and the shared OAuth flow, so both live
here once. Read this file, then open only the channel you need.

| Channel | File | Sending |
|---|---|---|
| {{SMS_PROVIDER}} SMS / calls (client-facing) | [quo.md](quo.md) · [quo-api-reference.md](quo-api-reference.md) | **Confirm exact wording with the user.** No harness block — the guardrail is procedural. |
| {{EMAIL_PROVIDER}} (owner's account, default) | [gmail.md](gmail.md) | **Drafts only.** A hook blocks sends from every account but {{AI_ASSISTANT_NAME}}. |
| Email as {{AI_ASSISTANT_NAME}} | [email_as_ai.md](email_as_ai.md) | Sends allowed. |
| {{PUSH_PROVIDER}} → {{TECH_OWNER_NAME}}'s phone | [telegram.md](telegram.md) | Free — internal notification channel, not client-facing. |
| {{DOCS_PROVIDER}} files / spreadsheets | [drive.md](drive.md) | Read-only. |
| {{OAUTH_PROVIDER}} auth (email + docs) | [google-oauth.md](google-oauth.md) | — |
| All credentials | [creds.md](creds.md) | — |

**Anything outward-facing goes to a real client.** Confirm before sending on {{SMS_PROVIDER}} or
drafting on {{EMAIL_PROVIDER}}; {{PUSH_PROVIDER}} and {{AI_ASSISTANT_NAME}} email are the channels
you can write to freely.

## Contact map

The same people reach {{TECH_OWNER_NAME}} on more than one channel — match them by person, not by
channel. Fill one entry per recurring contact:

- **{{CONTACT_1_NAME}}** — {{SMS_PROVIDER}} `{{CONTACT_1_HANDLE}}` **and** `{{CONTACT_1_EMAIL}}`:
  one person, two channels. {{CONTACT_1_ROLE}} (e.g. the business owner, the one who approves and
  pays for scoped work). Tone: {{CONTACT_1_TONE}} (e.g. formal, brief, signs off with a fixed
  closing). Note relationships, e.g. "often forwards {{CONTACT_2_NAME}}'s operational requests up".
- **{{CONTACT_2_NAME}}** — {{SMS_PROVIDER}} `{{CONTACT_2_HANDLE}}` **and** the shared
  `{{CONTACT_2_EMAIL}}` inbox: one person, two channels. {{CONTACT_2_ROLE}} (e.g. front-line
  coordinator: scheduling, user lookups, upload failures). Tone: {{CONTACT_2_TONE}}. How the owner
  replies: plainly, takes ownership of platform issues, explains how the system actually works.
- **{{CONTACT_N_NAME}}** — `{{CONTACT_N_HANDLE}}` · {{CONTACT_N_ROLE}} · tone: …

Captured threads, for tone and for what "address the latest message from <person>" means:
[quo-conversations.md](quo-conversations.md) · [gmail-conversations.md](gmail-conversations.md).

## Screenshots

If the {{SMS_PROVIDER}} API returns inbound MMS/screenshot `media` as a fetchable URL, download it
and Read the file; see [quo.md](quo.md). {{EMAIL_PROVIDER}} attachments are fetchable normally.

## Style

When drafting or sending messages, match {{TECH_OWNER_NAME}}'s past correspondence with that
recipient (see the conversation logs above).
