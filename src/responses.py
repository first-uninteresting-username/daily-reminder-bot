USAGE_RESPONSE = "Usage: <text> - <ISO 8601 time or date-time>"

# Fill with BAN_RESPONSE.format(banned_at=..., reason=...):
#   banned_at: Unix timestamp (int), as stored in Ban.banned_at.
#   reason:    Ban.reason, or NO_BAN_REASON when it is None.
# The <!date^...> markup makes Slack render the time in each reader's own
# timezone. Slack's tokens ({date_short_pretty}, {time}) also use braces, so
# they are doubled ({{...}}) to stop str.format treating them as slots. The
# text after "|" is the fallback for clients that cannot render the date.
BAN_RESPONSE = (
    "You have been banned from using this bot since "
    "<!date^{banned_at}^{{date_short_pretty}} at {{time}}|Unix time {banned_at}>.\n"
    "Reason: {reason}"
)
NO_BAN_REASON = "no reason given"
