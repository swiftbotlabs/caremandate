# Privacy: what happens to Mum's visit notes

A carer's visit note is health information about an older person. Korea's Personal Information Protection Act (PIPA) treats health
information as sensitive information: it may be processed only with the person's separate consent (or a specific legal basis), and sending
it to a processor abroad needs its own notice and consent. CareMandate is built so the least possible leaves the family's side.

| Data | Where it lives | Who sees it |
|---|---|---|
| The note itself (what was done, times) | Off chain, in Mina's agent's own store (`CM_STATE`, a local file) | Mina's agent; Mina on her page |
| The note on chain | **Only its hash** (`receiptHash`, keccak256 of the whole receipt; the free-text note makes it unguessable). No text, no names, no health facts on chain | anyone (a hash) |
| Mum's answer | An EIP-712 Yes/No signature from her tablet key; no name, no ID | anyone (a bit + a signature) |
| The copy sent to the note-reading model | The note and the agency's task summary **with identifiers removed first** (`redactForModel` in `app/lib/review.mjs`: resident registration numbers, phone numbers, e-mail addresses, card or account numbers become `[removed]`). Not sent: Mum's name, address, Mina's identity, wallet keys | the model provider |
| Payments | HSP sees a cart mandate (amount, merchant, an order id); no health data | HSP |

**The model is optional and swappable.** Without `REVIEW_LLM_KEY` Mina's agent runs on rules only (it still holds short visits, wrong times,
missed tasks, falls and cash talk). `REVIEW_LLM_URL` takes any OpenAI-compatible endpoint, including a model on the family's own machine
(`http://127.0.0.1...` is the only plain-HTTP address the code accepts). The hackathon runs used a hosted free-tier API
(`openai/gpt-oss-20b`) with scripted test notes about test personas; no real person's data has been processed.

**For a real launch (not built yet, said plainly):** a self-hosted or contracted model under a data processing agreement, PIPA consent
screens for Mum (or her guardian) and Mina at onboarding, the agent's store encrypted at rest, and a retention limit on notes.

Tests: `app/test/review.test.mjs` "privacy: ..." (identifiers removed, times and amounts kept) and "privacy, end to end: the model request
carries no phone number" (it captures the exact request body). Positive control: sending the raw note instead makes that test fail.
