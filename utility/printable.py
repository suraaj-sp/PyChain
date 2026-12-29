"""Readable base representation for blockchain data models."""

class Printable:

    # Show the object fields when printed.
    def __repr__(self) -> str:
        return str(self.__dict__)
