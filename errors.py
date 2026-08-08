class PyxError(Exception):
    pass

class PyxSyntaxError(PyxError):
    pass

class PyxSemanticError(PyxError):
    pass

class PyxRuntimeError(PyxError):
    pass
