#!/bin/bash
# Use the scan-pii skill (.agents/skills/scan-pii/SKILL.md) to identify PII before running.
# --replace-text rewrites blob content only (file contents in every commit).
# --message-callback rewrites commit messages, which --replace-text does not touch.
# Both are needed to fully remove a pattern from history.
git filter-repo --force \
  --replace-text <(cat <<'EOF'
user1@example.com==>>[redacted]@example.com
user2@example.com==>>[redacted]@example.com
user3@example.com==>>[redacted]@example.com
exampleuser==>>[redacted]
example-hostname-model==>>[redacted]
/home/exampleuser==>>~
exampleuser==>>-
EOF
) \
  --message-callback '
    message = message.replace(b"user1@example.com", b"[redacted]@example.com")
    message = message.replace(b"user2@example.com", b"[redacted]@example.com")
    message = message.replace(b"user3@example.com", b"[redacted]@example.com")
    message = message.replace(b"example-hostname-model", b"[redacted]")
    message = message.replace(b"/home/exampleuser", b"~")
    message = message.replace(b"exampleuser", b"-")
    return message
  '
