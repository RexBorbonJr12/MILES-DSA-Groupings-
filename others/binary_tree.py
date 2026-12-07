class BinaryNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class BinaryTree:
    def __init__(self):
        self.root = None

    def insert(self, value):
        if self.root is None:
            self.root = BinaryNode(value)
        else:
            self._insert_recursive(self.root, value)

    def _insert_recursive(self, node, value):
        if value < node.value:
            if node.left is None:
                node.left = BinaryNode(value)
            else:
                self._insert_recursive(node.left, value)
        elif node.right is None:
            node.right = BinaryNode(value)
        else:
            self._insert_recursive(node.right, value)

    def search(self, key):
        current = self.root
        while current is not None:
            if current.value == key:
                return current
            current = current.left if key < current.value else current.right
        return None

    def inorder(self):
        return self.get_inorder_list()

    def preorder(self):
        values = []

        def _traverse(node):
            if node is not None:
                values.append(node.value)
                _traverse(node.left)
                _traverse(node.right)

        _traverse(self.root)
        return values

    def postorder(self):
        values = []

        def _traverse(node):
            if node is not None:
                _traverse(node.left)
                _traverse(node.right)
                values.append(node.value)

        _traverse(self.root)
        return values

    def post_traversal(self, start=None, traversal=None):
        values = []

        def _traverse(node):
            if node is not None:
                _traverse(node.left)
                _traverse(node.right)
                values.append(str(node.value))

        _traverse(self.root if start is None else start)
        return ', '.join(values)

    def _min_value_node(self, node):
        current = node
        while current.left is not None:
            current = current.left
        return current

    def delete_node(self, root, key):
        if root is None:
            return None

        if key < root.value:
            root.left = self.delete_node(root.left, key)
        elif key > root.value:
            root.right = self.delete_node(root.right, key)
        elif root.left is None:
            return root.right
        elif root.right is None:
            return root.left
        else:
            successor = self._min_value_node(root.right)
            root.value = successor.value
            root.right = self.delete_node(root.right, successor.value)

        return root

    def get_inorder(self, node, result=None):
        if result is None:
            result = []
        if node is not None:
            self.get_inorder(node.left, result)
            result.append(node.value)
            self.get_inorder(node.right, result)
        return result

    def get_inorder_list(self):
        return self.get_inorder(self.root)

    def to_dict(self, node=None, is_root=True):
        if is_root:
            node = self.root
        if node is None:
            return None
        return {
            'value': node.value,
            'left': self.to_dict(node.left, False),
            'right': self.to_dict(node.right, False),
        }
