from huggingface_hub import InferenceClient, ZeroShotClassificationOutputElement
from model import UserIntent, Customer
import uuid


client = InferenceClient(timeout=10)

hypothesis_template = (
    "You are a virtual assistant specializing in customer follow-ups for single-man companies, specifically home service contractors.\n"
    "You are talking to a home service contractor now."
    "The contractor wants to {}"
)

def process_user_input(input_msg):
    user_intent_guesses = guess_user_intent(input_msg, intents, hypothesis_template)

    # resolve user intent
    print("got user intent guesses, resolving")
    user_intent = resolve_user_intent(user_intent_guesses, intents)

    # dispatch actions, and give response
    print("resolved user intent:", user_intent)
    print("dispatching...")
    dispatch_result = dispatch_user_intent_action(user_intent, customer=customer)

    print("dispatch result", dispatch_result)

    # update state if needed

    return dispatch_result

def guess_user_intent(user_input: str, intents: List[UserIntent], hypothesis_template: str, *args, **kwargs) -> List[ZeroShotClassificationOutputElement]:
    return client.zero_shot_classification(
        user_input,
        candidate_labels=[
            user_intent.short_label for user_intent in intents
        ],
        hypothesis_template=hypothesis_template,
        *args,
        **kwargs
    )

def get_customer_info(customer: Customer) -> str:
    return f"Customer {customer.name} with phone number {customer.phone_number}. Would you like to call the customer to request an online review, skip for now, or simply not call them?"

def call_customer(customer: Customer) -> str:
    return f"Calling {customer.name}..."

def skip_for_now(customer: Customer) -> str:
    return "Skipping customer for now"

def do_not_call(customer: Customer):
    return f"Removing {customer.name} from follow-up list"


intents = [
    UserIntent(
        short_label="get customer info",
        description="Get customer name (if available) and phone number. If the user is unclear about what they want, this is the default.",
        action=get_customer_info,
        requires_confirmation=False
    ),
    UserIntent(
        short_label="call the customer",
        description="Call customer's phone to request an online review.",
        action=call_customer,
        requires_confirmation=False
    ),
    UserIntent(
        short_label="skip for now",
        description="Do nothing for now, but possibly call customer later to request an online review.",
        action=skip_for_now,
        requires_confirmation=False
    ),
    UserIntent(
        short_label="do not call",
        description="Do not call back customer to request an online review.",
        action=do_not_call,
        requires_confirmation=False
    )
]

# TODO: remove hard coding
customer = Customer(
    customer_id=uuid.uuid4(),
    name="John Doe",
    phone_number="+12345678901"
)

def resolve_user_intent(output_options: List[ZeroShotClassificationOutputElement], intents: List[UserIntent]) -> UserIntent:
    """
    Decides which intent to use based upon scores

    For now, this function returns the `UserIntent` to act on.
    In the future, I might impose minimal score thresholds and rules like that.
    """
    assert output_options, "No output options"
    top_option = max(output_options, key=lambda output_option: output_option.score)
    return [ intent for intent in intents if intent.short_label == top_option.label ][0]



def dispatch_user_intent_action(intent: UserIntent, *args, **kwargs):
    return intent.action(*args, **kwargs)
