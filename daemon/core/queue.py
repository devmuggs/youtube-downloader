class Queue[T]:
    _queue: list[T] = []

    def __init__(self, on_enqueue=None, on_dequeue=None):
        self.on_enqueue = on_enqueue or (lambda item, cb: cb(item))
        self.on_dequeue = on_dequeue or (lambda item, cb: cb(item))

    def enqueue(self, job: T) -> T:
        self._queue.append(job)
        return job

    def dequeue(self) -> T | None:
        if self.is_empty():
            return None

        job = self._queue.pop(0)
        return job

    def size(self) -> int:
        return len(self._queue)

    def is_empty(self) -> bool:
        return len(self._queue) == 0
