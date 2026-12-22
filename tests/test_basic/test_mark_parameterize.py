import pytest


def add(a, b):
    return a + b


# @pytest.mark.parametrize("a,b,res", [(1, 2, 3), (2, 3, 5), (1, 1, 2)])
# @pytest.mark.parametrize(("a", "b", "res"), [(1, 2, 3), (2, 3, 5), (1, 1, 2)])
@pytest.mark.parametrize(
    "a,b,res", [(1, 2, 3), (-1, -2, -3)], ids=["positive", "negtive"]
)
def test_parameterize_inplace(a, b, res):
    assert add(a, b) == res


@pytest.fixture
def doubled(request):  # **fixture用request接收参数
    return request.param * 2


@pytest.mark.parametrize("doubled", [1, 2, 3], indirect=True)
def test_parameterize_from_fixture(doubled):
    assert doubled in [2, 4, 6]
