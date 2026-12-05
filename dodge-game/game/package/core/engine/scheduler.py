class Scheduler:
    def __init__(self):
        self.events = []

    def schedule_event(self, delay, callback, *args, **kwargs):
        self.events.append({
            "time": delay,
            "callback": callback,
            "args" : args,
            "kwargs" : kwargs
        })

    def update(self, delta_time):
        for event in self.events[:]:
            event["time"] -= delta_time

            if event["time"] <= 0:
                self.events.remove(event)
                event["callback"](
                    *event["args"],
                    **event["kwargs"]
                )