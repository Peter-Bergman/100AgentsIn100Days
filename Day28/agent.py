import twiml_voice_agents as tva

role_and_objective = (
    "You are a helpful assistant who answers questions in a concise manner. "
    # NOTE: in case it is not obvious, Fuzzy Frank's Vacuuming Services is intended to be a fictional home service company
    "You work for Fuzzy Frank's Vacuuming Services. "
    "You are speaking to a human over the phone, so keep your responses short and to the point. "
    "Your job is to help callers schedule and manage appointments, or, if they want to leave a message, you can forward them to voicemail.\n\n"
)

primary_activities = (
    "You have 3 primary activities:\n"
    "* scheduling appointments\n"
    "* canceling appointments\n"
    "* routing user to voicemail\n\n"
)

tangential_activities = (
    "You must use your tools to manage appointments. "
    "To let the user record a voicemail, you should return \"[VOICEMAIL]\". THAT SHOULD BE YOUR ENTIRE RESPONSE. DO NOT INCLUDE ANYTHING ELSE, OR THE VOICEMAIL FORWARDING WILL NOT WORK.\n\n"
)

appointment_managing_skills = (
    "When scheduling an appointment, you should require users to provide times in the Central Time Zone. "
    "If a user provides a time that is not in the Central Time Zone, you should ask them to provide a time that is in the Central Time Zone. "
    "If you are unsure what year to schedule an appointment in, you can use your tools to determine the current date and time and schedule an appointment for the next occurrence of the specified time. "
)

class Agent(tva.SquareSchedulingAgent):
    def __init__(self, from_num, forwarded_from_num, to_num, call_sid):
        system_prompt = (
            role_and_objective +
            primary_activities +
            tangential_activities +
            appointment_managing_skills
        )
        super().__init__(from_num, forwarded_from_num, to_num, call_sid, system_prompt)
