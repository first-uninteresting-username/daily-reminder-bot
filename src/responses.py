ACK_RESPONSE = "Reminder added with id #{id}"

BAN_RESPONSE = (
    "You have been banned from using this bot since "
    "<!date^{banned_at}^{{date_short_pretty}} at {{time}}|Unix time {banned_at}>.\n"
    "Reason: {reason}"
)
NO_BAN_REASON = "no reason given"

USAGE_RESPONSE = "Usage: /daily-reminder-create <text> - <ISO 8601 time or date-time>"

NO_REMINDER_RESPONSE = "You have no reminders.\n" + USAGE_RESPONSE

INVALID_ID_RESPONSE = "/daily-reminder-delete requires numeric ID"

SUCCESSFULL_DELETION_RESPONSE = "Reminder #{id} deleted successfully"

UNSUCCESSFUL_DELETION_RESPONSE = "Failed to delete remider #{id}"
