"""AvocadoLoader: Live control surface that loads User Library devices for the menu bar apps."""


def create_instance(c_instance):
    from .surface import AvocadoLoader

    return AvocadoLoader(c_instance)
