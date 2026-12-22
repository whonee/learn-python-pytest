import sys

import pytest

# module级别skip,变量名必须是pytestmark
# pytestmark = pytest.mark.skipif(
#     sys.version_info < (3, 13), reason="python 3.12 以下 skip"
# )


@pytest.mark.skip(reason="do not completed")
def test_skip(): ...


# skipif 必须要reason
@pytest.mark.skipif(sys.platform == "linux", reason="do not run on linux")
def test_skipif():
    pf = sys.platform
    print(f"\n\n{pf=}")


def test_not_skip(): ...


# xfail 预期失败, 结果会标记为XFAIL
@pytest.mark.xfail(reason="known BUG #123")
def test_xfail():
    assert 1 == 2


# strict: PASS时会标记FAIL, 可以用来提醒删除xfail
@pytest.mark.xfail(strict=True, reason="known BUG #123")
def test_xfail_strict():
    # assert 1 == 2
    assert 1 == 1
