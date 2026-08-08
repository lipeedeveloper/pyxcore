from dataclasses import dataclass, field

@dataclass
class Program:
    body: list = field(default_factory=list)

@dataclass
class ImportStmt:
    path: str

@dataclass
class StructDecl:
    name: str
    fields: list  # list[(name, type_name)]

@dataclass
class EnumDecl:
    name: str
    variants: list

@dataclass
class FunctionDecl:
    name: str
    params: list
    param_types: dict
    return_type: str | None
    body: list

@dataclass
class LetStmt:
    name: str
    type_name: str | None
    value: object
    constant: bool = False

@dataclass
class AssignStmt:
    target: object
    value: object

@dataclass
class ReturnStmt:
    value: object

@dataclass
class IfStmt:
    condition: object
    then_body: list
    else_body: list

@dataclass
class WhileStmt:
    condition: object
    body: list

@dataclass
class ForStmt:
    var: str
    iterable: object
    body: list

@dataclass
class TryCatchStmt:
    try_body: list
    error_name: str
    catch_body: list

@dataclass
class MatchCase:
    pattern: object
    body: list

@dataclass
class MatchStmt:
    value: object
    cases: list
    default_body: list

@dataclass
class AssertStmt:
    condition: object
    message: object | None = None

@dataclass
class BreakStmt:
    pass

@dataclass
class ContinueStmt:
    pass

@dataclass
class ExprStmt:
    expr: object

@dataclass
class CallExpr:
    name: str
    args: list

@dataclass
class BinaryExpr:
    left: object
    op: str
    right: object

@dataclass
class UnaryExpr:
    op: str
    value: object

@dataclass
class LiteralExpr:
    value: object

@dataclass
class IdentifierExpr:
    name: str

@dataclass
class ArrayExpr:
    values: list

@dataclass
class MapExpr:
    pairs: list

@dataclass
class IndexExpr:
    target: object
    index: object

@dataclass
class FieldExpr:
    target: object
    field: str
