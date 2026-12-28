# Distribution ledger template

Keep this record in the named consumer game project; do not invent records. One row per game/platform/build and one owner. Use stable IDs where the platform provides them. Record the actual access/approval scope separately, not the credential values.

```yaml
project: <project>
release:
  revision: <sha-or-tag>
  canonical_url: <owned-playable-url>
  artifact_sha256: <sha256>
  engine: <engine-and-version>
  build_type: <html5-webgl-webgpu-or-native>
  total_bytes: null
  files: null
  first_play_bytes: null
  first_play_seconds: null
  measured_fps: null
  qa_evidence: []
  asset_rights_evidence: []
  ai_disclosure: <truthful-creation-and-runtime-use>
platforms:
  - name: <platform>
    kind: <hosting-directory-portal-aggregator-native-store-creator-ecosystem>
    source: <official-policy-url>
    policy_checked_at: <ISO8601>
    eligible: unknown
    fit_reason: <reason>
    partner_overlap: []
    sdk: <none-required-optional-unverified>
    fee: <verified-or-unknown>
    exclusivity: <verified-terms-or-unknown>
    monetization: <verified-eligibility-or-unknown>
    scope: inspect
    approval_ref: null
    state: not_started
    submission_id: null
    submitted_at: null
    listing_url: null
    live_verified_at: null
    live_revision: null
    evidence: []
    next_check: null
    metrics:
      measured_at: null
      period: null
      plays: null
      conversion_to_play: null
      first_objective_completion: null
      retention: null
      revenue: null
      currency: null
```

States: `not_started`, `prepared`, `submitted`, `awaiting_review`, `live_verified`, `rejected`, `blocked`, `retired`. Record each transition against its actual evidence. `submitted` is not `live_verified`. Never use zero to represent unknown metrics; keep `null`. Do not publish unless the appropriate action scope has been authorized; do not pay, accept terms or change external access merely because a release is technically ready.
