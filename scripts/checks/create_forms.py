"""Create crafting forms that gate MV factory parts."""

CREATE_FACTORY_GATES = (
    "sequenced assembly",
    "create item application",
    "mechanical saw",
    "deployer",
    "item drain",
    "fan haunting",
)

CREATE_FORMS = {
    "mechanical saw": {"create:cutting"},
    "deployer": {"create:deploying"},
    "item drain": {"create:emptying"},
    "fan haunting": {"create:haunting"},
}
