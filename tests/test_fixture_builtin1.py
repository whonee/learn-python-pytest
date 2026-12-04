import pathlib


# tmp_path: per-test
# tmp_path_factory: 跨测试共享
def test_tmp_path(tmp_path):
    print(f"\n\n{tmp_path=}")
    isdir = tmp_path.is_dir()
    print(f"{isdir=}")
    isPath = isinstance(tmp_path, pathlib.Path)
    print(f"{isPath=}")


def test_tmp_path2(tmp_path):
    print(f"\n\n{tmp_path=}")


def test_tmp_path_factory(tmp_path_factory):
    print(f"\n\n{tmp_path_factory.mktemp("basename")=}")


def test_tmp_path_factory2(tmp_path_factory):
    print(f"\n\n{tmp_path_factory.mktemp("basename")=}")
