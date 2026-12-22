# Design

Cloudflare Pages injects the Web Analytics beacon into HTML responses when it is enabled on the project, as an external script from `static.cloudflareinsights.com` that reports to `cloudflareinsights.com`. No inline script is needed, so `script-src` stays free of `unsafe-inline`. The beacon sets no cookies and Cloudflare does not use it to fingerprint or store visitor IPs, per its own documentation.

Alternatives: self-built page view counters in KV (more code and KV writes, and still no referrers); a third-party analytics product (cookies or extra vendor). Neither is better than the host's own cookieless counter.
