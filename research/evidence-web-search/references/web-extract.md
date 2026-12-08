# Web extraction

Use native ALP HTTP or browser tools for user-supplied public URLs. Inspect
rendered HTML when server responses contain placeholders. For public APIs start
from the documented endpoint and verify the query parameters, paging mechanism,
rate limits, and stable record identifier.

Keep one row per requested URL or record. Record canonical URL, HTTP or
application status, retrieval time, source date where available, content type,
and extracted fields. Report redirects, access barriers, and partial results
explicitly. Apply bounded backoff on a transient service error and observe the
published limit. Preserve legitimate access controls.
