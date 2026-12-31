"""Maximal universally correct edits with separable actions and positive costs."""
def certified_edits(current, targets, writable):
    targets=list(targets)
    if not targets:
        return {}
    result={}
    for key in writable:
        value=targets[0][key]
        if value!=current[key] and all(t[key]==value for t in targets):
            result[key]=value
    return result
