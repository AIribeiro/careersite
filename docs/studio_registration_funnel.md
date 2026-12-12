# Decision Studio registration and activation
Public visitors get preliminary guidance. After a personal assessment the primary CTA previews actual plan tasks, then opens the existing Reader form. Example and handbook invitations never save fictional records. The registration form offers optional temporary transfer for the supplied email (24 hours, no permanent save). The existing email verification route is unchanged. Verified users can resume or discard eligible temporary drafts and explicitly save the improvement plan, then start the first action. Password sign-in within the same session also preserves the local draft. If temporary transfer is declined, blocked, expired or unavailable, portable JSON remains a recovery option.

Privacy: private schema, no direct API grants; anonymous staging is size/count bounded; verified active Reader + matching current email required for list/load/discard. The recipient reviews a staged draft before saving. Hourly expiry cleanup. Do not treat a staged payload as verified business facts or a formal gate approval.

## Funnel reporting
Use this read-only query against existing careersite_analytics_events:
```sql
select element_key, count(*) as events, count(distinct session_id) as distinct_journeys
from public.careersite_analytics_events
where page='studio-funnel' and element_key like 'studio_funnel_%'
and occurred_at >= now()-interval '30 days'
group by 1 order by 1;
```
For linked cohort progression, restrict to journeys with assessment_completed and join later milestones on session_id. A journey is not a unique person or account. Fresh-tab access may appear as an unlinked verified event until the transferred draft is resumed. Direct registration and existing members should be reported separately. Return_to_plan means a saved plan created outside the current workspace session was opened, not necessarily a later calendar day. Public event writes are best effort and not an audit log. Real conversion rates require collected data. No input text or account identity is included in events.
## Current customer assistance and data continuity
Guided fields have contextual question-mark tips and worked examples; the handbook shares their definitions. Each personal assessment has a selected ISO currency, carried in the existing guided draft, registration handoff, assessment, plan, retained results and exports. Legacy and fictional examples retain SEK. No conversion. Saved currency is immutable. My improvements derives next-step guidance from saved records, offers editable workflow hypotheses, bounded test drafts and side-by-side modeled versus self-reported observed value. Calendar review exports are user-initiated; no notifications are sent automatically. Feedback is optional and separate from account/assessment records. None of these features clears a formal gate or verifies benefit capture.
