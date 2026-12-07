class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class Stack:
    def __init__(self):
        self.top = None

    def push(self, data):
        new_node = Node(data)
        new_node.next = self.top
        self.top = new_node

    def pop(self):
        if self.top is None:
            return None
        popped_node = self.top
        self.top = self.top.next
        popped_node.next = None
        return popped_node.data

    def peek(self):
        return self.top.data if self.top else None

    def to_list(self):
        values = []
        current = self.top
        while current:
            values.append(current.data)
            current = current.next
        return values

    def print_stack(self):
        if self.top is None:
            print("Stack is empty")
            return

        print("Stack elements (top → bottom):")
        for value in self.to_list():
            print(value)
