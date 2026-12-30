"""Combines the category visitors into one explainer."""

from visitors.assignmentsandoperations import AssignmentsAndOperationsVisitor
from visitors.attributesandsubscripts import AttributesAndSubscriptsVisitor
from visitors.booleanandcomparisonoperations import BooleanAndComparisonOperationsVisitor
from visitors.comprehensions import ComprehensionsVisitor
from visitors.constantsandliterals import ConstantsAndLiteralsVisitor
from visitors.contextmanagers import ContextManagersVisitor
from visitors.controlflowstatements import ControlFlowStatementsVisitor
from visitors.datastructures import DataStructuresVisitor
from visitors.decoratorsandannotations import DecoratorsAndAnnotationsVisitor
from visitors.expressions import ExpressionsVisitor
from visitors.functionandclassdefinitions import FunctionAndClassDefinitionsVisitor
from visitors.functioncallsanddefinitions import FunctionCallsAndDefinitionsVisitor
from visitors.importstatements import ImportStatementsVisitor
from visitors.miscellaneous import MiscellaneousVisitor
from visitors.moduleandfilestructure import ModuleAndFileStructureVisitor
from visitors.operators import OperatorsVisitor
from visitors.otherstatements import OtherStatementsVisitor
from visitors.sliceandindextypes import SliceAndIndexTypesVisitor


class Explainer(
    ModuleAndFileStructureVisitor,
    ImportStatementsVisitor,
    FunctionAndClassDefinitionsVisitor,
    FunctionCallsAndDefinitionsVisitor,
    ControlFlowStatementsVisitor,
    ContextManagersVisitor,
    AssignmentsAndOperationsVisitor,
    ExpressionsVisitor,
    OtherStatementsVisitor,
    BooleanAndComparisonOperationsVisitor,
    ComprehensionsVisitor,
    ConstantsAndLiteralsVisitor,
    DataStructuresVisitor,
    AttributesAndSubscriptsVisitor,
    SliceAndIndexTypesVisitor,
    DecoratorsAndAnnotationsVisitor,
    MiscellaneousVisitor,
    OperatorsVisitor,
):
    pass
