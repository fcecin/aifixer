Please review and tighten this explanation of thread isolation from our architecture guide:

> Think of the boundary between two worker threads as an international customs checkpoint. Every message arrives at the terminal holding a stamped passport that proves its type and origin. The border guards open every suitcase on the conveyor belt and inspect its contents under bright fluorescent lights before waving it through into the next country. If a careless caller tries to smuggle a raw pointer or mutable closure inside their carry-on luggage, the guards sound the alarm, confiscate the contraband, and turn the entire flight around at the gate before takeoff.

Does this analogy help, or is it getting in the way?
