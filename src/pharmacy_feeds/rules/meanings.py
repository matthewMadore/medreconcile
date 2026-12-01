"""What each rule means, and what often explains it."""

from pharmacy_feeds.enums import Rule

MEANINGS = {
    Rule.UNACCOUNTED: (
        "More was removed than was given, returned and wasted.",
        "A dose charted late or under another name, or a waste that was not recorded.",
    ),
    Rule.GIVEN_NOT_TAKEN: (
        "The chart has a dose that the cabinet has no removal for.",
        "A dose from another source, or a wrong drug code.",
    ),
    Rule.AFTER_DISCHARGE: (
        "A drug was removed for someone who was not staying.",
        "A discharge time entered wrong, or a late transfer.",
    ),
    Rule.NO_ORDER: (
        "A drug was removed without an order that covers the time.",
        "An urgent spoken order that was entered late.",
    ),
    Rule.WASTE_NOT_WITNESSED: (
        "A waste has no second person.",
        "A witness who was not recorded.",
    ),
}
