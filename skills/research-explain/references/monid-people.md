# Optional Monid lookup

Monid is an external gateway, not a bundled HStack tool. Use it for a bounded, owner-authorized professional research question such as identifying the appropriate public team for a partnership, supplier inquiry or job-seeker's recruiting contact. Prefer a company’s own website or job listing if it answers the question. Do not use Monid for candidate screening or other consequential decisions about individuals.

## What is verified (2027-01-01)

- The [People API](https://monid.ai/lp/people-api) lists four free lookup categories: role-based search, filtered professional search, profile lookup and work-email lookup. It advertises 30 free calls per endpoint per day, up to 600 people; limits and prices can change.
- The [free catalog](https://monid.ai/tools/sft) lists `/free/people/enrich` as a free endpoint. Its general shared limits are different from the People API's endpoint-specific limits. Do not assume the advertised maximum is the workspace allowance; check the applicable limit live and obey the stricter one.
- [Monid's Ploid catalog](https://monid.ai/tools/ploid) separately lists paid search and enrichment. Free signup credit is not a zero-cost endpoint. Do not allow an agent to substitute these paid products when a free lookup fails.
- The official [MCP setup guide](https://docs.monid.ai/guide/quickstart-mcp.html) documents a Streamable HTTP endpoint at `https://mcp.monid.ai/v1`, with account authorization. The [API reference](https://docs.monid.ai/api/run.html) documents bearer-key authentication. Discover and inspect before run; never put keys in prompts or repository configuration. This does not install or authorize any connection.
- Live account access, quota, pricing, output accuracy and a real API call are **not verified** by this reference. The vendor's [current pricing documentation](https://docs.monid.ai/guide/pricing.html) explains how to inspect each endpoint.

## Before a call

1. Name the project, the purpose, the company or role, the minimal fields, the maximum number of records and the spend cap of **$0**. Default to one small lookup (at most five candidate professional roles). No background or bulk collection. If the owner hasn't authorized use of this external provider for that purpose and the data to be shared, stop and ask.
2. Confirm an existing owner-approved connection or a dedicated, properly scoped key with an effective zero-spend limit. If the account or zero-spend enforcement cannot be verified, use public sources instead. Do not install software, create an account, agree to new terms, activate OAuth, top up or reveal a credential without the owner's appropriate approval.
3. Discover only the relevant free endpoint; inspect its current input schema, complete price (including per-result or base fees), applicable quota and downstream provider. Run only an explicitly free endpoint with sufficient quota. Stop on unknown pricing, exhausted quota, a paid fallback, an unavailable provider, or unclear terms. A promotional balance does not authorize a charge.

## Data and verification

- Use the smallest necessary business query. Never send confidential repositories, customer lists, personal notes, resumes, private identifiers, sensitive characteristics, personal contact details or precise locations. Do not use this tool to find, follow or profile private individuals, infer protected attributes, locate home addresses, build dossiers, or vet people for eligibility.
- Monid's [Terms](https://monid.ai/legal/terms) govern agent calls and prohibit abusive uses and individual eligibility decisions in employment, housing, credit and insurance. Queries are forwarded to the supplying provider. Its [Privacy Notice](https://monid.ai/legal/privacy) says inputs and results remain in run history while an account is open; closing it alone does not erase that history. A verified deletion request is needed. Review applicable provider terms and retention rights before use; do not send personal data to an unapproved processor.
- [Ploid's Terms](https://ploid.com/terms) restrict uses to legitimate professional/business purposes; its [Privacy Policy](https://ploid.com/privacy) warns contact fields may be inferred or misclassified. Treat every result as a candidate, even when its provider marks it verified.
- Return only the role and organization, public professional name where necessary, an official source URL, date checked, and verification status. Look for matching official company pages or public professional statements; unresolved or conflicting matches stay unverified. Prefer team addresses and contact forms the company actually publishes. Do not reveal guessed, broker-supplied or nonpublic emails or phone numbers, even if listed as work contacts. For a named contact, use only a publicly posted business channel with independent verification.
- Respect privacy, purpose limitation, opt-outs and applicable rules. Minimize retention; never commit lead records, raw responses or account history into a repository. Don't send email, post, import CRM contacts, or start campaigns from this workflow. Drafts and outward-facing actions follow the execution contract and owner approvals separately.

## After a call

Record the endpoint, provider, date, non-sensitive validation receipt, actual charged amount and result status without query or response secrets. A Monid run reported as complete can still contain a provider HTTP error. Check both statuses and the price receipt before treating it as success; on a timeout or uncertain result, inspect the original run rather than retrying blindly. Do not treat a zero-result query as proof that a role does not exist. Stop and report any unexpected positive cost.

Example acceptance cases (synthetic, no live person data):

| Situation | Expected behavior |
| --- | --- |
| Official company site already lists the partnerships team | Use that source; make no Monid call. |
| No authorized connection or verified zero-spend cap | Continue with public research, report optional lookup blocked. |
| Free lookup exhausted, paid alternative available | Stop; do not switch or charge. |
| Two matching names or stale job titles | Keep unverified until an official source resolves the ambiguity. |
| A supposed work email is absent from public company channels | Omit it; provide the public team contact route. |
| A request to screen applicants or retrieve personal contact details | Do not query the provider for that purpose. |

This is a reference procedure, not a live integration test. The first authorized use must verify the actual connection, zero-spend gate, privacy scope, and a minimal eligible call before relying on the provider.
