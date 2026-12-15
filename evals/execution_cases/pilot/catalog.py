"""Each catalog uses one store. All category changes go through move()."""


class Catalog:
    def __init__(self, store):
        self.store = store

    def listing(self, category):
        """Return product names in alphabetical order."""
        return sorted(self.store.read(category))

    def move(self, product, destination):
        """The store returns the previous category or raises KeyError for an unknown product."""
        self.store.move(product, destination)
