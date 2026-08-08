from __future__ import annotations

from pyxcore.compiler.lexer import Lexer
from pyxcore.compiler.parser import Parser
from pyxcore.compiler.semantic import SemanticAnalyzer
from pyxcore.compiler.type_checker import TypeChecker

def tokenize_source(source, filename="<memory>"):
    return Lexer(source, filename).tokenize()

def parse_source(source, filename="<memory>"):
    return Parser(tokenize_source(source, filename), filename).parse()

def parse_and_analyze(source, filename="<memory>"):
    program = parse_source(source, filename)
    SemanticAnalyzer().analyze(program)
    TypeChecker().check(program)
    return program

def run_source(source, filename="<memory>"):
    from pyxcore.runtime.interpreter import Interpreter
    return Interpreter(filename).run(parse_and_analyze(source, filename))
