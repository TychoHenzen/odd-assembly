from miniature_quests_fields import QUESTS as FIELDS_QUESTS
from miniature_quests_cores import QUESTS as CORES_QUESTS
from miniature_late_quests import QUESTS as LATE_QUESTS

TITLE = "Miniaturization"
ICON = "compactcrafting:field_projector"
GROUP = "odd"
COMPACT_LAYOUT = True

QUESTS = FIELDS_QUESTS + CORES_QUESTS

QUESTS.extend(LATE_QUESTS)
