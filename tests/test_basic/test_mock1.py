from unittest.mock import patch

from python_pytest.fetch import my_sqrt


# patch
@patch(
    "python_pytest.fetch.sqrt"
)  # ** module.func,这里的module是被调用时所在的module,不是源模块
def test_fetch(mock_request):
    mock_request.return_value = 10
    result = my_sqrt(2)
    print(f"\n\n{result=}")
    assert result == 10
    mock_request.assert_called_once()  # 前面不需要额外的assert
