class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedListQueue:
    """Linked-list Queue using FRONT and REAR references (FIFO)."""
    def __init__(self):
        self.front = None
        self.rear = None
        self._size = 0

    def is_empty(self):
        return self.front is None

    def size(self):
        return self._size

    def enqueue(self, data):
        node = Node(data)
        if self.is_empty():
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self._size += 1

    def dequeue(self):
        if self.is_empty():
            return None
        data = self.front.data
        self.front = self.front.next
        self._size -= 1
        if self.front is None:
            self.rear = None
        return data

    def peek(self):
        return None if self.is_empty() else self.front.data

    def to_list(self):
        result, current = [], self.front
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def clear(self):
        self.front = self.rear = None
        self._size = 0
