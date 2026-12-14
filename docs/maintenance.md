# Maintenance

Review submissions manually; refresh verified dates when original evidence is rechecked. Scheduled link job produces review output, never deletes entries. Treat 403/429/timeouts as uncertain; 404/410 requires recheck. Redirects need canonical review. No persistent HTTP cache or metadata refresh implemented yet. Review backlog weekly; record accepted, rejected, duplicate and archived states. Test link behavior with mocked HTTP before enabling public launch.

Follow the [maintainer merge gate and trusted review runbook](contributor-review.md#maintainer-merge-gate) before merging or publishing.
