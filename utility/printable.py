"""Readable base representation for blockchain data models."""

class Printable:

    def __repr__(self) -> str:
        return str(self.__dict__)
