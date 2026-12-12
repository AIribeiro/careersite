-- Canonical audience eligibility: use the same test exclusions as the retained rollup.
-- No raw event mutation, no new API grants, no changes to attribution or customer records.
CREATE OR REPLACE VIEW public.careersite_reporting_events_v1
WITH (security_invoker = true) AS
SELECT e.id,e.occurred_at,e.event_name,e.page,e.lens,e.target,e.source,e.session_id,
 e.referrer_host,e.utm_source,e.utm_campaign,e.attribution_source,e.attribution_role,
 e.device_type,e.browser_family,e.os_family,e.language,e.timezone,e.viewport_width,e.viewport_height,
 e.screen_width,e.screen_height,e.connection_type,e.session_elapsed_ms,e.engaged_ms,e.country_code,
 e.article_slug,e.article_action,e.article_engaged_ms,e.content_kind,e.tracking_version,e.page_engaged_ms,
 e.scroll_depth,e.element_kind,e.element_key,e.element_label,e.element_placement,e.section_key,e.section_label,
 e.metric_name,e.metric_value,e.attention_ms,e.hover_ms,e.hesitation_ms,e.latency_ms,e.exposure_count,
 e.interaction_type,e.focus_loss_count,e.resize_count,e.orientation_change_count,e.max_scroll_velocity,
 e.max_reverse_scroll_velocity,e.error_type,e.hardware_concurrency,e.device_memory_gb,e.save_data,e.orientation,
 e.utm_content,e.utm_medium,e.entry_domain,e.entry_domain_evidence,e.browser_automation
FROM public.careersite_analytics_events e
WHERE NOT EXISTS (SELECT 1 FROM public.careersite_internal_qa_sessions_v1 qa WHERE qa.session_id=e.session_id)
  AND NOT EXISTS (SELECT 1 FROM public.careersite_suspected_automation_sessions_v1 bot WHERE bot.session_id=e.session_id)
  AND NOT COALESCE(e.browser_automation,false)
  AND NOT (lower(coalesce(e.attribution_source,''))='internal_qa' AND lower(coalesce(e.attribution_role,''))='smoke')
  AND NOT (lower(coalesce(e.attribution_source,''))='application' AND lower(coalesce(e.attribution_role,''))='test');
-- Existing ACL is retained by CREATE OR REPLACE; do not expose event-level rows.
REVOKE ALL ON public.careersite_reporting_events_v1 FROM PUBLIC, anon, authenticated;
