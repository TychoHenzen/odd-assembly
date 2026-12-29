from quest_data import gate, item

CREATE_GATES = [
    gate("sawn_rod", "Sawn Motor Rod", -2, 15.5, item("create:mechanical_saw"),
         after=["steam/saw_deployer"], hide_lines=True,
         text=["Every MV motor takes an aluminium rod cut by Create's mechanical saw. Put an aluminium rod "
               "on a depot in front of a powered saw and take the sawn rod from the belt.",
               "To automate it, feed rods onto a belt under a powered mechanical saw and collect the sawn rods "
               "with a funnel."]),
    gate("deployed_board", "Deployed Circuit Board", 1, 15.5, item("create:deployer"),
         after=["steam/saw_deployer"], hide_lines=True,
         text=["A deployer presses gold foil onto a phenolic circuit board. Put a board on a depot and feed a "
               "gold foil to a deployer with rotation.",
               "To automate it, run boards under a powered deployer and feed gold foil from a funnel. Collect "
               "the plated boards from the belt."]),
    gate("glue_bead", "Glue Bead", 3.5, -1.5, item("create:item_drain"),
         after=["steam/saw_deployer", "steam/fan"], hide_lines=True,
         text=["An item drain empties a bucket of glue and leaves a glue bead. Put the filled bucket on a belt "
               "under the drain and take the bead and glue from the outputs.",
               "To automate it, feed filled buckets to a powered item drain, pipe the glue away, and use funnels "
               "to collect the beads and return the empty buckets."]),
    gate("haunted_silica", "Haunted Silica", 7, 15.5, item("create:encased_fan"),
         after=["steam/fan"], hide_lines=True,
         text=["A fan haunts certus quartz dust over soul fire into haunted silica. Put quartz dust on a belt "
               "in front of an encased fan blowing across soul fire.",
               "To automate it, feed quartz dust onto the belt, keep the soul fire under the fan and collect "
               "the haunted silica with a funnel."]),
]
