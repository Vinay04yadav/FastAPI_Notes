# Default pytest file pattern is test_*.py or *_test.py.
# Default test function pattern is test*, so function names must start with test (such as test_equal_or_not_equal) to be collected.
# test_example.py is collected because it matches test_*.py.
# test_equal_or_not_equal is collected because it starts with test.
# def check_something(): would not be collected as a test by default.
# Class names may also need to follow pytest’s default Test* pattern.

import pytest # will allow us to use fixtures and other things than just assert

def test_equal_or_not_equal():
    assert 3 == 3 # using assert we validate things or statements
    # assert 3 == 2 # since this is wrong, we will get 1 test failed, if all are true then we get 1 test passed.


# we can check instances too
def test_is_instance():
    assert isinstance("This is string", str)
    assert not isinstance("10", int)


# we can check booleans as well
def test_boolean():
    validated = True
    assert validated is True
    assert ("hello" == "world") is False


# we can validate types
def test_type():
    assert type("Hello" is str)
    assert type("world" is not int)


# validate types
def test_list():
    num_list = [1, 2, 3, 4, 5]
    any_list = [False, False]
    assert 1 in num_list
    assert 7 not in num_list
    assert all(num_list) # all(num_list) returns True only if every item in num_list is truthy. all items are truthy (nonzero integers), all(num_list) is True, so the assertion passes
    assert not any(any_list) # any(any_list) returns True if at least one item is truthy.


class Student():
    def __init__(self, first_name: str, last_name: str, major: str, years: int):
        self.first_name = first_name
        self.last_name = last_name
        self.major = major
        self.years = years


@pytest.fixture
def default_student():
    return Student("John", "Doe", "Computer Science", 3)


def test_person_initialization(default_student):
    # p = Student("John", "Doe", "Computer Science", 3)
    assert default_student.first_name == "John", "First name should be John"
    assert default_student.last_name == "Doe", "Last name should be Doe"
    assert default_student.major == "Computer Science"
    assert default_student.years == 3

# NOTE:
# A fixture is useful when:

# Several tests need the same object or setup.
# Setup requires cleanup.
# Tests should receive isolated fresh resources.
# Setup is expensive or complex.
# Test data and test assertions should be separated.
