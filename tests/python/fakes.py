"""Stand-ins for Live's browser items."""


class Node:
    def __init__(self, name, children=(), loadable=False):
        self.name = name
        self.children = list(children)
        self.is_loadable = loadable
        self.is_folder = not loadable


def device(name):
    return Node(name, loadable=True)
