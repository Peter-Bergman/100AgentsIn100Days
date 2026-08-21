# Pseudocode for Collecting Address Information

```
def main():
    street_number, street_name = ask_user_for_street_address()
    maybe_subpremise = ask_user_for_subpremise()
    while True:
        inferred_fields, maybe_validated_address = validate_address()
        if maybe_validated_address:
            did_user_confirm_address = ask_user_to_confirm_validated_address(maybe_validated_address)
            if did_user_confirm_address:
                return
            else:
                any_data_changed = correct_delivery_line_data()
                if any_data_changed:
                    continue
                any_data_changed = correct_city_state_zip()
        else:
            tell_user_address_not_found()
            any_data_changed = correct_delivery_line_data()

def ask_user_for_street_address():
    user_utterance = SayThenListen("What is your street address?")
    street_number, street_name = parse_slot_values_from_utterance(user_utterance, "street_number", "street_name")
    return street_number, street_name

def ask_user_for_subpremise():
    user_utterance = SayThenListen("Do you have a unit or suite identifier?")
    does_user_have_subpremise = parse_yes_no_as_true_false_from_utterance(user_utterance)
    if does_user_have_subpremise:
        user_utterance = SayThenListen("What is your unit or suite identifier?")
        subpremise = parse_slot_values_from_utterance(user_utterance, "subpremise")
    else:
        subpremise = None
    return subpremise

def ask_user_to_confirm_validated_address(system_validated_address):
    user_utterance = SayThenListen("I have {system_validated_address}. Is that correct?)
    did_user_confirm_address = parse_yes_no_as_true_false_from_utterance(user_utterance)
    return did_user_confirm_address

def correct_delivery_line_data():
    maybe_new_street_number = confirm_or_correct_street_number()
    maybe_new_street_name = confirm_or_correct_street_name()
    maybe_new_subpremise = confirm_or_correct_subpremise()
    any_data_changed = maybe_new_street_number or maybe_new_street_name or maybe_new_subpremise
    return any_data_changed

def correct_city_state_zip():
    maybe_new_city_name = confirm_or_correct_city()
    maybe_new_state_name = confirm_or_correct_state()
    maybe_new_zip_code = confirm_or_correct_zip_code()
    any_data_changed = maybe_new_city_name or maybe_new_state_name or maybe_new_zip_code
    return any_data_changed

def confirm_or_correct_street_number():
    user_utterance = SayThenListen(f"I have {previously_collected_street_number, character-by-character} as your street number. Is that correct?")
    did_user_confirm_street_number = parse_yes_no_as_true_false_from_utterance(user_utterance)
    if did_user_confirm_street_number:
        return None
    else:
        return correct_street_number()

def correct_street_number():
    user_utterance = SayThenListen("Please, tell me your street number, one digit or character at a time.")
    new_street_number = parse_slot_values_from_utterance(user_utterance, "street_number")
    return new_street_number

def confirm_or_correct_street_name():
    user_utterance = SayThenListen(f"I have {previously_collected_street_name, spelled out} as your street name. Is that correct?")
    did_user_confirm_street_name = parse_yes_no_as_true_false_from_utterance(user_utterance)
    if did_user_confirm_street_name:
        return None
    else:
        return correct_street_name()

def correct_street_name():
    user_utterance = SayThenListen("Please, spell your street name. If there are multiple words, say \"space\" between them.")
    new_street_name = parse_slot_values_from_utterance(user_utterance, "street_name")
    return new_street_name

def confirm_or_correct_subpremise():
    if previously_collected_subpremise:
        user_utterance = SayThenListen(f"I have {previously_collected_subpremise, character-by-character} as your unit or suite identifier. Is that correct?")
        did_user_confirm_subpremise = parse_yes_no_as_true_false_from_utterance(user_utterance)
        if did_user_confirm_subpremise:
            return None
        else:
            return correct_subpremise()
    else:
        return None

def correct_subpremise():
    user_utterance = SayThenListen("What is your unit or suite identifier. Please, give it character-by-character.")
    new_subpremise = parse_slot_values_from_utterance(user_utterance, "subpremise")
    return new_subpremise

def confirm_or_correct_city():
    user_utterance = SayThenListen(f"I have {previously_collected_city_or_municipality_name, character-by-character} as your city or municipality name. Is that correct?")
    did_user_confirm_city_name = parse_yes_no_as_true_false_from_utterance(user_utterance)
    if did_user_confirm_city_name:
        return None
    else:
        return correct_city_name()

def correct_city_name():
    user_utterance = SayThenListen("Please, spell your city or municipality name. If there are multiple words, say \"space\" between them.")
    new_city_name = parse_slot_values_from_utterance(user_utterance, "city_name")
    return new_city_name

def confirm_or_correct_state():
    user_utterance = SayThenListen(f"I have {previously_collected_state_or_province_name, long-form name, not 2-letter code} as your state or province. Is that correct?")
    did_user_confirm_state_or_province_name = parse_yes_no_as_true_false_from_utterance(user_utterance)
    if did_user_confirm_state_or_province_name:
        return None
    else:
        return correct_state_name()

def correct_state_name():
    user_utterance = SayThenListen("Please, tell me your address's state or province.")
    new_state_name = parse_slot_values_from_utterance(user_utterance, "state_name")
    return new_state_name

def confirm_or_correct_zip_code():
    user_utterance = SayThenListen(f"I have {previously_collected_zip_code, digit-by-digit} as your ZIP code. Is that correct?")
    did_user_confirm_zip_code = parse_yes_no_as_true_false_from_utterance(user_utterance)
    if did_user_confirm_zip_code:
        return None
    else:
        return correct_zip_code()

def correct_zip_code():
    user_utterance = SayThenListen("Please, tell me your zip_code, one digit at a time.")
    new_zip_code = parse_slot_values_from_utterance(user_utterance, "zip_code")
    return new_zip_code

```

The LLM needs to handle slot filling (referred to as parsing in the pseudocode) and filling in collected data.