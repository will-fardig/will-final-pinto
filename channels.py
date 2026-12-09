# PA 10: Channels - starter (final PA of the semester).
#
# Complete Channel below, plus the producer/consumer driver at the
# bottom. See the assignment, Part B, for the full requirements.
# Values passed through the channel are GCHeap handles (ints) - see
# gc_heap.py.

import sys
import threading
from collections import deque

from gc_heap import GCHeap

_CLOSED_SENTINEL = object()


class Channel:
    CLOSED = _CLOSED_SENTINEL

    def __init__(self, capacity: int, heap: GCHeap):
        # TODO: internal buffer (a deque or list works), a threading.Condition,
        # and a "closed" flag.
        if not isinstance(capacity, int) or capacity < 1:
            raise ValueError("Channel capacity must be a positive integer")
        self._capacity = capacity
        self._heap = heap
        self._buffer = deque()
        self._closed = False
        self._lock = threading.Lock()
        self._not_full = threading.Condition(self._lock)
        self._not_empty = threading.Condition(self._lock)

    def put(self, value) -> None:
        # Block while the buffer is full. `value` is expected to be a
        # GCHeap handle - incref it (the channel now holds a reference)
        # BEFORE enqueuing. Wake a waiting get() once space is available.
        # TODO
        with self._not_full:
            while not self._closed and len(self._buffer) >= self._capacity:
                self._not_full.wait()
            if self._closed:
                raise RuntimeError("put on a closed channel")
            self._heap.incref(value)
            self._buffer.append(value)
            self._not_empty.notify()

    def get(self):
        # Block while the buffer is empty (and not closed). Returns the
        # next value, transferring the channel's reference to the
        # caller (do NOT decref here - the caller now owns that
        # reference and is responsible for eventually releasing it).
        # On an empty, closed channel, return the sentinel from
        # `Channel.CLOSED` instead of blocking forever.
        # TODO
        with self._not_empty:
            while not self._buffer and not self._closed:
                self._not_empty.wait()
            if self._buffer:
                value = self._buffer.popleft()
                self._not_full.notify()
                return value
            return Channel.CLOSED

    def close(self) -> None:
        # Mark closed and wake every blocked thread.
        # TODO
        with self._lock:
            self._closed = True
            self._not_full.notify_all()
            self._not_empty.notify_all()

    @property
    def closed(self) -> bool:
        with self._lock:
            return self._closed

    def __len__(self) -> int:
        with self._lock:
            return len(self._buffer)


def _heap_value(heap, handle):
    return heap.get(handle)


def producer_consumer_driver(heap, values, channel, num_consumers=1):
    # Given: a driver you can use as-is (or adapt) for your own testing.
    # One producer thread allocates + puts each value in `values` onto
    # `channel`, then closes it. `num_consumers` consumer threads pull
    # handles off, look up and record their value, then release their
    # transferred reference, exiting cleanly on the CLOSED sentinel.
    # Returns the list of delivered (handle, value) pairs.
    delivered = []
    delivered_lock = threading.Lock()

    def produce():
        try:
            for v in values:
                handle = heap.allocate(v)
                try:
                    channel.put(handle)
                finally:
                    heap.decref(handle)  # release the creator reference
        finally:
            channel.close()

    def consume():
        while True:
            handle = channel.get()
            if handle is Channel.CLOSED:
                return
            try:
                value = _heap_value(heap, handle)
                with delivered_lock:
                    delivered.append((handle, value))
            finally:
                heap.decref(handle)  # the consumer is done with its transferred reference

    producer_thread = threading.Thread(target=produce, name="producer")
    consumer_threads = [
        threading.Thread(target=consume, name=f"consumer-{i}") for i in range(num_consumers)
    ]
    for t in [producer_thread] + consumer_threads:
        t.start()
    producer_thread.join()
    for t in consumer_threads:
        t.join(timeout=10.0)

    return delivered


def sum_driver(values, capacity=2, num_consumers=3):
    heap = GCHeap()
    channel = Channel(capacity, heap)
    delivered = producer_consumer_driver(heap, values, channel, num_consumers)
    total = sum(v for _, v in delivered if isinstance(v, (int, float)))
    return total, delivered, heap


if __name__ == "__main__":
    vals = list(range(1, 101))
    total, delivered, heap = sum_driver(vals)
    print(f"delivered {len(delivered)} values, sum = {total} (expected {sum(vals)})")
    print(f"live handles after run: {heap.live_count()}")
    sys.exit(0 if total == sum(vals) and heap.live_count() == 0 else 1)
