# {{SMS_PROVIDER}} API — endpoint reference

Base URL `{{SMS_API_BASE_URL}}` · Auth header `{{SMS_AUTH_HEADER}}` · rate limit `{{SMS_RATE_LIMIT}}`.
Phone numbers are E.164 (`{{BUSINESS_PHONE_NUMBER}}`). Official docs: `{{SMS_DOCS_URL}}`
(record a machine-readable dump URL too if the provider publishes one).

Fill the tables below from the provider's docs, then confirm each row empirically. The shape below
is a typical business-SMS API; delete sections your provider lacks.

> Note: provider docs are often thin on pagination — a `maxResults`-style param may work on list
> endpoints while a cursor/page token is mentioned but not consistently documented. Confirm
> empirically.

## Phone Numbers
| Method | Path | Notes |
|--------|------|-------|
| GET | `/phone-numbers` | List numbers + associated users |
| GET | `/phone-numbers/{phoneNumberId}` | Single number |

## Conversations
Order and fields: e.g. descending by last activity; `id`, `participants[]` (E.164),
`phoneNumberId`, `lastActivityAt`, `assignedTo`. Note whether display names are included.
| Method | Path | Params |
|--------|------|--------|
| GET | `/conversations` | `phoneNumberId`, `maxResults`, filters |
| POST | `/conversations/{id}/<state-change>` | e.g. mark read / done / open |

## Messages
| Method | Path | Params / Body |
|--------|------|---------------|
| GET | `/messages` | `phoneNumberId`, `participants` (document the array encoding that works — repeated plain key vs `[]`; URL-encode `+`→`%2B`), `maxResults`, `createdAfter`, `createdBefore` |
| GET | `/messages/{id}` | single message |
| POST | `/messages` | `from` (E.164), `to` (array), `content`; note the success code (e.g. **202**) |

Message fields: `id`, `conversationId`, `direction` (incoming/outgoing), `text`, `media`, `from`,
`to`, `createdAt`, `status`.

## Calls
| Method | Path | Params |
|--------|------|--------|
| GET | `/calls` | `participants`, `createdAfter`, `createdBefore`, `userId` |
| GET | `/calls/{callId}` | single call |
| GET | `/<call-summaries \| transcripts \| voicemails \| recordings>/{callId}` | note plan-tier restrictions and "null while processing" states |

## Contacts
| Method | Path | Params / Body |
|--------|------|---------------|
| GET | `/contacts` | filters; pagination style |
| POST | `/contacts` | name, role, company, phone numbers, emails, custom fields, external id |
| GET · PATCH · DELETE | `/contacts/{id}` | |

## Users
| Method | Path |
|--------|------|
| GET | `/users` · `/users/{userId}` |

## Tasks / other resources
| Method | Path | Body |
|--------|------|------|
| `{{METHOD}}` | `{{PATH}}` | `{{BODY}}` |

## Webhooks
List the webhook subscription endpoints (messages, calls, summaries, transcripts) and whether
they are legacy or current.

## Status codes
200 OK · 201 Created · 202 Accepted (sends) · 204 No Content · 400 Bad Request ·
401 Unauthorized (bad/missing key, or wrong auth scheme) · 403 Forbidden · 404 Not Found ·
409 Conflict · 422 Unprocessable · 429 Rate limited · 500 Server error.
