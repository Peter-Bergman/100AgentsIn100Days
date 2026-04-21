# Design Goal

Classify user intent using NLU, and respond with predetermined messages

# Hallucination cases

* "i have an important message to bob" (jumps to conclusions and begins recording voicemail)

# Future work

* greeting user right off the bat, then possibly offering help
* getting confirmation for important intents/actions
* speeding up inference - most agent requests took over 3 seconds to get a response (and that's locally)
    * maybe using simpler, possibly local, model for intent classification (ideally one designed for intent classification and slot filling)
* variations of responses for different intents
* fixing up UI
    * submit button is unnecessary
    * buttons are ugly
    * request and response audio inputs are ugly and jumbled together
* using a different voice - autumn is not ideal for answering professional phone calls or similar purposes
