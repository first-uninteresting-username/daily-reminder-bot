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

# Each paragraph maps to an item GDPR Art. 13 requires us to tell users.
# AI written
PRIVACY_POLICY_RESPONSE = (
    "Privacy policy\n\n"
    # Art. 13(1)(a): controller identity and contact
    "This bot is run by {operator_name}, who is responsible for your data. "
    "Contact: {operator_email}.\n\n"
    # Art. 13(1)(c): data, purposes and legal basis
    "When you create a reminder, the bot stores your Slack user ID, the reminder "
    "text, its time and date, and your Slack timezone (read from your Slack profile "
    "so reminders fire at your local time). This is used only to send you your "
    "reminders. Legal basis: providing the service you asked for "
    "(GDPR Art. 6(1)(b)).\n"
    "If you are banned, your user ID, the ban time and the reason are stored to "
    "prevent abuse of the bot. Legal basis: the operator's legitimate interest in "
    "keeping the bot usable (GDPR Art. 6(1)(f)).\n\n"
    # Art. 13(1)(e)-(f): recipients and transfers outside the EU
    "Your data is not sold or shared with anyone else. It is stored at {hosting}. "
    "Messages to and from the bot pass through Slack, which may process them "
    "outside the EU under the safeguards described in Slack's own privacy policy.\n\n"
    # Art. 13(2)(a): retention
    "Daily reminders are kept until you delete them with /daily-reminder-delete. "
    "One-off reminders are deleted after they are sent. Deleted data is overwritten "
    "and there are no backups, so deletion is permanent. Ban records are kept "
    "until the ban is lifted. Copies of messages in your Slack history are kept by "
    "Slack, not by this bot.\n\n"
    # Art. 13(2)(b): data subject rights
    "You have the right to access, correct, delete, restrict or object to the "
    "processing of your data, and to receive it in a portable format. You can see "
    "your reminders with /daily-reminder-list and delete them with "
    "/daily-reminder-delete; for anything else, contact {operator_email}.\n\n"
    # Art. 13(2)(d): complaint
    "You have the right to lodge a complaint with a data protection authority, "
    "for example {supervisory_authority}.\n\n"
    # Art. 13(2)(f): automated decision-making
    "The bot makes no automated decisions about you. Bans are decided manually by "
    "the operator.\n"
    "{additional_notes}"
)

TERMS_OF_SERVICE_RESPONSE = (
    "Terms of service\n\n"
    "This bot is provided by {operator_name} free of charge and as is, without any "
    "guarantee that reminders will be delivered on time or at all. Don't rely on it "
    "for anything important.\n"
    "You must be at least 13 years old to use this bot. If you are under 18, you "
    "need permission from a parent or guardian.\n"
    "The operator may ban you from using the bot at any time, for any reason or "
    "no reason, with or without notice.\n"
    "These terms may change at any time. By using the bot you accept them.\n"
    "Questions: {operator_email}.\n"
    "{additional_notes}"
)
