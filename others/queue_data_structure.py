class Node:
    def __init__(self, data):
        self.data = data
        self.next = None
        self.previous = None


class Queue:
    def __init__(self):
        self.front = None
        self.rear = None

    def enqueue_front(self, data):
        new_node = Node(data)
        if self.front:
            new_node.next = self.front
            self.front.previous = new_node
        else:
            self.rear = new_node
        self.front = new_node

    def enqueue_rear(self, data):
        new_node = Node(data)
        if self.rear:
            new_node.previous = self.rear
            self.rear.next = new_node
        else:
            self.front = new_node
        self.rear = new_node

    def dequeue_front(self):
        if self.front is None:
            return None
        dequeued_node = self.front
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        else:
            self.front.previous = None
        dequeued_node.next = None
        return dequeued_node.data

    def dequeue_rear(self):
        if self.rear is None:
            return None
        dequeued_node = self.rear
        self.rear = self.rear.previous
        if self.rear is None:
            self.front = None
        else:
            self.rear.next = None
        dequeued_node.previous = None
        return dequeued_node.data

    def enqueue(self, data):
        self.enqueue_rear(data)

    def dequeue(self):
        return self.dequeue_front()

    def peek_front(self):
        return self.front.data if self.front else None

    def peek_rear(self):
        return self.rear.data if self.rear else None

    def peek(self):
        return self.peek_front()

    def to_list(self):
        values = []
        current = self.front
        while current:
            values.append(current.data)
            current = current.next
        return values
