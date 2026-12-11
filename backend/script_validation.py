"""Conservative Python preflight, backed by the local Windows process sandbox."""
import ast

MAX_SCRIPT_BYTES = 60000
ALLOWED_IMPORTS = {'bpy', 'math', 'mathutils'}
BUILTINS = {'range', 'len', 'min', 'max', 'abs', 'round', 'float', 'int', 'str',
            'list', 'tuple', 'enumerate', 'zip', 'sum', 'sorted', 'bool', 'reversed'}
FORBIDDEN = {'eval', 'exec', 'compile', 'open', 'getattr', 'setattr', 'delattr',
             'globals', 'locals', 'vars', 'dir', 'type', 'object', 'input', 'help',
             'breakpoint', 'memoryview', 'exit', 'quit', 'print'}
BAD_ATTRIBUTES = {'app', 'handlers', 'driver_add', 'driver_namespace', 'preferences',
                  'user_preferences', 'load', 'save', 'write', 'read', 'foreach_set',
                  'as_pointer', 'path_resolve', 'bl_rna', 'rna_type', 'rna_properties'}
ALLOWED_OPERATORS = {
    'bpy.ops.mesh.primitive_cube_add', 'bpy.ops.mesh.primitive_cylinder_add',
    'bpy.ops.mesh.primitive_cone_add', 'bpy.ops.mesh.primitive_uv_sphere_add',
    'bpy.ops.mesh.primitive_ico_sphere_add', 'bpy.ops.mesh.primitive_torus_add',
    'bpy.ops.mesh.primitive_plane_add',
    'bpy.ops.object.select_all', 'bpy.ops.object.delete',
    'bpy.ops.object.transform_apply', 'bpy.ops.object.shade_smooth',
    'bpy.ops.object.modifier_apply', 'bpy.ops.object.join',
}


class ScriptRejected(ValueError):
    pass


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        root = dotted(node.value)
        return f'{root}.{node.attr}' if root else ''
    return ''


def integer_bound(node, constants):
    """Evaluate only small integer arithmetic, never Python code or callables."""
    if isinstance(node, ast.Constant) and type(node.value) is int:
        value = node.value
    elif isinstance(node, ast.Name) and node.id in constants:
        value = constants[node.id]
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = integer_bound(node.operand, constants) * (-1 if isinstance(node.op, ast.USub) else 1)
    elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod)):
        left, right = integer_bound(node.left, constants), integer_bound(node.right, constants)
        if isinstance(node.op, ast.Add): value = left + right
        elif isinstance(node.op, ast.Sub): value = left - right
        elif isinstance(node.op, ast.Mult): value = left * right
        elif isinstance(node.op, ast.FloorDiv): value = left // right
        else: value = left % right
    else:
        raise ValueError('Range bound is not a proven integer constant.')
    if abs(value) > 100000:
        raise ValueError('Range bound exceeds the modeling budget.')
    return value


def constant_integers(tree):
    # A module constant is usable only if it is assigned once across the whole
    # script and is never shadowed by a parameter, function, import or loop.
    writes = {}
    shadowed = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            writes[node.id] = writes.get(node.id, 0) + 1
        if isinstance(node, ast.arg): shadowed.add(node.arg)
        if isinstance(node, ast.FunctionDef): shadowed.add(node.name)
        if isinstance(node, ast.alias): shadowed.add(node.asname or node.name.split('.')[0])
    constants = {}
    for node in tree.body:
        target = None
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
        elif isinstance(node, ast.AnnAssign):
            target = node.target
        if isinstance(target, ast.Name) and writes.get(target.id) == 1 and target.id not in shadowed:
            try:
                constants[target.id] = integer_bound(node.value, constants)
            except (ValueError, ZeroDivisionError, TypeError):
                pass
    return constants


def validate_script(source):
    if not isinstance(source, str) or not source.strip() or len(source.encode()) > MAX_SCRIPT_BYTES:
        raise ScriptRejected('Script is empty or exceeds 60 KB.')
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        raise ScriptRejected(f'Invalid Python at line {exc.lineno}.') from exc
    if len(list(ast.walk(tree))) > 12000:
        raise ScriptRejected('Script is too complex.')
    functions = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    constants = constant_integers(tree)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            module = node.module if isinstance(node, ast.ImportFrom) else None
            if module and (module not in ALLOWED_IMPORTS or node.level):
                raise ScriptRejected('Only bpy, math, and mathutils imports are allowed.')
            for alias in node.names:
                if alias.asname or alias.name == '*' or (module is None and alias.name not in ALLOWED_IMPORTS):
                    raise ScriptRejected('Import aliases and wildcard imports are not allowed.')
                imported.add(alias.name if module else alias.name.split('.')[0])
        if isinstance(node, (ast.While, ast.With, ast.AsyncWith, ast.AsyncFor, ast.AsyncFunctionDef,
                             ast.ClassDef, ast.Lambda, ast.Global, ast.Nonlocal, ast.Try, ast.Raise,
                             ast.Delete, ast.Await, ast.Yield, ast.YieldFrom)):
            raise ScriptRejected(f'{type(node).__name__} is not allowed.')
        if isinstance(node, ast.FunctionDef) and node.decorator_list:
            raise ScriptRejected('Decorators are not allowed.')
        if isinstance(node, ast.Name) and (node.id.startswith('_') or node.id in FORBIDDEN):
            raise ScriptRejected('Private names or unsafe Python operations are not allowed.')
        if isinstance(node, ast.Attribute):
            if node.attr.startswith('_') or node.attr in BAD_ATTRIBUTES:
                raise ScriptRejected(f'Attribute {node.attr} is not allowed.')
            path = dotted(node)
            if path.startswith('bpy.ops.') and not any(op == path or op.startswith(path + '.') for op in ALLOWED_OPERATORS):
                raise ScriptRejected(f'Blender operator {path} is not allowed.')
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id not in BUILTINS | functions | imported:
                raise ScriptRejected(f'Call {node.func.id} is not allowed.')
            if not isinstance(node.func, (ast.Name, ast.Attribute)):
                raise ScriptRejected('Indirect callable execution is not allowed.')
            if dotted(node.func) == 'range':
                try:
                    args = [integer_bound(a, constants) for a in node.args]
                    if node.keywords or len(range(*args)) > 512:
                        raise ValueError()
                except (ValueError, TypeError, ZeroDivisionError):
                    raise ScriptRejected(f'range at line {node.lineno} requires literal or unmodified module-level integer bounds and at most 512 iterations. Use e.g. range(32); dynamic/function parameter bounds are not allowed.')
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and abs(node.value) > 100000:
            raise ScriptRejected('Numeric literal exceeds the modeling budget.')
    return source
