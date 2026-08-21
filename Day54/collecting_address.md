# Main Flow

1. Agent asks user for street address
    * User gives street address
    * User responds with incomplete street address
    * User responds some other way -> handle issue or ask again
1. Agent asks user if they have a subpremise
    * User indicates they do have a subpremise
    * User indicates they do not have a subpremise
    * User responds some other way -> handle issue or ask again
1. Goto *Inferring Full Address*
1. Upon returning
    * Agent infers city, state, and zip, asks user to confirm full postal address
        * User confirms full postal address
        * User denies full postal address -> goto *Correcting Delivery Address* flow
            <!-- FIXME: add instructions for handling return -->
<!-- block above replacing block below -->
1. Agent tries inferring city, state, and zip code
    * Agent infers city, state, and zip, asks user to confirm
        * User confirms full postal address
        * User denies full postal address -> goto *Correcting Delivery Address* flow
    * Agent cannot infer city, state, or zip
        1. Agent tells user it cannot infer city, state, and zip
        1. Goto *Correcting Delivery Address* flow
        1. Upon returning
            * If any corrections made, goto *Inferring Full Address*
            * Else, goto *Correcting City, State, and Zip*
1. 👍

# Inferring Full Address

1. Agent uses given street address (and optionally subpremise, city, state, and zip code fields) for `validate_address` function call
1. Agent tries parsing function response
    * Agent successfully infers from function response **RET**
    * Agent fails to find/validate address **RET**

# Correcting Delivery Address

1. Agent asks user to confirm street number
    * User confirms
    * User denies -> agent asks user to give street number digit-by-digit
        * User gives street number -> goto step 1 of this subflow
        * User responds some other way -> handle issue or ask again
1. Agent asks user to confirm street name
    * User confirms
    * User denies -> agent asks user to spell out street name
        * User spells out street name -> goto step 2 of this subflow
        * User responds some other way -> handle issue or ask again
1. Agent asks user to confirm subpremise (if applicable)
    * User confirms
    * User denies -> agent asks user to give subpremise character-by-character
        * User gives subpremise -> goto step 3 of this subflow
        * User responds some other way -> handle issue or ask again
1. **RET**

# Correcting City, State, and Zip

1. Agent asks user to confirm city name
    * User confirms
    * User denies -> agent asks user to spell city name
        * User spells city -> goto step 1 of this subflow
        * User responds some other way -> handle issue or ask again
1. Agent asks user to confirm state
    * User confirms
    * User denies -> agent asks user to give state/province name or two-letter code
        * User gives state/province or two letter code -> goto step 2 of this subflow
        * User responds some other way -> handle issue or ask again
1. Agent asks user to confirm ZIP code
    * User confirms
    * User denies -> agent asks user to give ZIP code
        * User gives ZIP code -> goto step 3 of this subflow
        * User responds some other way -> handle issue or ask again
1. **RET**
