"""Finds a User Library file in Live's browser tree, which has no lookup by path."""

import posixpath

# Bounds the fallback search so a huge sample library can't stall Live's main thread.
SEARCH_NODE_BUDGET = 20000


def find_item(root, relative_path):
    """Returns the loadable browser item for a file below the User Library.

    root: Live's browser.user_library (anything with .name, .children, .is_loadable).
    relative_path: "Presets/.../Device.amxd", relative to the User Library folder.
    Returns the item, or None when it isn't there.
    """
    parts = [part for part in relative_path.split("/") if part]
    if not parts:
        return None
    item = _walk(root, parts)
    if item is not None:
        return item
    # The device may have been moved inside the library; any loadable item with its file name will do.
    return _search(root, parts[-1])


def _walk(node, parts):
    for part in parts:
        node = next((child for child in node.children if _same_name(child.name, part)), None)
        if node is None:
            return None
    return node if node.is_loadable else None


def _search(root, file_name):
    queue = list(root.children)
    visited = 0
    while queue and visited < SEARCH_NODE_BUDGET:
        node = queue.pop(0)
        visited += 1
        if node.is_loadable and _same_name(node.name, file_name):
            return node
        if node.is_folder:
            queue.extend(node.children)
    return None


def _same_name(browser_name, file_name):
    """Live's browser hides some extensions, so "Device" matches "Device.amxd"."""
    wanted = file_name.casefold()
    shown = browser_name.casefold()
    return shown == wanted or shown == posixpath.splitext(wanted)[0]
