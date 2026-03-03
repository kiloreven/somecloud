from prettytable.colortable import ColorTable

from ..types.ipam import Prefix

def prefixes(prefixes: list[Prefix]):
    fields = ["ID", "Prefix", "Status", "Description", "Pool", "Marked utilized", "Role", "Scope", "Ext ID"]
    rows = []
    for p in prefixes:
        status = p.status.label
        if _role := p.role:
            role = _role.display
            if _role.description:
                role = f"{role} ({_role.description})"
        else:
            role = ""
        if _scope := p.scope:
            scope = _scope.display
            if _scope.description:
                scope = f"{scope} ({_scope.description})"
        else:
            scope = ""
        rows.append([p.id, p.prefix, status, p.description, p.is_pool, p.mark_utilized, role, scope, p.ext_id or ""])
    table = ColorTable(field_names=fields, align="l", sortby="Prefix")
    table.add_rows(rows)
    return table

